import time

from config import height
from board_ui import draw_board, draw_right_panel, text_box
from sound import play_sound

PAUSE_BLINK_INTERVAL = 0.8

#-----------------------------------------------------------------------------

def draw_pause(stdscr, board, shape, x, y, score, best_score, block_symbol, colored_mode, color_pairs, dotted_mode=False, blink_visible=True):
    """Gambar papan dan pilihan menu saat permainan dijeda."""
    stdscr.erase()
    draw_board(stdscr, board, shape, x, y, block_symbol, colored_mode, color_pairs, pause_blink=blink_visible, dotted_mode=dotted_mode)
    content = {}
    for start_row, text in (
        (3, "PAUSED"),
        (6, "[ESC] Resume"),
        (9, "[C] Change color"),
        (12, "[T] Title screen"),
        (15, "[X] Toggle dots"),
        (18, "[Q] Quit"),
    ):
        top, middle, bottom = text_box(text, 24)
        content.update({start_row: top, start_row + 1: middle, start_row + 2: bottom})
    draw_right_panel(
        stdscr,
        content,
        colored_mode,
        color_pairs,
    )
    stdscr.refresh()

#-----------------------------------------------------------------------------

def pause_game(stdscr, board, shape, x, y, score, best_score, block_symbol, colored_mode, color_pairs, dotted_mode=False):
    """Tunggu pilihan pemain; kembalikan (aksi, mode_warna)."""
    blink_visible = True
    last_blink = time.monotonic()

    #---------------------------------------------

    def redraw_pause():
        draw_pause(stdscr, board, shape, x, y, score, best_score, block_symbol, colored_mode, color_pairs, dotted_mode, blink_visible)

        #---------------------------------------------

    redraw_pause()
    stdscr.nodelay(True)

    while True:
        key = stdscr.getch()
        if key == -1:
            now = time.monotonic()
            if now - last_blink >= PAUSE_BLINK_INTERVAL:
                blink_visible = not blink_visible
                last_blink = now
                redraw_pause()
            time.sleep(0.02)
            continue

        if key == 27:
            play_sound("resume")
            return "resume", colored_mode, dotted_mode
        if key in (ord("q"), ord("Q")):
            return "game_over", colored_mode, dotted_mode
        if key in (ord("t"), ord("T")):
            play_sound("title")
            return "title", colored_mode, dotted_mode
        if key in (ord("c"), ord("C")) and color_pairs:
            play_sound("toggle_color")
            colored_mode = not colored_mode
            redraw_pause()
        if key in (ord("x"), ord("X")):
            play_sound("toggle_dots")
            dotted_mode = not dotted_mode
            redraw_pause()

#-----------------------------------------------------------------------------