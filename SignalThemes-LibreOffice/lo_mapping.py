"""Map Signal-C presets to LibreOffice 26.8 org.openoffice.Office.UI ColorScheme entries."""

from __future__ import annotations

from dataclasses import dataclass

from presets_loader import (
    blend,
    clean_scheme_name,
    contrast_ratio,
    ensure_contrast,
    relative_luminance,
    safe_surface_delta,
    strip_alpha,
)


ALL_COLOR_SCHEME_KEYS: tuple[str, ...] = (
    # Document & General (11)
    "DocColor",
    "DocBoundaries",
    "AppBackground",
    "TableBoundaries",
    "FontColor",
    "Links",
    "LinksVisited",
    "Spell",
    "Grammar",
    "SmartTags",
    "Shadow",
    # Writer (9)
    "WriterTextGrid",
    "WriterBaselineGrid",
    "WriterFieldShadings",
    "WriterIdxShadings",
    "WriterDirectCursor",
    "WriterSectionBoundaries",
    "WriterHeaderFooterMark",
    "WriterPageBreaks",
    "WriterNonPrintChars",
    # HTML (4)
    "HTMLSGML",
    "HTMLComment",
    "HTMLKeyword",
    "HTMLUnknown",
    # Calc (17)
    "CalcGrid",
    "CalcCellFocus",
    "CalcDBFocus",
    "CalcPageBreak",
    "CalcPageBreakManual",
    "CalcPageBreakAutomatic",
    "CalcHiddenColRow",
    "CalcTextOverflow",
    "CalcComments",
    "CalcDetective",
    "CalcDetectiveError",
    "CalcReference",
    "CalcNotesBackground",
    "CalcValue",
    "CalcFormula",
    "CalcText",
    "CalcProtectedBackground",
    # Draw / Impress (1)
    "DrawGrid",
    # Authors 1..9 (9)
    "Author1",
    "Author2",
    "Author3",
    "Author4",
    "Author5",
    "Author6",
    "Author7",
    "Author8",
    "Author9",
    # BASIC IDE (8)
    "BASICEditor",
    "BASICIdentifier",
    "BASICComment",
    "BASICNumber",
    "BASICString",
    "BASICOperator",
    "BASICKeyword",
    "BASICError",
    # SQL Editor (7)
    "SQLIdentifier",
    "SQLNumber",
    "SQLString",
    "SQLOperator",
    "SQLKeyword",
    "SQLParameter",
    "SQLComment",
    # Global Application Chrome UI (27)
    "WindowColor",
    "WindowTextColor",
    "BaseColor",
    "ButtonColor",
    "ButtonTextColor",
    "AccentColor",
    "DisabledColor",
    "DisabledTextColor",
    "ShadowColor",
    "SeparatorColor",
    "FaceColor",
    "ActiveColor",
    "ActiveTextColor",
    "ActiveBorderColor",
    "FieldColor",
    "MenuBarColor",
    "MenuBarTextColor",
    "MenuBarHighlightColor",
    "MenuBarHighlightTextColor",
    "MenuColor",
    "MenuTextColor",
    "MenuHighlightColor",
    "MenuHighlightTextColor",
    "MenuBorderColor",
    "InactiveColor",
    "InactiveTextColor",
    "InactiveBorderColor",
)

VISIBILITY_KEYS: tuple[str, ...] = (
    "Links",
    "LinksVisited",
    "Shadow",
    "WriterFieldShadings",
    "WriterIdxShadings",
    "WriterDirectCursor",
    "CalcHiddenColRow",
    "CalcTextOverflow",
    "DrawGrid",
)


@dataclass(frozen=True)
class LibreOfficeTheme:
    """Complete 93-node LibreOffice ColorScheme definition for one SignalTheme."""

    preset_id: str
    scheme_name: str
    colors: dict[str, str]
    visibility: dict[str, bool]


def _extract_syntax_tokens(preset: dict, fallback_fg: str, accent: str) -> dict[str, str]:
    """Extract normalized syntax colors from Signal-C's 10 tokenColors rules."""
    tokens = {
        "keyword": accent,
        "function": accent,
        "string": accent,
        "property": accent,
        "variable": fallback_fg,
        "type": accent,
        "comment": fallback_fg,
        "number": accent,
        "operator": fallback_fg,
        "tag": accent,
    }
    scope_map = [
        ("keyword.operator", "operator"),
        ("keyword", "keyword"),
        ("entity.name.function", "function"),
        ("string", "string"),
        ("support.type.property-name", "property"),
        ("variable", "variable"),
        ("entity.name.type", "type"),
        ("comment", "comment"),
        ("constant.numeric", "number"),
        ("entity.name.tag", "tag"),
    ]
    for rule in preset.get("tokenColors") or []:
        scopes = rule.get("scope") or []
        if isinstance(scopes, str):
            scopes = [scopes]
        fg = (rule.get("settings") or {}).get("foreground")
        if not fg:
            continue
        hex_fg = strip_alpha(fg)
        scope_joined = " ".join(scopes)
        for prefix, key in scope_map:
            if any(s == prefix or s.startswith(prefix + ".") for s in scopes) or prefix in scope_joined:
                tokens[key] = hex_fg
                break
    return tokens


def build_libreoffice_theme(preset: dict) -> LibreOfficeTheme:
    """Map a Signal-C preset to all 93 LibreOffice ColorScheme entries."""
    c = preset["colors"]
    accent = strip_alpha(preset.get("accentColor") or c["focusBorder"])
    scheme_name = clean_scheme_name(preset["name"])

    # --- Global Application Chrome UI (27 keys) ---
    window_color = strip_alpha(c["sideBar.background"])
    window_text = ensure_contrast(c["sideBar.foreground"], window_color, 4.5)
    base_color = safe_surface_delta(window_color, window_text, 0.04)

    raw_field = strip_alpha(c["input.background"])
    field_color = (
        raw_field
        if contrast_ratio(window_text, raw_field) >= 4.5
        else safe_surface_delta(window_color, window_text, 0.06)
    )

    same_polarity_title = (
        (relative_luminance(c["titleBar.activeBackground"]) > 0.45)
        == (relative_luminance(window_color) > 0.45)
    )
    raw_title = strip_alpha(c["titleBar.activeBackground"])
    face_color = (
        raw_title
        if same_polarity_title and contrast_ratio(window_text, raw_title) >= 4.5
        else safe_surface_delta(window_color, window_text, 0.05)
    )
    button_text = ensure_contrast(window_text, face_color, 4.5)
    button_color = safe_surface_delta(face_color, button_text, 0.09)

    active_color = strip_alpha(c["editorSuggestWidget.selectedBackground"])
    active_text = ensure_contrast(c["editorSuggestWidget.selectedForeground"], active_color, 4.5)
    active_border = strip_alpha(c.get("focusBorder") or accent)

    inactive_color = safe_surface_delta(face_color, button_text, 0.04)
    inactive_text = ensure_contrast(c["descriptionForeground"], inactive_color, 4.5)
    inactive_border = strip_alpha(c["panel.border"])

    disabled_color = safe_surface_delta(window_color, window_text, 0.05)
    disabled_text = strip_alpha(c["disabledForeground"])
    for bg in (window_color, disabled_color, face_color):
        disabled_text = ensure_contrast(disabled_text, bg, 3.0)

    shadow_color = blend(window_color, "#000000", 0.35)
    separator_color = strip_alpha(c["editorSuggestWidget.border"])

    menubar_color = raw_title
    menubar_text = ensure_contrast(c["titleBar.activeForeground"], menubar_color, 4.5)
    menubar_hl = accent
    menubar_hl_text = ensure_contrast(c["badge.foreground"], menubar_hl, 4.5)

    menu_color = strip_alpha(c["editorSuggestWidget.background"])
    menu_text = ensure_contrast(c["editorSuggestWidget.foreground"], menu_color, 4.5)
    menu_hl = active_color
    menu_hl_text = ensure_contrast(c["editorSuggestWidget.selectedForeground"], menu_hl, 4.5)
    menu_border = separator_color

    # --- Document Canvas & App Background ---
    doc_color = strip_alpha(c["editor.background"])
    font_color = ensure_contrast(c["editor.foreground"], doc_color, 4.5)
    raw_tabs_bg = strip_alpha(c["editorGroupHeader.tabsBackground"])
    app_bg = (
        raw_tabs_bg
        if raw_tabs_bg != doc_color
        else safe_surface_delta(doc_color, font_color, 0.06)
    )

    tok = _extract_syntax_tokens(preset, font_color, accent)

    doc_boundaries = blend(doc_color, font_color, 0.28)
    table_boundaries = blend(doc_color, font_color, 0.25)
    shadow = blend(app_bg, "#000000", 0.45)

    links = ensure_contrast(c["textLink.foreground"], doc_color, 4.5)
    links_visited = ensure_contrast(tok["keyword"], doc_color, 4.5)
    spell = ensure_contrast("#e05252", doc_color, 3.0)
    grammar = ensure_contrast("#3b82f6", doc_color, 3.0)
    smart_tags = ensure_contrast("#a855f7", doc_color, 3.0)

    # --- Writer (9 keys) ---
    writer_text_grid = blend(doc_color, font_color, 0.16)
    writer_baseline_grid = blend(doc_color, font_color, 0.12)
    writer_field_shadings = safe_surface_delta(doc_color, font_color, 0.10)
    writer_idx_shadings = safe_surface_delta(doc_color, font_color, 0.10)
    writer_direct_cursor = ensure_contrast(accent, doc_color, 3.0)
    writer_section_bounds = blend(doc_color, font_color, 0.25)
    writer_hf_mark = ensure_contrast(accent, doc_color, 3.0)
    writer_page_breaks = ensure_contrast(accent, doc_color, 3.0)
    writer_non_print = ensure_contrast(c["descriptionForeground"], doc_color, 3.0)

    # --- Calc (17 keys) ---
    calc_grid = blend(doc_color, font_color, 0.16)
    calc_cell_focus = ensure_contrast(accent, doc_color, 3.0)
    calc_db_focus = ensure_contrast(tok["type"], doc_color, 3.0)
    calc_page_break = blend(doc_color, font_color, 0.35)
    calc_page_break_manual = ensure_contrast(tok["keyword"], doc_color, 3.0)
    calc_page_break_auto = blend(doc_color, font_color, 0.28)
    calc_hidden_col_row = ensure_contrast(accent, doc_color, 3.0)
    calc_text_overflow = ensure_contrast("#ef4444", doc_color, 3.0)
    calc_comments = ensure_contrast(tok["number"], doc_color, 3.0)
    calc_detective = ensure_contrast(tok["function"], doc_color, 3.0)
    calc_detective_err = ensure_contrast("#ef4444", doc_color, 3.0)
    calc_reference = ensure_contrast(tok["keyword"], doc_color, 3.0)
    calc_notes_bg = safe_surface_delta(doc_color, font_color, 0.08)
    calc_value = ensure_contrast(tok["number"], doc_color, 4.5)
    calc_formula = ensure_contrast(tok["string"], doc_color, 4.5)
    calc_text = font_color
    calc_protected_bg = safe_surface_delta(doc_color, font_color, 0.08)

    # --- Draw / Impress ---
    draw_grid = blend(doc_color, font_color, 0.22)

    # --- Authors 1..9 ---
    author_palette = [
        accent,
        tok["function"],
        tok["string"],
        tok["keyword"],
        tok["number"],
        tok["type"],
        tok["tag"],
        tok["property"],
        c["textLink.activeForeground"],
    ]
    authors = [ensure_contrast(col, doc_color, 3.5) for col in author_palette]

    # --- Syntax: HTML (4), BASIC IDE (8), SQL (7) ---
    basic_editor = doc_color
    code_kw = ensure_contrast(tok["keyword"], basic_editor, 4.5)
    code_fn = ensure_contrast(tok["function"], basic_editor, 4.5)
    code_str = ensure_contrast(tok["string"], basic_editor, 4.5)
    code_num = ensure_contrast(tok["number"], basic_editor, 4.5)
    code_id = ensure_contrast(tok["variable"], basic_editor, 4.5)
    code_op = ensure_contrast(tok["operator"], basic_editor, 4.5)
    code_tag = ensure_contrast(tok["tag"], basic_editor, 4.5)
    code_prop = ensure_contrast(tok["property"], basic_editor, 4.5)
    code_comment = ensure_contrast(tok["comment"], basic_editor, 3.0)
    code_err = ensure_contrast("#ef4444", basic_editor, 4.5)

    colors = {
        # Document & General
        "DocColor": doc_color,
        "DocBoundaries": doc_boundaries,
        "AppBackground": app_bg,
        "TableBoundaries": table_boundaries,
        "FontColor": font_color,
        "Links": links,
        "LinksVisited": links_visited,
        "Spell": spell,
        "Grammar": grammar,
        "SmartTags": smart_tags,
        "Shadow": shadow,
        # Writer
        "WriterTextGrid": writer_text_grid,
        "WriterBaselineGrid": writer_baseline_grid,
        "WriterFieldShadings": writer_field_shadings,
        "WriterIdxShadings": writer_idx_shadings,
        "WriterDirectCursor": writer_direct_cursor,
        "WriterSectionBoundaries": writer_section_bounds,
        "WriterHeaderFooterMark": writer_hf_mark,
        "WriterPageBreaks": writer_page_breaks,
        "WriterNonPrintChars": writer_non_print,
        # HTML
        "HTMLSGML": code_tag,
        "HTMLComment": code_comment,
        "HTMLKeyword": code_kw,
        "HTMLUnknown": code_err,
        # Calc
        "CalcGrid": calc_grid,
        "CalcCellFocus": calc_cell_focus,
        "CalcDBFocus": calc_db_focus,
        "CalcPageBreak": calc_page_break,
        "CalcPageBreakManual": calc_page_break_manual,
        "CalcPageBreakAutomatic": calc_page_break_auto,
        "CalcHiddenColRow": calc_hidden_col_row,
        "CalcTextOverflow": calc_text_overflow,
        "CalcComments": calc_comments,
        "CalcDetective": calc_detective,
        "CalcDetectiveError": calc_detective_err,
        "CalcReference": calc_reference,
        "CalcNotesBackground": calc_notes_bg,
        "CalcValue": calc_value,
        "CalcFormula": calc_formula,
        "CalcText": calc_text,
        "CalcProtectedBackground": calc_protected_bg,
        # Draw / Impress
        "DrawGrid": draw_grid,
        # Authors 1..9
        "Author1": authors[0],
        "Author2": authors[1],
        "Author3": authors[2],
        "Author4": authors[3],
        "Author5": authors[4],
        "Author6": authors[5],
        "Author7": authors[6],
        "Author8": authors[7],
        "Author9": authors[8],
        # BASIC IDE
        "BASICEditor": basic_editor,
        "BASICIdentifier": code_id,
        "BASICComment": code_comment,
        "BASICNumber": code_num,
        "BASICString": code_str,
        "BASICOperator": code_op,
        "BASICKeyword": code_kw,
        "BASICError": code_err,
        # SQL Editor
        "SQLIdentifier": code_id,
        "SQLNumber": code_num,
        "SQLString": code_str,
        "SQLOperator": code_op,
        "SQLKeyword": code_kw,
        "SQLParameter": code_prop,
        "SQLComment": code_comment,
        # Global Application Chrome UI
        "WindowColor": window_color,
        "WindowTextColor": window_text,
        "BaseColor": base_color,
        "ButtonColor": button_color,
        "ButtonTextColor": button_text,
        "AccentColor": accent,
        "DisabledColor": disabled_color,
        "DisabledTextColor": disabled_text,
        "ShadowColor": shadow_color,
        "SeparatorColor": separator_color,
        "FaceColor": face_color,
        "ActiveColor": active_color,
        "ActiveTextColor": active_text,
        "ActiveBorderColor": active_border,
        "FieldColor": field_color,
        "MenuBarColor": menubar_color,
        "MenuBarTextColor": menubar_text,
        "MenuBarHighlightColor": menubar_hl,
        "MenuBarHighlightTextColor": menubar_hl_text,
        "MenuColor": menu_color,
        "MenuTextColor": menu_text,
        "MenuHighlightColor": menu_hl,
        "MenuHighlightTextColor": menu_hl_text,
        "MenuBorderColor": menu_border,
        "InactiveColor": inactive_color,
        "InactiveTextColor": inactive_text,
        "InactiveBorderColor": inactive_border,
    }

    if set(colors.keys()) != set(ALL_COLOR_SCHEME_KEYS):
        missing = set(ALL_COLOR_SCHEME_KEYS) - set(colors.keys())
        extra = set(colors.keys()) - set(ALL_COLOR_SCHEME_KEYS)
        raise RuntimeError(f"Key mismatch for {preset['id']}: missing={missing}, extra={extra}")

    visibility = {
        "Links": True,
        "LinksVisited": True,
        "Shadow": True,
        "WriterFieldShadings": True,
        "WriterIdxShadings": True,
        "WriterDirectCursor": False,
        "CalcHiddenColRow": False,
        "CalcTextOverflow": True,
        "DrawGrid": False,
    }

    return LibreOfficeTheme(
        preset_id=preset["id"],
        scheme_name=scheme_name,
        colors=colors,
        visibility=visibility,
    )


def validate_theme_contrast(theme: LibreOfficeTheme) -> list[str]:
    """Validate WCAG contrast across UI chrome, Document, Calc, and IDE surfaces."""
    c = theme.colors
    pairs = [
        ("WindowTextColor/WindowColor", c["WindowTextColor"], c["WindowColor"], 4.5),
        ("WindowTextColor/BaseColor", c["WindowTextColor"], c["BaseColor"], 4.5),
        ("WindowTextColor/FieldColor", c["WindowTextColor"], c["FieldColor"], 4.5),
        ("WindowTextColor/FaceColor", c["WindowTextColor"], c["FaceColor"], 4.5),
        ("ButtonTextColor/ButtonColor", c["ButtonTextColor"], c["ButtonColor"], 4.5),
        ("ButtonTextColor/FaceColor", c["ButtonTextColor"], c["FaceColor"], 4.5),
        ("ActiveTextColor/ActiveColor", c["ActiveTextColor"], c["ActiveColor"], 4.5),
        ("InactiveTextColor/InactiveColor", c["InactiveTextColor"], c["InactiveColor"], 4.5),
        ("DisabledTextColor/WindowColor", c["DisabledTextColor"], c["WindowColor"], 3.0),
        ("DisabledTextColor/DisabledColor", c["DisabledTextColor"], c["DisabledColor"], 3.0),
        ("DisabledTextColor/FaceColor", c["DisabledTextColor"], c["FaceColor"], 3.0),
        ("MenuBarTextColor/MenuBarColor", c["MenuBarTextColor"], c["MenuBarColor"], 4.5),
        (
            "MenuBarHighlightTextColor/MenuBarHighlightColor",
            c["MenuBarHighlightTextColor"],
            c["MenuBarHighlightColor"],
            4.5,
        ),
        ("MenuTextColor/MenuColor", c["MenuTextColor"], c["MenuColor"], 4.5),
        ("MenuHighlightTextColor/MenuHighlightColor", c["MenuHighlightTextColor"], c["MenuHighlightColor"], 4.5),
        ("FontColor/DocColor", c["FontColor"], c["DocColor"], 4.5),
        ("Links/DocColor", c["Links"], c["DocColor"], 4.5),
        ("LinksVisited/DocColor", c["LinksVisited"], c["DocColor"], 4.5),
        ("CalcValue/DocColor", c["CalcValue"], c["DocColor"], 4.5),
        ("CalcFormula/DocColor", c["CalcFormula"], c["DocColor"], 4.5),
        ("CalcText/DocColor", c["CalcText"], c["DocColor"], 4.5),
        ("BASICKeyword/BASICEditor", c["BASICKeyword"], c["BASICEditor"], 4.5),
        ("BASICString/BASICEditor", c["BASICString"], c["BASICEditor"], 4.5),
        ("BASICIdentifier/BASICEditor", c["BASICIdentifier"], c["BASICEditor"], 4.5),
        ("BASICNumber/BASICEditor", c["BASICNumber"], c["BASICEditor"], 4.5),
        ("BASICError/BASICEditor", c["BASICError"], c["BASICEditor"], 4.5),
        ("BASICComment/BASICEditor", c["BASICComment"], c["BASICEditor"], 3.0),
        ("SQLKeyword/DocColor", c["SQLKeyword"], c["DocColor"], 4.5),
        ("SQLString/DocColor", c["SQLString"], c["DocColor"], 4.5),
        ("SQLComment/DocColor", c["SQLComment"], c["DocColor"], 3.0),
    ]
    failures: list[str] = []
    for label, fg, bg, min_ratio in pairs:
        ratio = contrast_ratio(fg, bg)
        if ratio < min_ratio:
            failures.append(f"{theme.preset_id}: {label} ratio={ratio:.2f} < {min_ratio}")
    return failures
