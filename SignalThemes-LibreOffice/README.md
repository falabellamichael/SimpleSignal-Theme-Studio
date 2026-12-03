# SignalThemes-LibreOffice

LibreOffice 26.8 extension (`.oxt`) that populates the **LibreOffice Themes** dropdown (`Tools → Options → LibreOffice → Appearance`) with all **103 SignalThemes** from Signal-C (`falabella.simpletheme-1.0.30`), stretching consistently across Start Center, Writer, Calc, Impress, Draw, Math, Base, Basic IDE, and SQL Editor.

## Modules
- `presets_loader.py` — Loads all 103 Signal-C presets and provides WCAG contrast helpers & configmgr-safe naming (`SignalTheme - <Name>`).
- `lo_mapping.py` — Maps each preset to all 93 `org.openoffice.Office.UI/ColorScheme` nodes (application chrome, menus, toolbars, document canvas, Writer, Calc, Draw, Authors 1–9, HTML, BASIC IDE, and SQL Editor) with strict contrast checks.
- `oxt_builder.py` — Builds and XML-validates `build/SignalThemes-LibreOffice.oxt`.
- `lo_installer.py` — Deploys and verifies the `.oxt` via `unopkg.com`.
- `cli.py` — CLI entry point (`--build-only`, `--install`, `--verify`).

## Usage

```powershell
python cli.py --build-only
python cli.py --install
python cli.py --verify
```
