"""Install and verify SignalThemes-LibreOffice.oxt via LibreOffice unopkg."""

from __future__ import annotations

from pathlib import Path
import subprocess

from oxt_builder import DEFAULT_OXT_PATH, EXTENSION_ID


UNOPKG_COM = Path(r"C:\Program Files\LibreOffice\program\unopkg.com")


def is_libreoffice_running() -> bool:
    """Return True if any soffice.bin process is currently running."""
    proc = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "if (Get-Process -Name soffice* -ErrorAction SilentlyContinue) { 'RUNNING' } else { 'STOPPED' }",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip() == "RUNNING"


def install_oxt(oxt_path: Path = DEFAULT_OXT_PATH) -> dict:
    """Install SignalThemes-LibreOffice.oxt using LibreOffice's unopkg.com."""
    if not UNOPKG_COM.is_file():
        raise FileNotFoundError(f"unopkg.com not found: {UNOPKG_COM}")
    if not oxt_path.is_file():
        raise FileNotFoundError(f"OXT package not found: {oxt_path}")

    proc = subprocess.run(
        [str(UNOPKG_COM), "add", "--force", str(oxt_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "libreoffice_running": is_libreoffice_running(),
        "oxt_path": str(oxt_path),
    }


def verify_installed() -> dict:
    """Verify org.signalthemes.libreoffice is installed and registered in unopkg."""
    if not UNOPKG_COM.is_file():
        raise FileNotFoundError(f"unopkg.com not found: {UNOPKG_COM}")

    proc = subprocess.run(
        [str(UNOPKG_COM), "list"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    lines = proc.stdout.splitlines()
    block: list[str] = []
    capture = False
    for line in lines:
        if line.strip().startswith("Identifier:"):
            if capture:
                break
            if EXTENSION_ID in line:
                capture = True
        if capture:
            block.append(line)

    block_text = "\n".join(block)
    registered = "is registered: yes" in block_text
    has_xcu = "SignalThemes.xcu" in block_text
    return {
        "found": bool(block),
        "registered": registered,
        "has_xcu": has_xcu,
        "libreoffice_running": is_libreoffice_running(),
        "ok": bool(block) and registered and has_xcu,
        "details": block_text,
    }
