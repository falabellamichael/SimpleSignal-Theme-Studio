"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.RETRO_PALETTES = void 0;
exports.RETRO_PALETTES = [
    {
        id: 'retro-ms-dos', icon: '💾', name: 'MS-DOS', type: 'dark',
        description: 'The MSDOS command prompt: black canvas, silver text, and bright DOS console colors for syntax.',
        canvas: '#000000', chrome: '#141414', panel: '#0c0c0c',
        raised: '#181818', popup: '#1d1d1d', input: '#101010', bubble: '#202020', selection: '#28284d',
        ink: '#c0c0c0', muted: '#aaaaaa', faint: '#929292', border: '#757575',
        accent: '#55ffff', badge: '#aaaaaa', badgeText: '#000000',
        syntax: {
            keywords: '#55ffff', functions: '#ffff55', strings: '#55ff55', variables: '#e0e0e0',
            properties: '#88b8ff', types: '#ff88ff', comments: '#a0a0a0', numbers: '#ffbd55',
            operators: '#c0c0c0', tags: '#ff8e8e',
        },
        workbench: {
            'titleBar.activeBackground': '#0c0c0c',
            'terminalCursor.foreground': '#c0c0c0',
            'terminal.ansiGreen': '#55ff55', 'terminal.ansiCyan': '#55ffff', 'terminal.ansiYellow': '#ffff55',
        },
    },
    {
        id: 'retro-windows-95', icon: '🖥️', name: 'Windows 95', type: 'light',
        description: 'Classic silver controls, a navy title bar, teal desktop accents, and a white editor.',
        canvas: '#ffffff', chrome: '#c0c0c0', panel: '#e6e6e6',
        raised: '#eeeeee', popup: '#e8e8e8', input: '#ffffff', bubble: '#e1efed', selection: '#ccddec',
        ink: '#151515', muted: '#363636', faint: '#484848', border: '#626262',
        accent: '#004747', badge: '#008080', badgeText: '#ffffff',
        syntax: {
            keywords: '#000080', functions: '#633600', strings: '#1a5b29', variables: '#1e1e1e',
            properties: '#005257', types: '#53336b', comments: '#454545', numbers: '#7a2532',
            operators: '#383838', tags: '#23486d',
        },
        workbench: {
            'titleBar.activeBackground': '#000080', 'titleBar.activeForeground': '#ffffff',
            'titleBar.inactiveBackground': '#737373', 'titleBar.inactiveForeground': '#ffffff',
            'editorGroupHeader.tabsBackground': '#c0c0c0', 'tab.inactiveBackground': '#c0c0c0',
            'sideBarSectionHeader.background': '#d4d4d4',
        },
    },
    {
        id: 'retro-windows-xp', icon: '🪟', name: 'Windows XP', type: 'light',
        description: 'Luna blue title bars, a soft task pane, warm window backgrounds, and a green Start-button accent.',
        canvas: '#fffef6', chrome: '#d9e7fd', panel: '#eef3ff',
        raised: '#f0eedf', popup: '#f2f5ff', input: '#fffefa', bubble: '#dceafb', selection: '#c8d9fa',
        ink: '#182d4f', muted: '#374c70', faint: '#4d5d76', border: '#597ab5',
        accent: '#174694', badge: '#397a29', badgeText: '#ffffff',
        syntax: {
            keywords: '#173e8a', functions: '#6c3c00', strings: '#285719', variables: '#1f3455',
            properties: '#005563', types: '#542f77', comments: '#425470', numbers: '#842a36',
            operators: '#33496c', tags: '#0c547c',
        },
        workbench: {
            'titleBar.activeBackground': '#245edb', 'titleBar.activeForeground': '#ffffff',
            'titleBar.inactiveBackground': '#4f74b6', 'titleBar.inactiveForeground': '#ffffff',
            'tab.activeBorderTop': '#397a29', 'sideBarSectionHeader.background': '#c6d9fb',
        },
    },
];
//# sourceMappingURL=retroPalettes.js.map