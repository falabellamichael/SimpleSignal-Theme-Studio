"""Load Signal-C SimpleTheme presets and provide LibreOffice color & name utilities."""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess


_REPO_PRESETS_JS = Path(__file__).resolve().parent.parent / "out" / "presets.js"
_INSTALLED_PRESETS_JS = Path(
    r"C:\Users\Falab\.signal-c\extensions\falabella.simpletheme-1.0.30\out\presets.js"
)
PRESETS_JS_PATH = _REPO_PRESETS_JS if _REPO_PRESETS_JS.is_file() else _INSTALLED_PRESETS_JS
EXPECTED_PRESET_COUNT = 103


def strip_alpha(hex_color: str) -> str:
    """Return a normalized 6-character #rrggbb hex string."""
    s = hex_color.strip()
    if not s.startswith("#"):
        raise ValueError(f"Expected hex color, got {hex_color!r}")
    if len(s) == 9:
        return s[:7].lower()
    if len(s) == 7:
        return s.lower()
    if len(s) == 4:
        return ("#" + "".join(ch * 2 for ch in s[1:])).lower()
    raise ValueError(f"Unsupported hex color format: {hex_color!r}")


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert a hex color string to an (r, g, b) integer tuple."""
    s = strip_alpha(hex_color)
    return int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)


def rgb_to_hex(rgb: tuple[float, float, float]) -> str:
    """Convert an (r, g, b) tuple to a #rrggbb hex string."""
    r, g, b = (max(0, min(255, int(round(v)))) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_lo_int(hex_color: str) -> int:
    """Convert #rrggbb into LibreOffice's 24-bit unsigned xs:int color integer."""
    r, g, b = hex_to_rgb(hex_color)
    return (r << 16) | (g << 8) | b


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance in [0.0, 1.0]."""
    r, g, b = hex_to_rgb(hex_color)

    def _linearize(channel: int) -> float:
        x = channel / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return 0.2126 * _linearize(r) + 0.7152 * _linearize(g) + 0.0722 * _linearize(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between foreground and background colors."""
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def blend(c1_hex: str, c2_hex: str, t: float) -> str:
    """Linearly interpolate between c1_hex (t=0) and c2_hex (t=1)."""
    r1, g1, b1 = hex_to_rgb(c1_hex)
    r2, g2, b2 = hex_to_rgb(c2_hex)
    return rgb_to_hex(
        (
            r1 * (1.0 - t) + r2 * t,
            g1 * (1.0 - t) + g2 * t,
            b1 * (1.0 - t) + b2 * t,
        )
    )


def ensure_contrast(fg_hex: str, bg_hex: str, min_ratio: float = 4.5) -> str:
    """Preserve fg_hex if >= min_ratio against bg_hex; else nudge toward white/black."""
    fg = strip_alpha(fg_hex)
    bg = strip_alpha(bg_hex)
    if contrast_ratio(fg, bg) >= min_ratio:
        return fg

    white_ratio = contrast_ratio("#ffffff", bg)
    black_ratio = contrast_ratio("#000000", bg)
    target = "#ffffff" if white_ratio >= black_ratio else "#000000"

    lo, hi = 0.0, 1.0
    best = target
    for _ in range(18):
        mid = (lo + hi) / 2.0
        candidate = blend(fg, target, mid)
        if contrast_ratio(candidate, bg) >= min_ratio:
            best = candidate
            hi = mid
        else:
            lo = mid
    if contrast_ratio(best, bg) < min_ratio:
        return target
    return best


def safe_surface_delta(
    base_bg: str,
    fg_text: str,
    target_t: float,
    candidate: str | None = None,
    min_ratio: float = 4.5,
) -> str:
    """Return candidate or a blended surface keeping >= min_ratio contrast with fg_text."""
    base = strip_alpha(base_bg)
    fg = strip_alpha(fg_text)
    if candidate:
        cand = strip_alpha(candidate)
        if contrast_ratio(fg, cand) >= min_ratio:
            return cand
    for factor in (1.0, 0.75, 0.5, 0.25):
        blended = blend(base, fg, target_t * factor)
        if contrast_ratio(fg, blended) >= min_ratio:
            return blended
    pole = "#ffffff" if relative_luminance(fg) < 0.2 else "#000000"
    shifted = blend(base, pole, min(0.2, target_t * 0.5))
    return shifted if contrast_ratio(fg, shifted) >= min_ratio else base


def clean_scheme_name(preset_name: str) -> str:
    """Build a clean, configmgr-safe LibreOffice ColorScheme name from preset name."""
    # Keep ASCII letters, digits, spaces, and hyphens; replace '&' with 'and'
    text = preset_name.replace("&", " and ")
    text = re.sub(r"[\u200d\ufe0e\ufe0f]", "", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"['\"()\[\]/\\:]", "", text)
    text = re.sub(r"[^A-Za-z0-9 \-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -")
    return f"SignalTheme - {text}"


def load_presets(presets_js_path: Path = PRESETS_JS_PATH) -> list[dict]:
    """Load and validate all 103 SignalTheme presets and their clean scheme names."""
    if not presets_js_path.is_file():
        raise FileNotFoundError(f"Presets file not found: {presets_js_path}")

    node_script = (
        "const { THEME_PRESETS } = require(process.argv[1]); "
        "process.stdout.write(JSON.stringify(THEME_PRESETS));"
    )
    proc = subprocess.run(
        ["node", "-e", node_script, str(presets_js_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    presets = json.loads(proc.stdout)
    if len(presets) != EXPECTED_PRESET_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_PRESET_COUNT} presets, found {len(presets)}"
        )
    ids = [p["id"] for p in presets]
    if len(set(ids)) != EXPECTED_PRESET_COUNT:
        raise RuntimeError("Preset IDs are not unique")
    clean_names = [clean_scheme_name(p["name"]) for p in presets]
    if len(set(clean_names)) != EXPECTED_PRESET_COUNT:
        raise RuntimeError("Clean LibreOffice scheme names are not unique")
    return presets
