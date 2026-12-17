import curses

from config import height
from board_ui import (
    NEXT_PANEL_WIDTH,
    NEXT_PANEL_X,
    STATUS_PANEL_WIDTH,
    STATUS_PANEL_X,
    draw_board,
    draw_right_panel,
    text_box,
)

#-----------------------------------------------------------------------------

def draw_info_panel(stdscr, score, best_score, colored_mode, color_pairs, next_shape, next_block_symbol, dotted_mode=False):
    """Gambar skor, status warna, dan pratinjau balok berikutnya."""
    status_inner_width = STATUS_PANEL_WIDTH - 6
    card_width = status_inner_width - 2
    content = {}
    for start_row, text in (
        (3, f"Score: {score}"),
        (7, f"Best: {best_score}"),
        (11, f"Color: {'ON' if colored_mode else 'OFF'}"),
    ):
        top, middle, bottom = text_box(text, card_width)
        content.update({start_row: top, start_row + 1: middle, start_row + 2: bottom})

    top, middle, bottom = text_box("[C] Toggle color", card_width)
    content.update({15: top, 16: middle, 17: bottom})
    top, middle, bottom = text_box(f"[X] Dots: {'ON' if dotted_mode else 'OFF'}", card_width)
    content.update({19: top, 20: middle, 21: bottom})
    draw_right_panel(
        stdscr,
        content,
        colored_mode,
        color_pairs,
        panel_x=STATUS_PANEL_X,
        panel_width=STATUS_PANEL_WIDTH,
    )
    draw_next_panel(stdscr, next_shape, next_block_symbol, colored_mode, color_pairs)

#-----------------------------------------------------------------------------

def draw_next_panel(stdscr, shape, block_symbol, colored_mode, color_pairs):
    """Gambar pratinjau balok berikutnya di tengah panel kecil."""
    inner_width = NEXT_PANEL_WIDTH - 6
    top, middle, bottom = text_box("Next:", inner_width)
    content = {3: top, 4: middle, 5: bottom}
    draw_right_panel(
        stdscr,
        content,
        colored_mode,
        color_pairs,
        panel_x=NEXT_PANEL_X,
        panel_width=NEXT_PANEL_WIDTH,
    )

    if not shape or not block_symbol:
        return

    min_x = min(cell_x for cell_x, _ in shape)
    max_x = max(cell_x for cell_x, _ in shape)
    min_y = min(cell_y for _, cell_y in shape)
    max_y = max(cell_y for _, cell_y in shape)
    piece_width = (max_x - min_x + 1) * 2
    start_x = NEXT_PANEL_X + 3 + (inner_width - piece_width) // 2
    start_y = 3 + (height - (max_y - min_y + 1)) // 2
    attribute = 0
    if colored_mode and block_symbol in color_pairs:
        attribute = curses.color_pair(color_pairs[block_symbol])

    for cell_x, cell_y in shape:
        stdscr.addstr(
            start_y + cell_y - min_y,
            start_x + (cell_x - min_x) * 2,
            block_symbol,
            attribute,
        )

#-----------------------------------------------------------------------------

def draw(
    stdscr,
    board,
    shape,
    x,
    y,
    score,
    best_score,
    block_symbol,
    colored_mode,
    color_pairs,
    motion_blur_rows=(),
    line_clear_rows=(),
    line_clear_progress=None,
    next_shape=(),
    next_block_symbol="",
    dotted_mode=False,
):
    
    """Gambar satu frame permainan beserta panel informasi."""

    stdscr.erase()
    draw_board(
        stdscr,
        board,
        shape,
        x,
        y,
        block_symbol,
        colored_mode,
        color_pairs,
        motion_blur_rows,
        line_clear_rows=line_clear_rows,
        line_clear_progress=line_clear_progress,
        dotted_mode=dotted_mode,
    )
    draw_info_panel(stdscr, score, best_score, colored_mode, color_pairs, next_shape, next_block_symbol, dotted_mode)
    stdscr.addstr(6 + height, 2, "Left/Right: move | Up: rotate")
    stdscr.addstr(7 + height, 2, "Down/PgDn: faster | Space: drop | ESC: pause | X: dots")
    stdscr.refresh()

#-----------------------------------------------------------------------------