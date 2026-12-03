# SimpleTheme 🎨⚡

**Visual Live Theme Designer & Syntax Highlighting Customizer for VS Code**

Design, customize, preview, live-apply, export, and manage your own custom themes and syntax token highlighting in VS Code with instant real-time feedback.

![SimpleTheme](media/logo.png)

---

## ✨ Features

- 🎨 **Visual Theme Studio**: Interactive webview with Simple Mode (6 Master Colors) and Advanced Mode (30+ Granular Tokens).
- ⚡ **Instant Live Apply**: Colors update directly in `workbench.colorCustomizations` and `editor.tokenColorCustomizations` in real time with zero restart required.
- 🌟 **Curated Presets Library**: 1-Click application of designer themes:
  - 🍋 **Lemonade Dark** (Citrus obsidian with neon yellow & lime glow)
  - 🍹 **Lemonade Light** (Iced lemonade cream with summer citrus & lime)
  - ☀️ **Solarized Light** (Authentic Ethan Schoonover cream & blue)
  - 🏖️ **Solarized Warm Sand** (Warm desert amber & sand)
  - ☕ **Warm Latte & Paper** (Cozy cream, coffee brown & terracotta)
  - 🍂 **Autumn Amber Light** (Warm golden sunlight & rust)
  - 📜 **Cozy Sepia & Parchment** (Antique manuscript reading tones)
  - ⚡ **Cyberpunk Neon** (OLED Black with electric yellow & cyan)
  - 🌃 **Tokyo Night** (Downtown Tokyo blue & soft lavender)
  - 🧛 **Dracula Pro** (Dark slate with pastel violet & green)
  - 🐱 **Catppuccin Mocha** (Cozy soothing pastel dark)
  - ❄️ **Nord Frost** (Arctic Scandinavian slate & blue)
  - 🌑 **OLED Pure Black** (Pitch black `#000000` with emerald green)
  - ☀️ **Clean Minimalist Light** (Crisp modern daytime palette)
- 💾 **Profile Management**: Save, load, rename, and organize unlimited personalized custom theme variations.
- 📦 **Standalone Theme Generator**: Export your theme directly into an installable standalone VS Code theme extension (`.vsix`) with proper `themes/<theme>-color-theme.json` and manifest.
- 🛠️ **Sidebar TreeView & Status Bar**: Fast access to preset switching and quick color tweakers (Accent, Editor Background, Sidebar Background).

---

## 🌍 Atlas Collection

Open **SimpleTheme → Presets → Atlas (10)** to browse and apply the collection. You can also run **SimpleTheme: Load Theme Preset…** and search by name. These are Studio presets, not entries in VS Code’s standard Color Theme picker.

| Dark | Palette | Light | Palette |
| --- | --- | --- | --- |
| Reykjavík Aurora | Basalt, mint, and violet | Amalfi Coast | Whitewash, Mediterranean blue, and lemon |
| Petra Afterglow | Rose sandstone, copper, and plum | Chefchaouen Blue | Cobalt, indigo, and terracotta |
| Kyoto Maple | Cedar green, vermilion, and ginkgo gold | Jaipur Sandstone | Rose sandstone and marigold |
| New Orleans Twilight | Ironwork violet, brass, and jade | Salar de Uyuni | White salt, lilac reflections, and horizon blue |
| Patagonia Blue Hour | Cold slate, glacial blue, and ice teal | Great Barrier Reef | Sea glass, blue-green, and coral pink |

Each preset defines all 84 Studio UI roles and 10 syntax roles. Atlas checks also cover syntax on selected and current lines, fenced chat code, input hints, focus rings, and popup and chat borders.

## Retro PC Presets

Open **SimpleTheme → Presets → Creative & Retro**, or run **SimpleTheme: Load Theme Preset…** and search by name.

- **MS-DOS** — black canvas, silver prompt text, and bright DOS console colors for syntax.
- **Windows 95** — silver controls, a navy title bar, and teal desktop accents.
- **Windows XP** — Luna blue title bar, a light task pane, and a green Start-button accent.

## 🚀 Quick Start

1. Open the Command Palette (**`Ctrl + Shift + P`**) and run:
   ```
   SimpleTheme: Open Visual Theme Studio
   ```
2. Or click the **`🎨 SimpleTheme`** icon in your VS Code Activity Bar.
3. Pick a preset or tweak any UI & Syntax colors to your liking.
4. Click **`✨ Apply to VS Code`** to immediately transform your workspace!

---

## 🧩 Companion App Ports

All 103 curated presets can also be built and installed for desktop mail and office suites:

- **Thunderbird (`SignalThemes-Thunderbird`)**:
  ```powershell
  python SignalThemes-Thunderbird/cli.py --build-only
  python SignalThemes-Thunderbird/cli.py --install
  python SignalThemes-Thunderbird/cli.py --verify
  ```
- **LibreOffice (`SignalThemes-LibreOffice`)**:
  ```powershell
  python SignalThemes-LibreOffice/cli.py --build-only
  python SignalThemes-LibreOffice/cli.py --install
  python SignalThemes-LibreOffice/cli.py --verify
  ```

---

## 📄 License
MIT © Michael Falabella
