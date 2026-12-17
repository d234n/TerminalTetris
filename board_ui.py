import curses

from config import block_symbols, height, width

# Posisi dan ukuran panel di layar terminal.
RIGHT_PANEL_X = 29
RIGHT_PANEL_WIDTH = 78
RIGHT_PANEL_INNER_WIDTH = RIGHT_PANEL_WIDTH - 6
NEXT_PANEL_X = 29
NEXT_PANEL_WIDTH = 18
STATUS_PANEL_X = 48
STATUS_PANEL_WIDTH = 59
BORDER_COLOR_PAIR = "__border__"

#-----------------------------------------------------------------------------

def text_box(text, box_width):
    """Kembalikan tiga baris kotak untuk satu teks."""
    inner_width = box_width - 2
    return (
        "+" + "-" * inner_width + "+",
        "|" + str(text).center(inner_width) + "|",
        "+" + "-" * inner_width + "+",
    )

#-----------------------------------------------------------------------------

def setup_colors():
    """Siapkan warna terminal dan kembalikan nomor warna tiap simbol."""
    if not curses.has_colors():
        return {}

    try:
        curses.start_color()
        purple = 129 if curses.COLORS >= 256 else curses.COLOR_MAGENTA
        orange = 208 if curses.COLORS >= 256 else curses.COLOR_YELLOW
    except curses.error:
        return {}

    try:
        curses.use_default_colors()
        background = -1
    except curses.error:
        background = curses.COLOR_BLACK

    palette = [
        curses.COLOR_CYAN,
        curses.COLOR_YELLOW,
        curses.COLOR_GREEN,
        curses.COLOR_RED,
        curses.COLOR_BLUE,
        purple,
        orange,
    ]

    color_pairs = {}
    try:
        for pair_id, symbol in enumerate(block_symbols, start=1):
            color = palette[(pair_id - 1) % len(palette)]
            curses.init_pair(pair_id, color, background)
            color_pairs[symbol] = pair_id
        border_pair_id = len(block_symbols) + 1
        curses.init_pair(border_pair_id, curses.COLOR_CYAN, background)
        color_pairs[BORDER_COLOR_PAIR] = border_pair_id
    except curses.error:
        return {}

    return color_pairs

#-----------------------------------------------------------------------------

def border_attribute(colored_mode, color_pairs):
    """Pilih tampilan garis tepi sesuai mode warna."""
    if colored_mode and BORDER_COLOR_PAIR in color_pairs:
        return curses.color_pair(color_pairs[BORDER_COLOR_PAIR])
    return curses.A_NORMAL

#-----------------------------------------------------------------------------

def draw_board(
    stdscr,
    board,
    shape,
    x,
    y,
    block_symbol,
    colored_mode,
    color_pairs,
    motion_blur_rows=(),
    pause_blink=False,
    game_over_blink=False,
    blink_visible=True,
    line_clear_rows=(),
    line_clear_progress=None,
    dotted_mode=False,
):
    
    """Gambar papan, balok aktif, dan efek visualnya."""

    border_attr = border_attribute(colored_mode, color_pairs)
    line_clear_rows = set(line_clear_rows)
    active_cells = {(x + dx, y + dy) for dx, dy in shape}
    motion_blur_cells = {
        (x + dx, blur_y + dy)
        for blur_y in motion_blur_rows
        for dx, dy in shape
    }
    stdscr.addstr(1, 2, " " + "__" * (width + 2), border_attr)
    stdscr.addstr(2, 2, "|" + "#%" * (width + 2) + "|", border_attr)

    for row in range(height):
        left_symbol = "%" if row % 2 == 0 else "#"
        right_symbol = "#" if row % 2 == 0 else "%"
        stdscr.addstr(3 + row, 2, f"|{left_symbol}|", border_attr)

        for col in range(width):
            cell = board[row][col]
            is_active_piece = (col, row) in active_cells
            is_motion_blur = (col, row) in motion_blur_cells

            attribute = curses.A_NORMAL
            if line_clear_progress is not None:
                if row in line_clear_rows:
                    center = (width - 1) / 2
                    radius = max(0.0, min(1.0, line_clear_progress)) * (width / 2 + 1)
                    if abs(col - center) <= radius:
                        cell = ""
                if not cell:
                    cell = "# "
                    if row in line_clear_rows:
                        center = (width - 1) / 2
                        radius = max(0.0, min(1.0, line_clear_progress)) * (width / 2 + 1)
                        if abs(col - center) <= radius:
                            cell = ""
                if colored_mode and cell in color_pairs:
                    attribute = curses.color_pair(color_pairs[cell])
            elif is_active_piece:
                cell = "::" if pause_blink else block_symbol
                if colored_mode:
                    attribute = curses.color_pair(color_pairs[block_symbol])
            elif is_motion_blur and not cell:
                cell = block_symbol
                attribute = curses.A_DIM
                if colored_mode and block_symbol in color_pairs:
                    attribute |= curses.color_pair(color_pairs[block_symbol])
            elif game_over_blink and cell:
                landed_symbol = cell
                cell = "!!" if blink_visible else landed_symbol
                if colored_mode:
                    attribute = curses.color_pair(color_pairs[landed_symbol])
            elif game_over_blink:
                at_cell = (row + col) % 2 == (0 if blink_visible else 1)
                cell = "@ " if at_cell else "# "
            elif pause_blink and cell:
                landed_symbol = cell
                cell = "::"
                if colored_mode:
                    attribute = curses.color_pair(color_pairs[landed_symbol])
            elif pause_blink:
                cell = ".."
                attribute = curses.A_DIM
            elif dotted_mode and not cell:
                cell = ". "
            elif colored_mode and cell:
                attribute = curses.color_pair(color_pairs[cell])

            stdscr.addstr(3 + row, 5 + col * 2, cell if cell else "  ", attribute)

        stdscr.addstr(3 + row, 5 + width * 2, f"|{right_symbol}|", border_attr)

    stdscr.addstr(3 + height, 2, "|" + "%#" * (width + 2) + "|", border_attr)
    stdscr.addstr(4 + height, 2, " " + "¯¯" * (width + 2), border_attr)

#-----------------------------------------------------------------------------

def draw_right_panel(
    stdscr,
    content,
    colored_mode=False,
    color_pairs=None,
    colorful_rows=None,
    panel_x=None,
    panel_width=None,
):
    
    """Gambar kotak panel di sebelah kanan papan."""

    color_pairs = color_pairs or {}
    panel_x = RIGHT_PANEL_X if panel_x is None else panel_x
    panel_width = RIGHT_PANEL_WIDTH if panel_width is None else panel_width
    inner_width = panel_width - 6
    border_attr = border_attribute(colored_mode, color_pairs)
    border_symbols = "#%" * ((panel_width - 2) // 2)
    if (panel_width - 2) % 2:
        border_symbols += "#"

    stdscr.addstr(
        1,
        panel_x + 1,
        "_" * (panel_width - 2),
        border_attr,
    )
    stdscr.addstr(2, panel_x, "|" + border_symbols + "|", border_attr)

    for row in range(height):
        screen_row = 3 + row
        left_symbol = "%" if row % 2 == 0 else "#"
        right_symbol = "#" if row % 2 == 0 else "%"
        content_item = content.get(screen_row, "")

        if isinstance(content_item, tuple):
            text, content_x = content_item
            text = str(text)[:inner_width]
        else:
            text = str(content_item)[:inner_width]
            content_x = None

        stdscr.addstr(screen_row, panel_x, f"|{left_symbol}|", border_attr)

        if colored_mode and colorful_rows and screen_row in colorful_rows:

            palette = [color_pairs[symbol] for symbol in block_symbols if symbol in color_pairs]
            title_width = colorful_rows[screen_row][0]
            box_width = colorful_rows[screen_row][2] if len(colorful_rows[screen_row]) > 2 else None

            if box_width:
                box_x = panel_x + 3 + (inner_width - box_width) // 2
                # Kotak judul harus tetap putih walaupun border panel berwarna.
                stdscr.addstr(screen_row, box_x, "|", curses.A_NORMAL)
                cursor = box_x + 1
            else:
                cursor = panel_x + 3 + (inner_width - title_width) // 2

            for segment, letter_index in colorful_rows[screen_row][1]:
                attribute = curses.A_NORMAL

                if letter_index is not None and palette:
                    attribute = curses.color_pair(palette[letter_index % len(palette)])

                stdscr.addstr(screen_row, cursor, segment, attribute)
                cursor += len(segment)

            if box_width:
                stdscr.addstr(screen_row, cursor, "|", curses.A_NORMAL)
        else:

            if content_x is None:
                content_x = (inner_width - len(text)) // 2
            else:
                content_x = max(0, min(content_x, inner_width - len(text)))

            stdscr.addstr(screen_row, panel_x + 3 + content_x, text)

        stdscr.addstr(screen_row, panel_x + panel_width - 3, f"|{right_symbol}|", border_attr)

    bottom_symbols = "%#" * ((panel_width - 2) // 2)
    if (panel_width - 2) % 2:
        bottom_symbols += "%"
    stdscr.addstr(3 + height, panel_x, "|" + bottom_symbols + "|", border_attr)
    stdscr.addstr(4 + height, panel_x + 1, "\u00af" * (panel_width - 2), border_attr)

#-----------------------------------------------------------------------------