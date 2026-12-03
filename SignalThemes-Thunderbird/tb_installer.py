"""Install, migrate, and verify SignalThemes-Thunderbird in Thunderbird's profile."""

from __future__ import annotations

import ctypes
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import time
from urllib.parse import quote
import uuid

from presets_loader import EXPECTED_PRESET_COUNT
from tb_mapping import ADDON_PREFIX, ADDON_SUFFIX, THEME_VERSION


TB_PROFILE_DIR = Path(
    r"C:\Users\Falab\AppData\Roaming\Thunderbird\Profiles\sfg4aj56.default-release"
)
OLD_PREFIX = "signaltheme-"
OLD_SUFFIX = "@falabella.simpletheme"


def lz4_decompress_block(src: bytes, uncompressed_size: int) -> bytes:
    """Pure-Python LZ4 raw block decoder for Thunderbird mozLz40 files."""
    out = bytearray()
    i = 0
    n = len(src)
    while i < n:
        token = src[i]
        i += 1
        lit_len = token >> 4
        if lit_len == 15:
            while True:
                b = src[i]
                i += 1
                lit_len += b
                if b != 255:
                    break
        out.extend(src[i : i + lit_len])
        i += lit_len
        if i >= n:
            break
        offset = src[i] | (src[i + 1] << 8)
        i += 2
        match_len = (token & 0x0F) + 4
        if match_len == 19:
            while True:
                b = src[i]
                i += 1
                match_len += b
                if b != 255:
                    break
        start = len(out) - offset
        for j in range(match_len):
            out.append(out[start + j])
    if len(out) != uncompressed_size:
        raise ValueError(
            f"LZ4 decompression size mismatch: {len(out)} != {uncompressed_size}"
        )
    return bytes(out)


def mozlz4_read(path: Path) -> dict:
    raw = path.read_bytes()
    if raw[:8] != b"mozLz40\x00":
        raise ValueError(f"Invalid mozLz40 header in {path}")
    usize = struct.unpack("<I", raw[8:12])[0]
    payload = lz4_decompress_block(raw[12:], usize)
    return json.loads(payload.decode("utf-8"))


def lz4_compress_literals_block(payload: bytes) -> bytes:
    """Encode payload as a valid standard LZ4 literal-only block."""
    n = len(payload)
    out = bytearray()
    if n < 15:
        out.append(n << 4)
    else:
        out.append(0xF0)
        rem = n - 15
        while rem >= 255:
            out.append(255)
            rem -= 255
        out.append(rem)
    out.extend(payload)
    return bytes(out)


def mozlz4_write_atomic(path: Path, data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8"
    )
    block = lz4_compress_literals_block(payload)
    blob = b"mozLz40\x00" + struct.pack("<I", len(payload)) + block
    assert lz4_decompress_block(blob[12:], len(payload)) == payload
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(blob)
    assert mozlz4_read(tmp) == data
    os.replace(tmp, path)


def is_thunderbird_running() -> bool:
    proc = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "if (Get-Process -Name thunderbird -ErrorAction SilentlyContinue) { 'RUNNING' } else { 'STOPPED' }",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip() == "RUNNING"


def is_profile_locked(lock_file: Path) -> bool:
    """Return True if parent.lock exists and is actively locked by a running process."""
    if not lock_file.exists():
        return False
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateFileW.restype = ctypes.c_void_p
    handle = kernel32.CreateFileW(
        str(lock_file),
        0xC0000000,  # GENERIC_READ | GENERIC_WRITE
        0,           # dwShareMode=0 (exclusive)
        None,
        3,           # OPEN_EXISTING
        0x80,        # FILE_ATTRIBUTE_NORMAL
        None,
    )
    invalid = ctypes.c_void_p(-1).value
    if handle is None or handle == invalid:
        return True
    kernel32.CloseHandle(ctypes.c_void_p(handle))
    return False


def ensure_thunderbird_closed(
    profile_dir: Path = TB_PROFILE_DIR, timeout_sec: float = 15.0
) -> None:
    lock_file = profile_dir / "parent.lock"
    if not is_thunderbird_running() and not is_profile_locked(lock_file):
        return

    print("Attempting graceful close of Thunderbird...")
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-Process -Name thunderbird -ErrorAction SilentlyContinue | ForEach-Object { $_.CloseMainWindow() | Out-Null }",
        ],
        check=False,
    )

    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        if not is_thunderbird_running() and not is_profile_locked(lock_file):
            return
        time.sleep(0.5)

    raise RuntimeError(
        "Thunderbird is currently running and could not be closed automatically. "
        "Please close Thunderbird manually and re-run --install."
    )


def _is_old_signaltheme_id(addon_id: str) -> bool:
    return addon_id.startswith(OLD_PREFIX) and addon_id.endswith(OLD_SUFFIX)


def _is_new_signaltheme_id(addon_id: str) -> bool:
    return addon_id.startswith(ADDON_PREFIX) and addon_id.endswith(ADDON_SUFFIX)


def _update_active_theme_pref(prefs_path: Path, new_active_id: str) -> None:
    if not prefs_path.is_file():
        return
    text = prefs_path.read_text(encoding="utf-8")
    pattern = re.compile(r'user_pref\("extensions\.activeThemeID",\s*"[^"]*"\);')
    replacement = f'user_pref("extensions.activeThemeID", "{new_active_id}");'
    if pattern.search(text):
        updated = pattern.sub(replacement, text, count=1)
    else:
        updated = text + ("\n" if not text.endswith("\n") else "") + replacement + "\n"
    tmp = prefs_path.with_name(prefs_path.name + ".tmp")
    tmp.write_text(updated, encoding="utf-8")
    os.replace(tmp, prefs_path)


def install_packages(
    built: list[dict], profile_dir: Path = TB_PROFILE_DIR
) -> dict:
    """Install all 103 SignalThemes-Thunderbird XPIs and migrate prior entries."""
    if not profile_dir.is_dir():
        raise FileNotFoundError(f"Thunderbird profile not found: {profile_dir}")

    ensure_thunderbird_closed(profile_dir, timeout_sec=15.0)

    extensions_dir = profile_dir / "extensions"
    extensions_dir.mkdir(parents=True, exist_ok=True)
    ext_json_path = profile_dir / "extensions.json"
    startup_lz4_path = profile_dir / "addonStartup.json.lz4"
    prefs_path = profile_dir / "prefs.js"

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    for src in (ext_json_path, startup_lz4_path, prefs_path):
        if src.exists():
            shutil.copy2(src, profile_dir / f"{src.name}.bak-signalthemes-tb-{ts}")

    ext_data = json.loads(ext_json_path.read_text(encoding="utf-8"))
    startup_data = mozlz4_read(startup_lz4_path)

    # Detect if an old SignalTheme (or current SignalThemes-Thunderbird) was active
    migrated_active_id: str | None = None
    for addon in ext_data.get("addons", []):
        aid = addon.get("id", "")
        if addon.get("active"):
            if _is_old_signaltheme_id(aid):
                preset_slug = aid[len(OLD_PREFIX) : -len(OLD_SUFFIX)]
                migrated_active_id = f"{ADDON_PREFIX}{preset_slug}{ADDON_SUFFIX}"
            elif _is_new_signaltheme_id(aid):
                migrated_active_id = aid

    # Remove old v1 XPIs and previous SignalThemes-Thunderbird entries
    for old_xpi in extensions_dir.glob(f"{OLD_PREFIX}*{OLD_SUFFIX}.xpi"):
        old_xpi.unlink()
    for prev_xpi in extensions_dir.glob(f"{ADDON_PREFIX}*{ADDON_SUFFIX}.xpi"):
        prev_xpi.unlink()

    ext_data["addons"] = [
        a
        for a in ext_data.get("addons", [])
        if not _is_old_signaltheme_id(a.get("id", ""))
        and not _is_new_signaltheme_id(a.get("id", ""))
    ]

    app_profile = startup_data.setdefault(
        "app-profile", {"addons": {}, "staged": {}, "path": str(extensions_dir)}
    )
    app_profile_addons = app_profile.setdefault("addons", {})
    for k in list(app_profile_addons.keys()):
        if _is_old_signaltheme_id(k) or _is_new_signaltheme_id(k):
            del app_profile_addons[k]

    for item in built:
        addon_id = item["id"]
        xpi_name = item["xpi_name"]
        manifest = item["manifest"]
        dest_xpi = extensions_dir / xpi_name
        shutil.copy2(item["xpi_path"], dest_xpi)

        mtime_ms = int(os.path.getmtime(dest_xpi) * 1000)
        encoded_name = quote(xpi_name, safe="")
        root_uri = f"jar:file:///{dest_xpi.parent.as_posix()}/{encoded_name}!/"
        sync_guid = "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, addon_id)) + "}"
        is_active = addon_id == migrated_active_id

        ext_data["addons"].append(
            {
                "id": addon_id,
                "syncGUID": sync_guid,
                "version": THEME_VERSION,
                "type": "theme",
                "loader": None,
                "updateURL": None,
                "installOrigins": None,
                "manifestVersion": 2,
                "optionsURL": None,
                "optionsType": None,
                "optionsBrowserStyle": True,
                "aboutURL": None,
                "defaultLocale": {
                    "name": manifest["name"],
                    "description": manifest["description"],
                    "creator": manifest["author"],
                    "developers": None,
                    "translators": None,
                    "contributors": None,
                },
                "visible": True,
                "active": is_active,
                "userDisabled": not is_active,
                "appDisabled": False,
                "embedderDisabled": False,
                "installDate": mtime_ms,
                "updateDate": mtime_ms,
                "applyBackgroundUpdates": 1,
                "path": str(dest_xpi),
                "skinnable": False,
                "sourceURI": None,
                "releaseNotesURI": None,
                "softDisabled": False,
                "foreignInstall": False,
                "strictCompatibility": True,
                "locales": [],
                "targetApplications": [
                    {
                        "id": "toolkit@mozilla.org",
                        "minVersion": "115.0",
                        "maxVersion": "*",
                    }
                ],
                "targetPlatforms": [],
                "signedState": 0,
                "signedTypes": [],
                "signedDate": None,
                "seen": True,
                "dependencies": [],
                "userPermissions": None,
                "optionalPermissions": None,
                "requestedPermissions": None,
                "icons": {"64": "icon.png"},
                "iconURL": None,
                "previewImage": "preview.png",
                "blocklistAttentionDismissed": False,
                "blocklistState": 0,
                "blocklistURL": None,
                "startupData": None,
                "hidden": False,
                "installTelemetryInfo": None,
                "recommendationState": None,
                "rootURI": root_uri,
                "location": "app-profile",
            }
        )

        app_profile_addons[addon_id] = {
            "blocklistState": 0,
            "dependencies": [],
            "enabled": is_active,
            "lastModifiedTime": mtime_ms,
            "loader": None,
            "path": xpi_name,
            "recommendationState": None,
            "rootURI": root_uri,
            "runInSafeMode": False,
            "signedState": 0,
            "signedDate": None,
            "telemetryKey": f"{quote(addon_id, safe='')}:{THEME_VERSION}",
            "version": THEME_VERSION,
            "type": "theme",
        }

    tmp_ext = ext_json_path.with_name(ext_json_path.name + ".tmp")
    tmp_ext.write_text(
        json.dumps(ext_data, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    os.replace(tmp_ext, ext_json_path)
    mozlz4_write_atomic(startup_lz4_path, startup_data)

    if migrated_active_id:
        _update_active_theme_pref(prefs_path, migrated_active_id)

    return {
        "installed": len(built),
        "migrated_active_id": migrated_active_id,
        "profile_dir": str(profile_dir),
    }


def verify_profile_installation(profile_dir: Path = TB_PROFILE_DIR) -> dict:
    """Verify all 103 SignalThemes-Thunderbird themes in the Thunderbird profile."""
    ext_dir = profile_dir / "extensions"
    xpis = sorted(ext_dir.glob(f"{ADDON_PREFIX}*{ADDON_SUFFIX}.xpi"))
    old_xpis = sorted(ext_dir.glob(f"{OLD_PREFIX}*{OLD_SUFFIX}.xpi"))

    ext_data = json.loads((profile_dir / "extensions.json").read_text(encoding="utf-8"))
    addons = ext_data.get("addons", [])
    new_entries = [a for a in addons if _is_new_signaltheme_id(a.get("id", ""))]
    old_entries = [a for a in addons if _is_old_signaltheme_id(a.get("id", ""))]

    bad = [
        a.get("id")
        for a in new_entries
        if not (
            a.get("type") == "theme"
            and a.get("visible") is True
            and a.get("appDisabled") is False
            and a.get("seen") is True
            and a.get("foreignInstall") is False
            and a.get("previewImage") == "preview.png"
        )
    ]

    startup_data = mozlz4_read(profile_dir / "addonStartup.json.lz4")
    st_addons = startup_data.get("app-profile", {}).get("addons", {})
    st_new = [k for k in st_addons if _is_new_signaltheme_id(k)]
    active_themes = [a.get("id") for a in addons if a.get("type") == "theme" and a.get("active")]

    return {
        "xpi_count": len(xpis),
        "old_xpi_count": len(old_xpis),
        "extensions_json_count": len(new_entries),
        "old_extensions_json_count": len(old_entries),
        "failing_entries": bad,
        "startup_lz4_count": len(st_new),
        "active_themes": active_themes,
        "ok": (
            len(xpis) == EXPECTED_PRESET_COUNT
            and len(old_xpis) == 0
            and len(new_entries) == EXPECTED_PRESET_COUNT
            and len(old_entries) == 0
            and len(bad) == 0
            and len(st_new) == EXPECTED_PRESET_COUNT
        ),
    }
