"""Build and validate the SignalThemes-LibreOffice .oxt extension package."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

from lo_mapping import (
    ALL_COLOR_SCHEME_KEYS,
    VISIBILITY_KEYS,
    LibreOfficeTheme,
    build_libreoffice_theme,
    validate_theme_contrast,
)
from presets_loader import EXPECTED_PRESET_COUNT, hex_to_lo_int, load_presets


EXTENSION_ID = "org.signalthemes.libreoffice"
EXTENSION_VERSION = "1.0.0"
DEFAULT_BUILD_DIR = Path(__file__).resolve().parent / "build"
DEFAULT_OXT_PATH = DEFAULT_BUILD_DIR / "SignalThemes-LibreOffice.oxt"

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <manifest:file-entry manifest:full-path="SignalThemes.xcu" manifest:media-type="application/vnd.sun.star.configuration-data"/>
</manifest:manifest>
"""

DESCRIPTION_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:d="http://openoffice.org/extensions/description/2006"
             xmlns:xlink="http://www.w3.org/1999/xlink">
  <identifier value="{EXTENSION_ID}"/>
  <version value="{EXTENSION_VERSION}"/>
  <display-name>
    <name lang="en">SignalThemes for LibreOffice (103 Themes)</name>
  </display-name>
  <publisher>
    <name lang="en">SignalThemes</name>
  </publisher>
  <dependencies>
    <OpenOffice.org-minimal-version value="4.1" d:name="OpenOffice.org 4.1"/>
  </dependencies>
</description>
"""


def build_xcu_xml(themes: list[LibreOfficeTheme]) -> str:
    """Serialize all 103 themes into LibreOffice org.openoffice.Office.UI XCU XML."""
    oor_ns = "http://openoffice.org/2001/registry"
    ET.register_namespace("oor", oor_ns)

    root = ET.Element(
        f"{{{oor_ns}}}component-data",
        {
            f"{{{oor_ns}}}name": "UI",
            f"{{{oor_ns}}}package": "org.openoffice.Office",
        },
    )
    cs_node = ET.SubElement(root, "node", {f"{{{oor_ns}}}name": "ColorScheme"})
    schemes_node = ET.SubElement(cs_node, "node", {f"{{{oor_ns}}}name": "ColorSchemes"})

    for theme in sorted(themes, key=lambda t: t.scheme_name.lower()):
        t_node = ET.SubElement(
            schemes_node,
            "node",
            {
                f"{{{oor_ns}}}name": theme.scheme_name,
                f"{{{oor_ns}}}op": "replace",
            },
        )
        for key in ALL_COLOR_SCHEME_KEYS:
            entry_node = ET.SubElement(t_node, "node", {f"{{{oor_ns}}}name": key})
            if key in theme.visibility:
                vis_prop = ET.SubElement(
                    entry_node,
                    "prop",
                    {f"{{{oor_ns}}}name": "IsVisible"},
                )
                vis_val = ET.SubElement(vis_prop, "value")
                vis_val.text = "true" if theme.visibility[key] else "false"
            col_prop = ET.SubElement(
                entry_node,
                "prop",
                {f"{{{oor_ns}}}name": "Color"},
            )
            col_val = ET.SubElement(col_prop, "value")
            col_val.text = str(hex_to_lo_int(theme.colors[key]))

    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def validate_oxt(oxt_path: Path) -> dict:
    """Strictly parse and validate the generated .oxt archive and all 103 themes."""
    if not oxt_path.is_file():
        raise FileNotFoundError(f"OXT not found: {oxt_path}")

    with zipfile.ZipFile(oxt_path, "r") as zf:
        names = set(zf.namelist())
        required = {"META-INF/manifest.xml", "description.xml", "SignalThemes.xcu"}
        if not required.issubset(names):
            raise RuntimeError(f"OXT missing required entries: {required - names}")

        ET.fromstring(zf.read("META-INF/manifest.xml").decode("utf-8"))
        desc_root = ET.fromstring(zf.read("description.xml").decode("utf-8"))
        ident = desc_root.find("{http://openoffice.org/extensions/description/2006}identifier")
        if ident is None or ident.get("value") != EXTENSION_ID:
            raise RuntimeError("Invalid extension identifier in description.xml")

        xcu_text = zf.read("SignalThemes.xcu").decode("utf-8")
        if "xs:" in xcu_text and "xmlns:xs=" not in xcu_text:
            raise RuntimeError("SignalThemes.xcu uses xs: prefix without xmlns:xs declaration")
        xcu_root = ET.fromstring(xcu_text)

    oor_ns = "{http://openoffice.org/2001/registry}"
    cs = xcu_root.find(f"node[@{oor_ns}name='ColorScheme']")
    if cs is None:
        raise RuntimeError("Missing ColorScheme node in SignalThemes.xcu")
    if cs.find(f"prop[@{oor_ns}name='CurrentColorScheme']") is not None:
        raise RuntimeError("SignalThemes.xcu must not overwrite CurrentColorScheme")

    schemes = cs.find(f"node[@{oor_ns}name='ColorSchemes']")
    if schemes is None:
        raise RuntimeError("Missing ColorSchemes node in SignalThemes.xcu")

    scheme_nodes = list(schemes.findall("node"))
    if len(scheme_nodes) != EXPECTED_PRESET_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_PRESET_COUNT} schemes in XCU, found {len(scheme_nodes)}"
        )

    seen_names: set[str] = set()
    for s_node in scheme_nodes:
        sname = s_node.get(f"{oor_ns}name")
        if not sname or sname in seen_names:
            raise RuntimeError(f"Duplicate or empty scheme name: {sname!r}")
        seen_names.add(sname)

        entry_nodes = {n.get(f"{oor_ns}name"): n for n in s_node.findall("node")}
        if set(entry_nodes.keys()) != set(ALL_COLOR_SCHEME_KEYS):
            raise RuntimeError(f"Scheme {sname!r} missing/extra keys")

        for k, n in entry_nodes.items():
            c_prop = n.find(f"prop[@{oor_ns}name='Color']")
            if c_prop is None:
                raise RuntimeError(f"Scheme {sname!r} node {k!r} missing Color prop")
            val_el = c_prop.find("value")
            if val_el is None or val_el.text is None:
                raise RuntimeError(f"Scheme {sname!r} node {k!r} missing Color value")
            c_int = int(val_el.text)
            if not (0 <= c_int <= 0xFFFFFF):
                raise RuntimeError(f"Scheme {sname!r} node {k!r} out of range: {c_int}")
            if k in VISIBILITY_KEYS:
                v_prop = n.find(f"prop[@{oor_ns}name='IsVisible']")
                if v_prop is None or v_prop.find("value") is None:
                    raise RuntimeError(f"Scheme {sname!r} node {k!r} missing IsVisible")

    return {
        "oxt_path": str(oxt_path),
        "scheme_count": len(scheme_nodes),
        "keys_per_scheme": len(ALL_COLOR_SCHEME_KEYS),
        "size_bytes": oxt_path.stat().st_size,
    }


def build_oxt(oxt_path: Path = DEFAULT_OXT_PATH) -> dict:
    """Build and validate SignalThemes-LibreOffice.oxt with all 103 themes."""
    presets = load_presets()
    themes: list[LibreOfficeTheme] = []
    failures: list[str] = []

    for preset in presets:
        theme = build_libreoffice_theme(preset)
        failures.extend(validate_theme_contrast(theme))
        themes.append(theme)

    if failures:
        raise RuntimeError("Contrast validation failed:\n" + "\n".join(failures))

    xcu_xml = build_xcu_xml(themes)
    oxt_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        oxt_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as zf:
        zf.writestr("META-INF/manifest.xml", MANIFEST_XML.encode("utf-8"))
        zf.writestr("description.xml", DESCRIPTION_XML.encode("utf-8"))
        zf.writestr("SignalThemes.xcu", xcu_xml.encode("utf-8"))

    summary = validate_oxt(oxt_path)
    summary["contrast_failures"] = 0
    return summary
