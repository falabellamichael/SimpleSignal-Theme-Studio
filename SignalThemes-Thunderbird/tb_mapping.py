"""Thunderbird-only 7-tile layout mapping, manifest builder, and experiment CSS."""

from __future__ import annotations

from dataclasses import dataclass

from presets_loader import (
    blend,
    contrast_ratio,
    ensure_contrast,
    normalize_hex,
    relative_luminance,
)


ADDON_PREFIX = "signalthemes-thunderbird-"
ADDON_SUFFIX = "@signalthemes.thunderbird"
THEME_VERSION = "2.2.0"
THEME_AUTHOR = "SignalThemes-Thunderbird"


@dataclass(frozen=True)
class ThunderbirdPalette:
    """Color palette ordered in Thunderbird 161's actual 7-tile layout hierarchy."""

    preset_id: str
    preset_name: str
    description: str
    addon_id: str

    # Tile 1 — Top Unified Toolbar / Window Frame (#navigation-toolbox, #unifiedToolbar)
    frame: str
    frame_inactive: str
    frame_text: str
    field_bg: str
    field_text: str
    field_border: str
    field_focus_border: str
    field_highlight_bg: str
    field_highlight_text: str

    # Tile 2 — Tab Bar & Primary Toolbar (#tabs-toolbar, .mail-toolbox, .list-header-bar)
    tabs_bar_bg: str
    tab_selected_bg: str
    tab_selected_text: str
    tab_line: str
    tab_inactive_bg: str
    tab_inactive_text: str
    toolbar: str
    toolbar_text: str
    icons: str
    icons_attention: str
    button_hover: str
    button_active: str

    # Tile 3 — Spaces Toolbar (#spacesToolbar, far-left vertical rail)
    spaces_bg: str
    spaces_fg: str
    spaces_active_bg: str
    spaces_active_fg: str
    spaces_badge_bg: str
    spaces_badge_fg: str

    # Tile 4 — Folder Pane (#folderPane, left tree)
    folder_bg: str
    folder_fg: str
    folder_border: str
    folder_highlight_bg: str
    folder_highlight_fg: str
    folder_highlight_border: str

    # Tile 5 — Thread Pane / Message List (#threadPane, center list)
    thread_bg: str
    thread_fg: str
    thread_muted_fg: str
    thread_hover_bg: str
    thread_selected_bg: str
    thread_selected_fg: str

    # Tile 6 — Message Header & Popups (#messageHeader, AppMenu)
    message_header_bg: str
    message_header_fg: str
    popup_bg: str
    popup_fg: str
    popup_border: str
    popup_highlight_bg: str
    popup_highlight_fg: str

    # Tile 7 — Status Bar (#status-bar, bottom bar)
    statusbar_bg: str
    statusbar_fg: str

    # Shared accent, borders, derived surfaces, and Thunderbird scheme attributes
    accent: str
    accent_fg: str
    accent_on_thread: str
    accent_on_folder: str
    border: str
    surface_2: str
    surface_3: str
    surface_4: str
    frame_surface_2: str
    frame_surface_3: str
    toolbar_surface_2: str
    toolbar_surface_3: str
    folder_surface_2: str
    folder_surface_3: str
    header_surface_2: str
    header_surface_3: str
    folder_muted_fg: str
    chrome_color_scheme: str
    content_color_scheme: str


def _safe_surface_delta(
    base_bg: str,
    fg_text: str,
    target_t: float,
    candidate: str | None = None,
) -> str:
    """Return candidate or a blended hover/active surface keeping >= 4.5:1 text contrast."""
    if candidate and contrast_ratio(fg_text, candidate) >= 4.5:
        return candidate
    for factor in (1.0, 0.75, 0.5, 0.25):
        blended = blend(base_bg, fg_text, target_t * factor)
        if contrast_ratio(fg_text, blended) >= 4.5:
            return blended
    pole = "#ffffff" if relative_luminance(fg_text) < 0.2 else "#000000"
    shifted = blend(base_bg, pole, min(0.2, target_t * 0.5))
    return shifted if contrast_ratio(fg_text, shifted) >= 4.5 else base_bg


def build_thunderbird_palette(preset: dict) -> ThunderbirdPalette:
    """Map a Signal-C preset into Thunderbird 161's exact 7-tile layout order."""
    c = preset["colors"]
    preset_id = preset["id"]
    preset_name = preset["name"]
    accent = normalize_hex(preset.get("accentColor") or c["focusBorder"])
    border = normalize_hex(c["editorSuggestWidget.border"])

    # Tile 1: Unified Toolbar / Window Frame
    frame = normalize_hex(c["titleBar.activeBackground"])
    frame_inactive = normalize_hex(c["titleBar.inactiveBackground"])
    frame_text = ensure_contrast(c["titleBar.activeForeground"], frame, 4.5)

    field_bg = normalize_hex(c["input.background"])
    field_text = ensure_contrast(c["input.foreground"], field_bg, 4.5)
    field_border = border
    field_focus_border = normalize_hex(c.get("focusBorder") or accent)
    field_highlight_bg = normalize_hex(c.get("badge.background") or accent)
    field_highlight_text = ensure_contrast(c["badge.foreground"], field_highlight_bg, 4.5)

    # Tile 2: Tab Bar & Primary Toolbar (toolbar == tab_selected so primaryToolbar.css stacks cleanly)
    tabs_bar_bg = normalize_hex(c["editorGroupHeader.tabsBackground"])
    tab_selected_bg = normalize_hex(c["tab.activeBackground"])
    tab_selected_text = ensure_contrast(c["tab.activeForeground"], tab_selected_bg, 4.5)
    tab_line = normalize_hex(c.get("tab.activeBorderTop") or accent)
    tab_inactive_bg = normalize_hex(c["tab.inactiveBackground"])
    tab_inactive_text = ensure_contrast(c["tab.inactiveForeground"], tab_inactive_bg, 4.5)

    toolbar = tab_selected_bg
    toolbar_text = tab_selected_text
    icon_fg = normalize_hex(c["icon.foreground"])
    icons = icon_fg if contrast_ratio(icon_fg, toolbar) >= 3.0 else toolbar_text
    icons_attention = accent if contrast_ratio(accent, toolbar) >= 3.0 else toolbar_text

    tab_hover = normalize_hex(c["tab.hoverBackground"])
    button_hover = _safe_surface_delta(toolbar, toolbar_text, 0.12, candidate=tab_hover)
    button_active = _safe_surface_delta(toolbar, toolbar_text, 0.22)

    # Tile 3: Spaces Toolbar (far-left vertical rail)
    spaces_bg = normalize_hex(c["activityBar.background"])
    spaces_fg = ensure_contrast(c["activityBar.foreground"], spaces_bg, 3.0)
    spaces_active_bg = normalize_hex(c.get("activityBarBadge.background") or accent)
    spaces_active_fg = ensure_contrast(c["activityBarBadge.foreground"], spaces_active_bg, 4.5)
    spaces_badge_bg = field_highlight_bg
    spaces_badge_fg = field_highlight_text

    # Tile 4: Folder Pane (left tree)
    folder_bg = normalize_hex(c["sideBar.background"])
    folder_fg = ensure_contrast(c["sideBar.foreground"], folder_bg, 4.5)
    folder_border = normalize_hex(c["panel.border"])
    folder_highlight_bg = normalize_hex(c["editorSuggestWidget.selectedBackground"])
    folder_highlight_fg = ensure_contrast(
        c["editorSuggestWidget.selectedForeground"], folder_highlight_bg, 4.5
    )
    folder_highlight_border = field_focus_border

    # Tile 5: Thread Pane / Message List (center/main list)
    thread_bg = normalize_hex(c["editor.background"])
    thread_fg = ensure_contrast(c["editor.foreground"], thread_bg, 4.5)
    thread_muted_fg = ensure_contrast(c["descriptionForeground"], thread_bg, 3.0)
    raw_hover = normalize_hex(c["editor.lineHighlightBackground"])
    thread_hover_bg = _safe_surface_delta(thread_bg, thread_fg, 0.08, candidate=raw_hover)
    thread_selected_bg = normalize_hex(c["editor.selectionBackground"])
    thread_selected_fg = ensure_contrast(thread_fg, thread_selected_bg, 4.5)

    # Tile 6: Message Header & Popups
    message_header_bg = normalize_hex(c["panel.background"])
    message_header_fg = ensure_contrast(
        c["panelTitle.activeForeground"], message_header_bg, 4.5
    )
    popup_bg = normalize_hex(c["editorSuggestWidget.background"])
    popup_fg = ensure_contrast(c["editorSuggestWidget.foreground"], popup_bg, 4.5)
    popup_border = border
    popup_highlight_bg = folder_highlight_bg
    popup_highlight_fg = folder_highlight_fg

    # Tile 7: Status Bar (bottom bar)
    statusbar_bg = normalize_hex(c["statusBar.background"])
    statusbar_fg = ensure_contrast(c["statusBar.foreground"], statusbar_bg, 4.5)

    # Derived secondary/widget surfaces and contrast-safe accent tokens
    surface_2 = _safe_surface_delta(thread_bg, thread_fg, 0.06)
    surface_3 = _safe_surface_delta(thread_bg, thread_fg, 0.11)
    surface_4 = _safe_surface_delta(thread_bg, thread_fg, 0.16)
    frame_surface_2 = _safe_surface_delta(frame, frame_text, 0.08)
    frame_surface_3 = _safe_surface_delta(frame, frame_text, 0.15)
    toolbar_surface_2 = _safe_surface_delta(toolbar, toolbar_text, 0.08)
    toolbar_surface_3 = _safe_surface_delta(toolbar, toolbar_text, 0.15)
    folder_surface_2 = _safe_surface_delta(folder_bg, folder_fg, 0.08)
    folder_surface_3 = _safe_surface_delta(folder_bg, folder_fg, 0.15)
    header_surface_2 = _safe_surface_delta(message_header_bg, message_header_fg, 0.08)
    header_surface_3 = _safe_surface_delta(message_header_bg, message_header_fg, 0.15)
    accent_fg = ensure_contrast(field_highlight_text, accent, 4.5)
    accent_on_thread = ensure_contrast(accent, thread_bg, 4.5)
    accent_on_folder = ensure_contrast(accent, folder_bg, 4.5)
    folder_muted_fg = ensure_contrast(c["descriptionForeground"], folder_bg, 3.0)

    thread_is_light = relative_luminance(thread_bg) > 0.45
    folder_is_light = relative_luminance(folder_bg) > 0.45
    if thread_is_light and folder_is_light:
        chrome_scheme = "light"
    elif not thread_is_light and not folder_is_light:
        chrome_scheme = "dark"
    else:
        chrome_scheme = "light" if preset.get("type") == "light" else "dark"
    content_scheme = "light" if thread_is_light else "dark"

    description = (
        preset.get("description")
        or f"{preset_name} theme tailored for Thunderbird 7-pane layout."
    )

    return ThunderbirdPalette(
        preset_id=preset_id,
        preset_name=preset_name,
        description=description,
        addon_id=f"{ADDON_PREFIX}{preset_id}{ADDON_SUFFIX}",
        frame=frame,
        frame_inactive=frame_inactive,
        frame_text=frame_text,
        field_bg=field_bg,
        field_text=field_text,
        field_border=field_border,
        field_focus_border=field_focus_border,
        field_highlight_bg=field_highlight_bg,
        field_highlight_text=field_highlight_text,
        tabs_bar_bg=tabs_bar_bg,
        tab_selected_bg=tab_selected_bg,
        tab_selected_text=tab_selected_text,
        tab_line=tab_line,
        tab_inactive_bg=tab_inactive_bg,
        tab_inactive_text=tab_inactive_text,
        toolbar=toolbar,
        toolbar_text=toolbar_text,
        icons=icons,
        icons_attention=icons_attention,
        button_hover=button_hover,
        button_active=button_active,
        spaces_bg=spaces_bg,
        spaces_fg=spaces_fg,
        spaces_active_bg=spaces_active_bg,
        spaces_active_fg=spaces_active_fg,
        spaces_badge_bg=spaces_badge_bg,
        spaces_badge_fg=spaces_badge_fg,
        folder_bg=folder_bg,
        folder_fg=folder_fg,
        folder_border=folder_border,
        folder_highlight_bg=folder_highlight_bg,
        folder_highlight_fg=folder_highlight_fg,
        folder_highlight_border=folder_highlight_border,
        thread_bg=thread_bg,
        thread_fg=thread_fg,
        thread_muted_fg=thread_muted_fg,
        thread_hover_bg=thread_hover_bg,
        thread_selected_bg=thread_selected_bg,
        thread_selected_fg=thread_selected_fg,
        message_header_bg=message_header_bg,
        message_header_fg=message_header_fg,
        popup_bg=popup_bg,
        popup_fg=popup_fg,
        popup_border=popup_border,
        popup_highlight_bg=popup_highlight_bg,
        popup_highlight_fg=popup_highlight_fg,
        statusbar_bg=statusbar_bg,
        statusbar_fg=statusbar_fg,
        accent=accent,
        accent_fg=accent_fg,
        accent_on_thread=accent_on_thread,
        accent_on_folder=accent_on_folder,
        border=border,
        surface_2=surface_2,
        surface_3=surface_3,
        surface_4=surface_4,
        frame_surface_2=frame_surface_2,
        frame_surface_3=frame_surface_3,
        toolbar_surface_2=toolbar_surface_2,
        toolbar_surface_3=toolbar_surface_3,
        folder_surface_2=folder_surface_2,
        folder_surface_3=folder_surface_3,
        header_surface_2=header_surface_2,
        header_surface_3=header_surface_3,
        folder_muted_fg=folder_muted_fg,
        chrome_color_scheme=chrome_scheme,
        content_color_scheme=content_scheme,
    )


def build_manifest(palette: ThunderbirdPalette) -> dict:
    """Build a Thunderbird 161 static theme manifest with theme_experiment support."""
    colors = {
        # Standard Thunderbird ThemeType.colors keys
        "frame": palette.frame,
        "frame_inactive": palette.frame_inactive,
        "tab_background_text": palette.frame_text,
        "tab_selected": palette.tab_selected_bg,
        "tab_text": palette.tab_selected_text,
        "tab_line": palette.tab_line,
        "tab_loading": palette.accent,
        "tab_background_separator": palette.border,
        "toolbar": palette.toolbar,
        "toolbar_text": palette.toolbar_text,
        "toolbar_top_separator": palette.border,
        "toolbar_bottom_separator": palette.border,
        "toolbar_vertical_separator": palette.border,
        "icons": palette.icons,
        "icons_attention": palette.icons_attention,
        "button_background_hover": palette.button_hover,
        "button_background_active": palette.button_active,
        "toolbar_field": palette.field_bg,
        "toolbar_field_text": palette.field_text,
        "toolbar_field_border": palette.field_border,
        "toolbar_field_focus": palette.field_bg,
        "toolbar_field_text_focus": palette.field_text,
        "toolbar_field_border_focus": palette.field_focus_border,
        "toolbar_field_highlight": palette.field_highlight_bg,
        "toolbar_field_highlight_text": palette.field_highlight_text,
        "popup": palette.popup_bg,
        "popup_text": palette.popup_fg,
        "popup_border": palette.popup_border,
        "popup_highlight": palette.popup_highlight_bg,
        "popup_highlight_text": palette.popup_highlight_fg,
        "sidebar": palette.folder_bg,
        "sidebar_text": palette.folder_fg,
        "sidebar_border": palette.folder_border,
        "sidebar_highlight": palette.folder_highlight_bg,
        "sidebar_highlight_text": palette.folder_highlight_fg,
        "sidebar_highlight_border": palette.folder_highlight_border,
        # Thunderbird-specific experiment color keys
        "frame_text": palette.frame_text,
        "spaces_bg": palette.spaces_bg,
        "spaces_fg": palette.spaces_fg,
        "spaces_active_bg": palette.spaces_active_bg,
        "spaces_active_fg": palette.spaces_active_fg,
        "spaces_badge_bg": palette.spaces_badge_bg,
        "spaces_badge_fg": palette.spaces_badge_fg,
        "tabs_bar_bg": palette.tabs_bar_bg,
        "tab_inactive_bg": palette.tab_inactive_bg,
        "tab_inactive_fg": palette.tab_inactive_text,
        "thread_bg": palette.thread_bg,
        "thread_fg": palette.thread_fg,
        "thread_muted_fg": palette.thread_muted_fg,
        "thread_hover_bg": palette.thread_hover_bg,
        "thread_selected_bg": palette.thread_selected_bg,
        "thread_selected_fg": palette.thread_selected_fg,
        "message_header_bg": palette.message_header_bg,
        "message_header_fg": palette.message_header_fg,
        "statusbar_bg": palette.statusbar_bg,
        "statusbar_fg": palette.statusbar_fg,
        "tb_accent": palette.accent,
        "tb_border": palette.border,
        "st_surface_2": palette.surface_2,
        "st_surface_3": palette.surface_3,
        "st_surface_4": palette.surface_4,
        "st_frame_surface_2": palette.frame_surface_2,
        "st_frame_surface_3": palette.frame_surface_3,
        "st_toolbar_surface_2": palette.toolbar_surface_2,
        "st_toolbar_surface_3": palette.toolbar_surface_3,
        "st_folder_surface_2": palette.folder_surface_2,
        "st_folder_surface_3": palette.folder_surface_3,
        "st_header_surface_2": palette.header_surface_2,
        "st_header_surface_3": palette.header_surface_3,
        "st_accent_fg": palette.accent_fg,
        "st_accent_on_thread": palette.accent_on_thread,
        "st_accent_on_folder": palette.accent_on_folder,
        "st_folder_bg": palette.folder_bg,
        "st_folder_fg": palette.folder_fg,
        "st_folder_muted_fg": palette.folder_muted_fg,
    }

    theme_experiment = {
        "stylesheet": "theme.css",
        "colors": {
            "frame_text": "--st-frame-text",
            "spaces_bg": "--spaces-bg-color",
            "spaces_fg": "--spaces-button-text-color",
            "spaces_active_bg": "--spaces-button-active-bg-color",
            "spaces_active_fg": "--spaces-button-active-text-color",
            "spaces_badge_bg": "--spaces-button-badge-bg-color",
            "spaces_badge_fg": "--spaces-button-badge-text-color",
            "tabs_bar_bg": "--st-tabs-bar-bg",
            "tab_inactive_bg": "--st-tab-inactive-bg",
            "tab_inactive_fg": "--st-tab-inactive-fg",
            "thread_bg": "--st-thread-bg",
            "thread_fg": "--st-thread-fg",
            "thread_muted_fg": "--st-thread-muted-fg",
            "thread_hover_bg": "--st-thread-hover-bg",
            "thread_selected_bg": "--st-thread-selected-bg",
            "thread_selected_fg": "--st-thread-selected-fg",
            "message_header_bg": "--st-message-header-bg",
            "message_header_fg": "--st-message-header-fg",
            "statusbar_bg": "--st-statusbar-bg",
            "statusbar_fg": "--st-statusbar-fg",
            "tb_accent": "--st-accent",
            "tb_border": "--st-border",
            "st_surface_2": "--st-surface-2",
            "st_surface_3": "--st-surface-3",
            "st_surface_4": "--st-surface-4",
            "st_frame_surface_2": "--st-frame-surface-2",
            "st_frame_surface_3": "--st-frame-surface-3",
            "st_toolbar_surface_2": "--st-toolbar-surface-2",
            "st_toolbar_surface_3": "--st-toolbar-surface-3",
            "st_folder_surface_2": "--st-folder-surface-2",
            "st_folder_surface_3": "--st-folder-surface-3",
            "st_header_surface_2": "--st-header-surface-2",
            "st_header_surface_3": "--st-header-surface-3",
            "st_accent_fg": "--st-accent-fg",
            "st_accent_on_thread": "--st-accent-on-thread",
            "st_accent_on_folder": "--st-accent-on-folder",
            "st_folder_bg": "--st-folder-bg",
            "st_folder_fg": "--st-folder-fg",
            "st_folder_muted_fg": "--st-folder-muted-fg",
        },
    }

    return {
        "manifest_version": 2,
        "name": f"SignalThemes-Thunderbird \u2014 {palette.preset_name}",
        "version": THEME_VERSION,
        "description": palette.description,
        "author": THEME_AUTHOR,
        "icons": {"64": "icon.png"},
        "browser_specific_settings": {
            "gecko": {
                "id": palette.addon_id,
                "strict_min_version": "115.0",
            }
        },
        "theme": {
            "properties": {
                "color_scheme": palette.chrome_color_scheme,
                "content_color_scheme": palette.content_color_scheme,
            },
            "colors": colors,
        },
        "theme_experiment": theme_experiment,
    }


def build_experiment_css(palette: ThunderbirdPalette) -> str:
    """Generate scoped chrome-only CSS aligning all Thunderbird pages and panes."""
    return f"""/* SignalThemes-Thunderbird: {palette.preset_id} (v{THEME_VERSION}) */
:root[lwtheme] {{
  --tree-view-bg: var(--st-thread-bg);
  --tree-view-color: var(--st-thread-fg);
  --layout-background-0: var(--st-thread-bg);
  --layout-background-1: var(--st-surface-2);
  --layout-background-2: var(--st-surface-2);
  --layout-background-3: var(--st-surface-3);
  --layout-background-4: var(--st-surface-4);
  --layout-color-0: var(--st-thread-fg);
  --layout-color-1: var(--st-thread-fg);
  --layout-color-2: var(--st-thread-muted-fg);
  --layout-color-3: var(--st-thread-muted-fg);
  --layout-border-0: var(--st-border);
  --layout-border-1: var(--st-border);
  --layout-border-2: var(--st-border);
  --button-background-color: var(--st-surface-3);
  --button-text-color: var(--st-thread-fg);
  --button-hover-background-color: var(--st-surface-4);
  --button-active-background-color: var(--st-thread-selected-bg);
  --tree-card-background: var(--st-thread-bg);
  --listbox-hover: var(--st-thread-hover-bg);
  --listbox-focused-selected-bg: var(--st-thread-selected-bg);
  --listbox-selected-bg: color-mix(in srgb, var(--st-thread-bg) 35%, var(--st-thread-selected-bg));
  --listbox-selected-color: var(--st-thread-selected-fg);

  /* Calendar view tokens (strictly same-polarity with thread_bg) */
  --viewColor: var(--st-thread-fg);
  --viewBackground: var(--st-thread-bg);
  --viewBorderColor: var(--st-border);
  --viewCalendarHeaderBackground: var(--st-surface-2);
  --viewHighlightBorderColor: var(--st-accent);
  --viewTodayColor: var(--st-thread-fg);
  --viewTodayBackground: color-mix(in srgb, var(--st-thread-bg) 88%, var(--st-accent));
  --viewTodayLabelColor: var(--st-accent-fg);
  --viewTodayLabelBackground: var(--st-accent);
  --viewTodayOffBackground: color-mix(in srgb, var(--st-surface-2) 86%, var(--st-accent));
  --viewTodayDayLabelBackground: color-mix(in srgb, var(--st-accent) 20%, var(--st-thread-bg));
  --viewTodayWeekendBackground: color-mix(in srgb, var(--st-surface-2) 85%, var(--st-accent));
  --viewWeekendBackground: var(--st-surface-2);
  --viewHeaderSelectedBackground: color-mix(in srgb, var(--st-accent) 25%, var(--st-thread-bg));
  --viewDayBoxSelectedBackground: var(--st-thread-selected-bg);
  --viewDayBoxOffSelectedBackground: color-mix(in srgb, var(--st-surface-2) 45%, var(--st-thread-selected-bg));
  --viewDayBoxOtherSelectedBackground: color-mix(in srgb, var(--st-surface-3) 45%, var(--st-thread-selected-bg));
  --viewMonthOtherBackground: var(--st-surface-3);
  --viewMonthDayOtherBackground: var(--st-surface-4);
  --viewMonthDayBoxSelectedColor: var(--st-thread-selected-fg);
  --viewMonthDayBoxLabelColor: var(--st-thread-fg);
  --viewMonthWeekLabelBackground: var(--st-surface-3);
  --viewMonthDayOffLabelBackground: var(--st-surface-2);
  --viewOffTimeBackground: var(--st-surface-2);
  --viewTimeBoxColor: var(--st-thread-muted-fg);
  --viewDayLabelSelectedColor: var(--st-accent-fg);
  --viewDayLabelSelectedBackground: var(--st-accent);
  --calendar-view-toggle-background: var(--st-folder-surface-2);
  --calendar-view-toggle-hover-background: var(--st-folder-surface-3);
  --calendar-view-toggle-active-background: var(--st-accent);
  --calendar-view-toggle-selected-background: var(--st-accent);
  --calendar-view-toggle-selected-hover-background: var(--st-accent);
  --calendar-view-toggle-border-color: var(--st-border);
}}

/* Tile 1: Unified Toolbar / Window Frame (isolated button & icon scope) */
:root[lwtheme] #navigation-toolbox,
:root[lwtheme] unified-toolbar,
:root[lwtheme] #unifiedToolbar {{
  background-color: var(--lwt-accent-color) !important;
  color: var(--st-frame-text) !important;
  --button-background-color: var(--st-frame-surface-2);
  --button-text-color: var(--st-frame-text);
  --button-hover-background-color: var(--st-frame-surface-3);
  --toolbarbutton-icon-fill: var(--st-frame-text);
  --lwt-text-color: var(--st-frame-text);
}}

/* Tile 2: Tab Bar & Primary Toolbars */
:root[lwtheme] #tabs-toolbar {{
  background-color: var(--st-tabs-bar-bg) !important;
  color: var(--st-tab-inactive-fg) !important;
  border-block-end: 1px solid var(--st-border) !important;
}}

:root[lwtheme] #tabs-toolbar .tabmail-tab:not([selected]) .tab-background {{
  background-color: var(--st-tab-inactive-bg) !important;
}}

:root[lwtheme] #tabs-toolbar .tabmail-tab:not([selected]) {{
  color: var(--st-tab-inactive-fg) !important;
}}

:root[lwtheme] #tabs-toolbar .tabmail-tab[selected] .tab-line {{
  background-color: var(--lwt-tab-line-color) !important;
}}

/* Tile 3: Spaces Toolbar */
:root[lwtheme] #spacesToolbar {{
  background-color: var(--spaces-bg-color) !important;
  background-image: none !important;
  color: var(--spaces-button-text-color) !important;
  border-inline-end: 1px solid var(--st-border) !important;
}}

:root[lwtheme] #spacesToolbarCollapse,
:root[lwtheme] #spacesToolbarReveal {{
  color: var(--spaces-button-text-color) !important;
}}

/* Tile 4 & Sidebar Polarity Scope: Folder Pane, Calendar Sidebar, Mini-Month, Today Pane, Books, Chat */
:root[lwtheme] #folderPane,
:root[lwtheme] #folderPaneHeaderBar,
:root[lwtheme] #calSidebar,
:root[lwtheme] #view-box,
:root[lwtheme] #calendarViewHeader,
:root[lwtheme] calendar-minimonth,
:root[lwtheme] #today-pane-panel,
:root[lwtheme] #booksPane,
:root[lwtheme] #chatPanel #listPaneBox,
:root[lwtheme] #chatPanel #contextPane {{
  --button-background-color: var(--st-folder-surface-2);
  --button-text-color: var(--st-folder-fg);
  --button-hover-background-color: var(--st-folder-surface-3);
  --button-active-background-color: var(--sidebar-highlight-background-color);
  --toolbarbutton-icon-fill: var(--st-folder-fg);
  --lwt-text-color: var(--st-folder-fg);
}}

:root[lwtheme] #folderPane,
:root[lwtheme] #folderPaneHeaderBar {{
  background-color: var(--sidebar-background-color) !important;
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #folderPane {{
  border-inline-end: 1px solid var(--sidebar-border-color) !important;
  --folderpane-total-count-background: var(--st-folder-surface-3);
  --folderpane-total-count-text: var(--st-folder-fg);
  --folderpane-unread-count-background: var(--st-accent);
  --folderpane-unread-count-text: var(--st-accent-fg);
  --folderpane-unread-new-count-background: var(--st-accent);
  --folderpane-unread-new-count-text: var(--st-accent-fg);
}}

/* Tile 5: Thread Pane / Message List (never affects #messagepane email HTML) */
:root[lwtheme] #threadPane,
:root[lwtheme] #threadPane > tree-view,
:root[lwtheme] #threadTree,
:root[lwtheme] #threadTree tbody {{
  background-color: var(--st-thread-bg) !important;
  color: var(--st-thread-fg) !important;
}}

:root[lwtheme] #threadTree [is="thread-row"]:hover,
:root[lwtheme] #threadTree [is="thread-card"]:hover {{
  background-color: var(--st-thread-hover-bg) !important;
}}

:root[lwtheme] #threadTree [is="thread-row"].selected,
:root[lwtheme] #threadTree [is="thread-card"].selected {{
  background-color: var(--st-thread-selected-bg) !important;
  color: var(--st-thread-selected-fg) !important;
  outline: 1px solid var(--st-accent) !important;
}}

:root[lwtheme] #threadTree .thread-card-date,
:root[lwtheme] #threadTree .date-column {{
  color: var(--st-thread-muted-fg);
}}

/* Quick Filter Bar */
:root[lwtheme] #quick-filter-bar {{
  background-color: var(--st-message-header-bg) !important;
  color: var(--st-message-header-fg) !important;
  border-block-end: 1px solid var(--st-border) !important;
  --button-background-color: var(--st-header-surface-2);
  --button-text-color: var(--st-message-header-fg);
  --button-hover-background-color: var(--st-header-surface-3);
  --toolbarbutton-icon-fill: var(--st-message-header-fg);
  --lwt-text-color: var(--st-message-header-fg);
}}

:root[lwtheme] #quick-filter-bar :is(input, search-textbox) {{
  background-color: var(--toolbar-field-background-color) !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}}

/* Tile 6: Message Header Pane */
:root[lwtheme] #messageHeader,
:root[lwtheme] .message-header-container,
:root[lwtheme] #msgHeaderView {{
  background-color: var(--st-message-header-bg) !important;
  background-image: none !important;
  color: var(--st-message-header-fg) !important;
  border-block-end: 1px solid var(--st-border) !important;
  --button-background-color: var(--st-header-surface-2);
  --button-text-color: var(--st-message-header-fg);
  --button-hover-background-color: var(--st-header-surface-3);
  --toolbarbutton-icon-fill: var(--st-message-header-fg);
  --lwt-text-color: var(--st-message-header-fg);
}}

/* Calendar Views */
:root[lwtheme] #view-box,
:root[lwtheme] #calendarViewHeader,
:root[lwtheme] #calSidebar {{
  background-color: var(--sidebar-background-color) !important;
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #calendarViewHeader .view-header,
:root[lwtheme] #intervalDescription,
:root[lwtheme] #calendarWeek {{
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #calendarControls button {{
  background-color: var(--st-folder-surface-2) !important;
  color: var(--st-folder-fg) !important;
  border-color: var(--st-border) !important;
}}

:root[lwtheme] #calendarControls button:hover {{
  background-color: var(--st-folder-surface-3) !important;
}}

:root[lwtheme] .calview-toggle,
:root[lwtheme] button.calview-toggle-item {{
  background-color: var(--st-folder-surface-2) !important;
  color: var(--st-folder-fg) !important;
  border-color: var(--st-border) !important;
}}

:root[lwtheme] button.calview-toggle-item:not([aria-selected="true"]):hover {{
  background-color: var(--st-folder-surface-3) !important;
}}

:root[lwtheme] button.calview-toggle-item[role="tab"][aria-selected="true"] {{
  background-color: var(--st-accent) !important;
  color: var(--st-accent-fg) !important;
}}

:root[lwtheme] calendar-day-label[relation="today"] {{
  color: var(--st-accent-on-thread) !important;
  background-color: var(--viewTodayDayLabelBackground) !important;
}}

:root[lwtheme] .calendar-month-day-box-date-label {{
  color: var(--st-thread-fg) !important;
}}

:root[lwtheme] calendar-month-day-box-other-month {{
  background-color: var(--viewMonthOtherBackground) !important;
  color: var(--st-thread-muted-fg) !important;
}}

:root[lwtheme] calendar-month-day-box-other-month .calendar-month-day-box-date-label {{
  color: var(--st-thread-muted-fg) !important;
}}

/* Mini-Month Widget (strictly isolated to folder_bg / folder_fg polarity) */
:root[lwtheme] calendar-minimonth {{
  --mmMainBackground: var(--st-folder-bg) !important;
  --mmMainBorderColor: var(--st-border) !important;
  --mmBoxBackground: var(--st-folder-surface-2) !important;
  --mmBoxBorderColor: var(--st-border) !important;
  --mmBoxItemColor: color-mix(in srgb, var(--st-folder-fg) 22%, transparent) !important;
  --mmDayColor: var(--st-folder-fg) !important;
  --mmDayOtherColor: var(--st-folder-muted-fg) !important;
  --mmDayWeekColor: var(--st-accent-on-folder) !important;
  --mmDayTodayColor: var(--st-accent-fg) !important;
  --mmDayTodayBackground: var(--st-accent) !important;
  --mmDaySelectedColor: var(--sidebar-highlight-text-color) !important;
  --mmDaySelectedBackground: var(--sidebar-highlight-background-color) !important;
  --mmDaySelectedBorderColor: var(--st-accent) !important;
  --mmHighlightColor: var(--st-accent-fg) !important;
  --mmHighlightBackground: var(--st-accent) !important;
  --mmDayBusyColor: var(--st-accent-on-folder) !important;
  background-color: var(--st-folder-bg) !important;
  color: var(--st-folder-fg) !important;
}}

:root[lwtheme] calendar-minimonth .minimonth-nav-section {{
  background-color: var(--st-folder-surface-2) !important;
  border-color: var(--st-border) !important;
  color: var(--st-folder-fg) !important;
}}

:root[lwtheme] calendar-minimonth :is(
  .minimonth-header button,
  .minimonth-header-btn,
  .minimonth-month-name,
  .minimonth-year-name,
  .minimonth-nav-btn,
  .minimonth-nav-item,
  .minimonth-nav-item input
) {{
  background-color: transparent !important;
  color: var(--st-folder-fg) !important;
  stroke: var(--st-folder-fg) !important;
  fill: var(--st-folder-fg) !important;
}}

:root[lwtheme] calendar-minimonth :is(.minimonth-header button, .minimonth-header-btn, .minimonth-nav-btn):hover {{
  background-color: var(--st-folder-surface-3) !important;
}}

:root[lwtheme] calendar-minimonth :is(.minimonth-header, th) {{
  color: var(--st-folder-fg) !important;
}}

:root[lwtheme] calendar-minidate {{
  background-color: var(--st-folder-surface-2) !important;
  color: var(--st-folder-fg) !important;
}}

/* Today Pane, Tasks, and Unifinder */
:root[lwtheme] #today-pane-panel,
:root[lwtheme] #today-pane-panel > vbox,
:root[lwtheme] #today-pane-panel > .sidebar-header,
:root[lwtheme] #today-minimonth-box,
:root[lwtheme] #agenda-panel > modebox,
:root[lwtheme] #todo-tab-panel {{
  background-color: var(--sidebar-background-color) !important;
  background-image: none !important;
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #unifinder-searchBox,
:root[lwtheme] #task-addition-box,
:root[lwtheme] #calendar-task-details-container {{
  background-color: var(--toolbar-background-color) !important;
  background-image: none !important;
  color: var(--toolbar-text-color) !important;
  border-color: var(--st-border) !important;
  --button-background-color: var(--st-toolbar-surface-2);
  --button-text-color: var(--toolbar-text-color);
  --button-hover-background-color: var(--st-toolbar-surface-3);
  --toolbarbutton-icon-fill: var(--toolbar-text-color);
  --lwt-text-color: var(--toolbar-text-color);
}}

:root[lwtheme] .task-details-name,
:root[lwtheme] .task-details-value,
:root[lwtheme] #calendar-task-details-description {{
  color: var(--toolbar-text-color) !important;
}}

:root[lwtheme] #unifinder-searchBox :is(input, menulist, search-textbox),
:root[lwtheme] #task-addition-box :is(input, menulist),
:root[lwtheme] #today-pane-panel :is(input, search-textbox),
:root[lwtheme] #calendar-task-box :is(input, search-textbox, menulist) {{
  background-color: var(--toolbar-field-background-color) !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}}

/* Address Book */
:root[lwtheme] #booksPane {{
  background-color: var(--sidebar-background-color) !important;
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #cardsPane {{
  background-color: var(--layout-background-1) !important;
  color: var(--layout-color-1) !important;
}}

:root[lwtheme] #detailsPane {{
  background-color: var(--layout-background-0) !important;
  color: var(--layout-color-0) !important;
}}

:root[lwtheme] #searchInput {{
  background-color: var(--toolbar-field-background-color) !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}}

/* Chat */
:root[lwtheme] #chatPanel #listPaneBox,
:root[lwtheme] #chatPanel #contextPane,
:root[lwtheme] #chatPanel #nicklist {{
  background-color: var(--sidebar-background-color) !important;
  color: var(--sidebar-text-color) !important;
}}

:root[lwtheme] #chatPanel :is(input, textarea, search-textbox) {{
  background-color: var(--toolbar-field-background-color) !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}}

/* Compose Window Chrome (never affects #messageEditor body) */
:root[lwtheme] #MsgHeadersToolbar,
:root[lwtheme] #FormatToolbox {{
  background-color: var(--toolbar-background-color) !important;
  background-image: none !important;
  color: var(--toolbar-text-color) !important;
  --button-background-color: var(--st-toolbar-surface-2);
  --button-text-color: var(--toolbar-text-color);
  --button-hover-background-color: var(--st-toolbar-surface-3);
  --toolbarbutton-icon-fill: var(--toolbar-text-color);
  --lwt-text-color: var(--toolbar-text-color) !important;
}}

:root[lwtheme] #MsgHeadersToolbar :is(label, .address-label-container, toolbarbutton) {{
  color: var(--toolbar-text-color) !important;
}}

:root[lwtheme] #MsgHeadersToolbar :is(.address-row, #msgIdentity, #msgSubject, .address-row-input, input) {{
  background-color: var(--toolbar-field-background-color) !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}}

:root[lwtheme] #attachmentArea {{
  background-color: var(--layout-background-2) !important;
  color: var(--layout-color-1) !important;
  border-color: var(--st-border) !important;
}}

/* Tile 7: Status Bar */
:root[lwtheme] #status-bar {{
  background-color: var(--st-statusbar-bg) !important;
  background-image: none !important;
  color: var(--st-statusbar-fg) !important;
  --lwt-text-color: var(--st-statusbar-fg) !important;
  --toolbarbutton-icon-fill: var(--st-statusbar-fg) !important;
  --lwt-tabs-border-color: color-mix(in srgb, var(--st-statusbar-fg) 22%, transparent) !important;
  border-block-start: 1px solid color-mix(in srgb, var(--st-statusbar-fg) 18%, var(--st-statusbar-bg)) !important;
}}

:root[lwtheme] #status-bar :is(
  toolbarbutton,
  button,
  label,
  .statusbarpanel,
  #offline-status,
  #calendar-status-todaypane-button,
  .toolbarbutton-text,
  .toolbarbutton-day-text
) {{
  color: var(--st-statusbar-fg) !important;
}}

:root[lwtheme] #status-bar .statusbarpanel {{
  border-inline-end-color: color-mix(in srgb, var(--st-statusbar-fg) 22%, transparent) !important;
}}

:root[lwtheme] #status-bar :is(#offline-status, #calendar-status-todaypane-button, toolbarbutton):hover {{
  background: color-mix(in srgb, var(--st-statusbar-fg) 14%, transparent) !important;
  border-color: color-mix(in srgb, var(--st-statusbar-fg) 28%, transparent) !important;
}}

:root[lwtheme] #status-bar :is(#offline-status, #calendar-status-todaypane-button, toolbarbutton):is(:hover:active, [checked="true"], [checked]) {{
  background: color-mix(in srgb, var(--st-statusbar-fg) 22%, transparent) !important;
  border-color: color-mix(in srgb, var(--st-statusbar-fg) 38%, transparent) !important;
}}

:root[lwtheme] #status-bar #offline-status,
:root[lwtheme] #status-bar #calendar-status-todaypane-button > stack > .toolbarbutton-icon-begin,
:root[lwtheme] #status-bar #calendar-status-todaypane-button > .toolbarbutton-icon-end {{
  stroke: var(--st-statusbar-fg) !important;
  fill: color-mix(in srgb, var(--st-statusbar-fg) 22%, transparent) !important;
}}

:root[lwtheme] #status-bar #offline-status[offline="true"] {{
  fill: var(--st-statusbar-fg) !important;
}}

:root[lwtheme] #status-bar .progressmeter-statusbar {{
  background-color: color-mix(in srgb, var(--st-statusbar-fg) 20%, transparent) !important;
}}

:root[lwtheme] #status-bar .progressmeter-statusbar::-moz-progress-bar {{
  background-color: var(--st-statusbar-fg) !important;
}}
"""
