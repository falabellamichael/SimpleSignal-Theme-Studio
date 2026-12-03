"""Render 680x92 Thunderbird-layout preview banners and 64x64 theme icons."""

from __future__ import annotations

import io

from PIL import Image, ImageDraw

from presets_loader import blend, hex_to_rgb
from tb_mapping import ThunderbirdPalette


def render_preview_png(palette: ThunderbirdPalette) -> bytes:
    """Render a 680x92 RGB miniature Thunderbird 7-tile preview banner."""
    w, h = 680, 92
    img = Image.new("RGB", (w, h), hex_to_rgb(palette.frame))
    draw = ImageDraw.Draw(img)

    border_rgb = hex_to_rgb(palette.border)

    # Tile 3: Far-left vertical Spaces Toolbar (x=0..25, y=0..81)
    draw.rectangle([0, 0, 25, 81], fill=hex_to_rgb(palette.spaces_bg))
    draw.line([(25, 0), (25, 81)], fill=border_rgb)
    draw.rounded_rectangle(
        [5, 8, 20, 23], radius=4, fill=hex_to_rgb(palette.spaces_active_bg)
    )
    draw.ellipse([9, 12, 16, 19], fill=hex_to_rgb(palette.spaces_active_fg))
    for cy in (33, 49, 65):
        draw.ellipse([9, cy - 3, 16, cy + 4], fill=hex_to_rgb(palette.spaces_fg))

    # Tile 1: Top Unified Toolbar (x=26..679, y=0..21)
    draw.rectangle([26, 0, w - 1, 21], fill=hex_to_rgb(palette.frame))
    frame_fg = hex_to_rgb(palette.frame_text)
    for cx in (40, 56, 72):
        draw.ellipse([cx - 4, 7, cx + 4, 15], fill=frame_fg)
    # Unified search bar pill
    draw.rounded_rectangle(
        [94, 4, 340, 18],
        radius=4,
        fill=hex_to_rgb(palette.field_bg),
        outline=hex_to_rgb(palette.field_focus_border),
        width=1,
    )
    draw.rounded_rectangle(
        [104, 9, 204, 13], radius=2, fill=hex_to_rgb(palette.field_text)
    )
    # Right window dots
    for cx in (636, 652, 668):
        draw.ellipse([cx - 3, 8, cx + 3, 14], fill=frame_fg)

    # Tile 2: Tab Bar row (x=26..679, y=22..39)
    draw.rectangle([26, 22, w - 1, 39], fill=hex_to_rgb(palette.tabs_bar_bg))
    draw.line([(26, 22), (w - 1, 22)], fill=border_rgb)
    draw.line([(26, 39), (w - 1, 39)], fill=border_rgb)

    # Active tab (x=34..166, y=24..39)
    draw.rounded_rectangle(
        [34, 24, 166, 40], radius=3, fill=hex_to_rgb(palette.tab_selected_bg)
    )
    draw.rectangle([34, 24, 166, 26], fill=hex_to_rgb(palette.tab_line))
    draw.rounded_rectangle(
        [46, 30, 136, 34], radius=2, fill=hex_to_rgb(palette.tab_selected_text)
    )
    # Inactive tabs
    draw.rounded_rectangle(
        [172, 26, 286, 39], radius=3, fill=hex_to_rgb(palette.tab_inactive_bg)
    )
    draw.rounded_rectangle(
        [184, 31, 260, 35], radius=2, fill=hex_to_rgb(palette.tab_inactive_text)
    )
    draw.rounded_rectangle(
        [292, 26, 400, 39], radius=3, fill=hex_to_rgb(palette.tab_inactive_bg)
    )
    draw.rounded_rectangle(
        [304, 31, 376, 35], radius=2, fill=hex_to_rgb(palette.tab_inactive_text)
    )

    # Tile 4: Folder Pane (x=26..167, y=40..81)
    draw.rectangle([26, 40, 167, 81], fill=hex_to_rgb(palette.folder_bg))
    draw.line([(167, 40), (167, 81)], fill=hex_to_rgb(palette.folder_border))
    draw.rounded_rectangle(
        [34, 44, 158, 56],
        radius=3,
        fill=hex_to_rgb(palette.folder_highlight_bg),
        outline=hex_to_rgb(palette.folder_highlight_border),
        width=1,
    )
    draw.rounded_rectangle(
        [42, 48, 126, 52], radius=2, fill=hex_to_rgb(palette.folder_highlight_fg)
    )
    draw.rounded_rectangle(
        [42, 62, 118, 66], radius=2, fill=hex_to_rgb(palette.folder_fg)
    )
    draw.rounded_rectangle(
        [42, 72, 102, 76], radius=2, fill=hex_to_rgb(palette.folder_fg)
    )

    # Tile 5: Thread Pane / Message List (x=168..429, y=40..81)
    draw.rectangle([168, 40, 429, 81], fill=hex_to_rgb(palette.thread_bg))
    draw.line([(429, 40), (429, 81)], fill=border_rgb)
    # Unselected row 1
    draw.rounded_rectangle(
        [178, 45, 340, 49], radius=2, fill=hex_to_rgb(palette.thread_fg)
    )
    # Selected row 2
    draw.rounded_rectangle(
        [174, 54, 423, 68],
        radius=3,
        fill=hex_to_rgb(palette.thread_selected_bg),
    )
    draw.rectangle([174, 54, 177, 68], fill=hex_to_rgb(palette.accent))
    draw.rounded_rectangle(
        [184, 59, 360, 63], radius=2, fill=hex_to_rgb(palette.thread_selected_fg)
    )
    # Unselected row 3
    draw.rounded_rectangle(
        [178, 73, 312, 77], radius=2, fill=hex_to_rgb(palette.thread_muted_fg)
    )

    # Tile 6: Message Header + Preview & Palette Swatches (x=430..679, y=40..81)
    draw.rectangle([430, 40, w - 1, 56], fill=hex_to_rgb(palette.message_header_bg))
    draw.line([(430, 56), (w - 1, 56)], fill=border_rgb)
    draw.rounded_rectangle(
        [440, 46, 560, 50], radius=2, fill=hex_to_rgb(palette.message_header_fg)
    )
    draw.rectangle([430, 57, w - 1, 81], fill=hex_to_rgb(palette.thread_bg))
    draw.rounded_rectangle(
        [440, 64, 512, 68], radius=2, fill=hex_to_rgb(palette.thread_fg)
    )
    draw.rounded_rectangle(
        [440, 72, 494, 76], radius=2, fill=hex_to_rgb(palette.accent)
    )

    # 5 crisp Thunderbird tile swatches (Frame, Spaces, Folder, Thread, Statusbar)
    swatches = [
        palette.frame,
        palette.spaces_bg,
        palette.folder_bg,
        palette.thread_bg,
        palette.statusbar_bg,
    ]
    ring = hex_to_rgb(blend(palette.thread_bg, palette.thread_fg, 0.35))
    for i, sw in enumerate(swatches):
        cx = 550 + i * 26
        cy = 69
        draw.ellipse(
            [cx - 8, cy - 8, cx + 8, cy + 8],
            fill=hex_to_rgb(sw),
            outline=ring,
            width=1,
        )

    # Tile 7: Bottom Status Bar (x=0..679, y=82..91)
    draw.rectangle([0, 82, w - 1, h - 1], fill=hex_to_rgb(palette.statusbar_bg))
    draw.line([(0, 82), (w - 1, 82)], fill=border_rgb)
    sb_fg = hex_to_rgb(palette.statusbar_fg)
    draw.rounded_rectangle([12, 85, 118, 89], radius=2, fill=sb_fg)
    draw.rounded_rectangle([612, 85, 668, 89], radius=2, fill=sb_fg)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_icon_png(palette: ThunderbirdPalette) -> bytes:
    """Render a 64x64 RGBA rounded-square mini Thunderbird grid icon."""
    size = 64
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tile)

    # Top frame strip
    tdraw.rectangle([4, 4, 59, 17], fill=hex_to_rgb(palette.frame) + (255,))
    # Left rail: Spaces + Folder
    tdraw.rectangle([4, 18, 15, 51], fill=hex_to_rgb(palette.spaces_bg) + (255,))
    tdraw.rectangle([16, 18, 30, 51], fill=hex_to_rgb(palette.folder_bg) + (255,))
    # Right main: Thread pane
    tdraw.rectangle([31, 18, 59, 51], fill=hex_to_rgb(palette.thread_bg) + (255,))
    # Bottom status bar strip
    tdraw.rectangle([4, 52, 59, 59], fill=hex_to_rgb(palette.statusbar_bg) + (255,))

    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([4, 4, 59, 59], radius=12, fill=255)

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(tile, (0, 0), mask)

    odraw = ImageDraw.Draw(out)
    border_rgb = hex_to_rgb(blend(palette.thread_bg, palette.thread_fg, 0.35))
    odraw.rounded_rectangle(
        [4, 4, 59, 59], radius=12, outline=border_rgb + (220,), width=2
    )

    accent_rgb = hex_to_rgb(palette.accent)
    ring_rgb = hex_to_rgb(palette.frame)
    odraw.ellipse(
        [33, 24, 53, 44], fill=accent_rgb + (255,), outline=ring_rgb + (255,), width=2
    )

    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
