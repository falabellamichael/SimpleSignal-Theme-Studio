"""Package and validate all 103 SignalThemes-Thunderbird .xpi archives."""

from __future__ import annotations

import io
import json
from pathlib import Path
import re
import zipfile

from PIL import Image

from presets_loader import EXPECTED_PRESET_COUNT, contrast_ratio, load_presets
from tb_artwork import render_icon_png, render_preview_png
from tb_mapping import (
    ADDON_PREFIX,
    ADDON_SUFFIX,
    ThunderbirdPalette,
    build_experiment_css,
    build_manifest,
    build_thunderbird_palette,
)


HEX_RE = re.compile(r"^#[0-9a-f]{6}([0-9a-f]{2})?$")
DEFAULT_BUILD_DIR = Path(__file__).resolve().parent / "build"


def validate_palette_contrast(palette: ThunderbirdPalette) -> list[str]:
    """Return any contrast-failure descriptions for a ThunderbirdPalette."""
    failures: list[str] = []
    text_pairs = [
        ("frame_text/frame", palette.frame_text, palette.frame, 4.5),
        ("field_text/field_bg", palette.field_text, palette.field_bg, 4.5),
        (
            "field_highlight_text/field_highlight_bg",
            palette.field_highlight_text,
            palette.field_highlight_bg,
            4.5,
        ),
        (
            "tab_selected_text/tab_selected_bg",
            palette.tab_selected_text,
            palette.tab_selected_bg,
            4.5,
        ),
        (
            "tab_inactive_text/tab_inactive_bg",
            palette.tab_inactive_text,
            palette.tab_inactive_bg,
            4.5,
        ),
        ("toolbar_text/toolbar", palette.toolbar_text, palette.toolbar, 4.5),
        (
            "toolbar_text/button_hover",
            palette.toolbar_text,
            palette.button_hover,
            4.5,
        ),
        (
            "toolbar_text/button_active",
            palette.toolbar_text,
            palette.button_active,
            4.5,
        ),
        (
            "spaces_active_fg/spaces_active_bg",
            palette.spaces_active_fg,
            palette.spaces_active_bg,
            4.5,
        ),
        (
            "spaces_badge_fg/spaces_badge_bg",
            palette.spaces_badge_fg,
            palette.spaces_badge_bg,
            4.5,
        ),
        ("folder_fg/folder_bg", palette.folder_fg, palette.folder_bg, 4.5),
        (
            "folder_highlight_fg/folder_highlight_bg",
            palette.folder_highlight_fg,
            palette.folder_highlight_bg,
            4.5,
        ),
        ("thread_fg/thread_bg", palette.thread_fg, palette.thread_bg, 4.5),
        (
            "thread_fg/thread_hover_bg",
            palette.thread_fg,
            palette.thread_hover_bg,
            4.5,
        ),
        (
            "thread_selected_fg/thread_selected_bg",
            palette.thread_selected_fg,
            palette.thread_selected_bg,
            4.5,
        ),
        (
            "message_header_fg/message_header_bg",
            palette.message_header_fg,
            palette.message_header_bg,
            4.5,
        ),
        ("popup_fg/popup_bg", palette.popup_fg, palette.popup_bg, 4.5),
        (
            "popup_highlight_fg/popup_highlight_bg",
            palette.popup_highlight_fg,
            palette.popup_highlight_bg,
            4.5,
        ),
        (
            "statusbar_fg/statusbar_bg",
            palette.statusbar_fg,
            palette.statusbar_bg,
            4.5,
        ),
        ("icons/toolbar", palette.icons, palette.toolbar, 3.0),
        ("icons_attention/toolbar", palette.icons_attention, palette.toolbar, 3.0),
        ("spaces_fg/spaces_bg", palette.spaces_fg, palette.spaces_bg, 3.0),
        (
            "thread_muted_fg/thread_bg",
            palette.thread_muted_fg,
            palette.thread_bg,
            3.0,
        ),
        ("accent_fg/accent", palette.accent_fg, palette.accent, 4.5),
        (
            "accent_on_thread/thread_bg",
            palette.accent_on_thread,
            palette.thread_bg,
            4.5,
        ),
        (
            "accent_on_folder/folder_bg",
            palette.accent_on_folder,
            palette.folder_bg,
            4.5,
        ),
        ("thread_fg/surface_2", palette.thread_fg, palette.surface_2, 4.5),
        ("thread_fg/surface_3", palette.thread_fg, palette.surface_3, 4.5),
        ("thread_fg/surface_4", palette.thread_fg, palette.surface_4, 4.5),
        (
            "folder_muted_fg/folder_bg",
            palette.folder_muted_fg,
            palette.folder_bg,
            3.0,
        ),
        (
            "frame_text/frame_surface_2",
            palette.frame_text,
            palette.frame_surface_2,
            4.5,
        ),
        (
            "frame_text/frame_surface_3",
            palette.frame_text,
            palette.frame_surface_3,
            4.5,
        ),
        (
            "toolbar_text/toolbar_surface_2",
            palette.toolbar_text,
            palette.toolbar_surface_2,
            4.5,
        ),
        (
            "toolbar_text/toolbar_surface_3",
            palette.toolbar_text,
            palette.toolbar_surface_3,
            4.5,
        ),
        (
            "folder_fg/folder_surface_2",
            palette.folder_fg,
            palette.folder_surface_2,
            4.5,
        ),
        (
            "folder_fg/folder_surface_3",
            palette.folder_fg,
            palette.folder_surface_3,
            4.5,
        ),
        (
            "message_header_fg/header_surface_2",
            palette.message_header_fg,
            palette.header_surface_2,
            4.5,
        ),
        (
            "message_header_fg/header_surface_3",
            palette.message_header_fg,
            palette.header_surface_3,
            4.5,
        ),
    ]
    for label, fg, bg, min_ratio in text_pairs:
        ratio = contrast_ratio(fg, bg)
        if ratio < min_ratio:
            failures.append(f"{palette.preset_id}: {label} ratio={ratio:.2f} < {min_ratio}")
    return failures


def build_all_packages(build_dir: Path = DEFAULT_BUILD_DIR) -> list[dict]:
    """Build and validate all 103 SignalThemes-Thunderbird .xpi packages."""
    presets = load_presets()
    build_dir.mkdir(parents=True, exist_ok=True)
    built: list[dict] = []

    for preset in presets:
        palette = build_thunderbird_palette(preset)
        failures = validate_palette_contrast(palette)
        if failures:
            raise RuntimeError("Contrast validation failed:\n" + "\n".join(failures))

        manifest = build_manifest(palette)
        css_text = build_experiment_css(palette)
        preview_bytes = render_preview_png(palette)
        icon_bytes = render_icon_png(palette)

        xpi_name = f"{palette.addon_id}.xpi"
        xpi_path = build_dir / xpi_name
        manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")

        with zipfile.ZipFile(
            xpi_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
        ) as zf:
            zf.writestr("manifest.json", manifest_bytes)
            zf.writestr("theme.css", css_text.encode("utf-8"))
            zf.writestr("preview.png", preview_bytes)
            zf.writestr("icon.png", icon_bytes)

        built.append(
            {
                "id": palette.addon_id,
                "preset_id": palette.preset_id,
                "xpi_name": xpi_name,
                "xpi_path": xpi_path,
                "manifest": manifest,
                "palette": palette,
            }
        )

    validate_built_directory(build_dir)
    return built


def validate_built_directory(build_dir: Path = DEFAULT_BUILD_DIR) -> dict:
    """Strictly validate every .xpi archive in build_dir."""
    xpis = sorted(build_dir.glob(f"{ADDON_PREFIX}*{ADDON_SUFFIX}.xpi"))
    if len(xpis) != EXPECTED_PRESET_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_PRESET_COUNT} XPIs in {build_dir}, found {len(xpis)}"
        )

    seen_ids: set[str] = set()
    for xpi_path in xpis:
        with zipfile.ZipFile(xpi_path, "r") as zf:
            names = set(zf.namelist())
            required = {"manifest.json", "theme.css", "preview.png", "icon.png"}
            if not required.issubset(names):
                raise RuntimeError(f"{xpi_path.name} missing entries: {required - names}")

            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            addon_id = manifest["browser_specific_settings"]["gecko"]["id"]
            if not (addon_id.startswith(ADDON_PREFIX) and addon_id.endswith(ADDON_SUFFIX)):
                raise RuntimeError(f"Unexpected addon_id {addon_id!r} in {xpi_path.name}")
            if addon_id in seen_ids:
                raise RuntimeError(f"Duplicate addon_id {addon_id!r}")
            seen_ids.add(addon_id)

            for color_key, color_val in manifest["theme"]["colors"].items():
                if not isinstance(color_val, str) or not HEX_RE.match(color_val):
                    raise RuntimeError(
                        f"{xpi_path.name} invalid hex for {color_key}: {color_val!r}"
                    )

            exp = manifest.get("theme_experiment") or {}
            if exp.get("stylesheet") != "theme.css":
                raise RuntimeError(f"{xpi_path.name} missing theme_experiment.stylesheet")
            for exp_key in (exp.get("colors") or {}).keys():
                if exp_key not in manifest["theme"]["colors"]:
                    raise RuntimeError(
                        f"{xpi_path.name} experiment key {exp_key!r} missing from theme.colors"
                    )

            css = zf.read("theme.css").decode("utf-8")
            required_css_tokens = (
                ":root[lwtheme]",
                "--layout-background-1: var(--st-surface-2)",
                "--layout-background-4",
                "--viewWeekendBackground",
                "--viewMonthOtherBackground: var(--st-surface-3)",
                "--mmBoxBackground: var(--st-folder-surface-2)",
                ".minimonth-nav-section",
                "--folderpane-total-count-background",
                "calendar-minimonth",
                "#today-pane-panel",
                "#MsgHeadersToolbar",
                "#spacesToolbar",
                "#status-bar",
                "#calendar-status-todaypane-button",
                "#offline-status",
            )
            forbidden_css_tokens = (
                "--mmBoxBackground: var(--st-surface-2)",
                "--layout-background-1: var(--st-message-header-bg)",
                "--viewMonthOtherBackground: var(--st-folder-bg)",
            )
            if any(tok not in css for tok in required_css_tokens):
                raise RuntimeError(f"{xpi_path.name} theme.css failed structural check")
            if any(tok in css for tok in forbidden_css_tokens):
                raise RuntimeError(f"{xpi_path.name} theme.css contains forbidden polarity leak")

            with Image.open(io.BytesIO(zf.read("preview.png"))) as prev:
                if prev.size != (680, 92) or prev.mode != "RGB":
                    raise RuntimeError(
                        f"{xpi_path.name} preview.png invalid: {prev.size} {prev.mode}"
                    )
            with Image.open(io.BytesIO(zf.read("icon.png"))) as ico:
                if ico.size != (64, 64) or ico.mode != "RGBA":
                    raise RuntimeError(
                        f"{xpi_path.name} icon.png invalid: {ico.size} {ico.mode}"
                    )

    return {"count": len(xpis), "unique_ids": len(seen_ids)}


def load_built_packages(build_dir: Path = DEFAULT_BUILD_DIR) -> list[dict]:
    """Load metadata for all 103 built .xpi packages from disk."""
    validate_built_directory(build_dir)
    built = []
    for xpi_path in sorted(build_dir.glob(f"{ADDON_PREFIX}*{ADDON_SUFFIX}.xpi")):
        with zipfile.ZipFile(xpi_path, "r") as zf:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        addon_id = manifest["browser_specific_settings"]["gecko"]["id"]
        preset_id = addon_id[len(ADDON_PREFIX) : -len(ADDON_SUFFIX)]
        built.append(
            {
                "id": addon_id,
                "preset_id": preset_id,
                "xpi_name": xpi_path.name,
                "xpi_path": xpi_path,
                "manifest": manifest,
            }
        )
    return built
