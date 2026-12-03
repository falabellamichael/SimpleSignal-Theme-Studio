# SignalThemes-Thunderbird

Thunderbird-only generator and installer for all **103 SignalThemes** from Signal-C (`falabella.simpletheme-1.0.30`), re-architected around Thunderbird 161's actual 7-tile layout hierarchy.

## Thunderbird 7-Tile Mapping

1. **Top Unified Toolbar / Window Frame** (`#navigation-toolbox`, `#unifiedToolbar`) ← `titleBar.activeBackground` / `titleBar.activeForeground`, plus `input.*` search box colors
2. **Tab Bar & Primary Toolbars** (`#tabs-toolbar`, `.mail-toolbox`, `.list-header-bar`) ← `editorGroupHeader.tabsBackground`, `tab.active*`, `tab.inactive*`, with `toolbar` aligned to `tab_selected` so `primaryToolbar.css` stacks cleanly
3. **Spaces Toolbar** (`#spacesToolbar`) ← `activityBar.*`
4. **Folder Pane** (`#folderPane`, `#folderPaneHeaderBar`) ← `sideBar.*` & `editorSuggestWidget.selected*`
5. **Thread Pane / Message List** (`#threadPane`, `#threadTree`) ← `editor.background`, `editor.foreground`, `editor.lineHighlightBackground`, `editor.selectionBackground`
6. **Message Header & Popups** (`#messageHeader`, AppMenu) ← `panel.background`, `panelTitle.activeForeground`, `editorSuggestWidget.*`
7. **Status Bar** (`#status-bar`) ← `statusBar.*`

Every package bundles `manifest.json` (`theme` + scoped `theme_experiment`), `theme.css`, a `680×92` Thunderbird-layout `preview.png`, and a `64×64` `icon.png`.

## Usage

```powershell
python cli.py --build-only
python cli.py --install
python cli.py --verify
```
