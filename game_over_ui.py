import time

from config import height
from board_ui import draw_board, draw_right_panel, text_box
from pause_screen_ui import PAUSE_BLINK_INTERVAL
from sound import play_sound

#-----------------------------------------------------------------------------

def draw_game_over(stdscr, board, score, best_score, colored_mode, color_pairs, dotted_mode=False):
    """Tampilkan papan akhir dan skor sampai pemain menekan tombol."""
    blink_visible = True
    last_blink = time.monotonic()
    stdscr.nodelay(True)
    play_sound("game_over")
    needs_redraw = True

    while True:
        if needs_redraw:
            stdscr.erase()
            draw_board(stdscr, board, (), 0, 0, "", colored_mode, color_pairs, game_over_blink=True, blink_visible=blink_visible, dotted_mode=dotted_mode)
            content = {}

            for start_row, text in (
                (3, "GAME OVER!"),
                (6, f"Final score: {score}"),
                (9, f"Best score: {best_score}"),
                (12, "[Space] Try again"),
                (15, "[T] Title screen"),
                (18, "Press Q to quit"),
            ):
                top, middle, bottom = text_box(text, 32)
                content.update({start_row: top, start_row + 1: middle, start_row + 2: bottom})
            draw_right_panel(stdscr, content, colored_mode, color_pairs)
            stdscr.refresh()
            needs_redraw = False

        key = stdscr.getch()
        if key == ord("t") or key == ord("T"):
            play_sound("title")
            stdscr.nodelay(False)
            return "title", colored_mode
        if key == ord(" "):
            play_sound("title")
            stdscr.nodelay(True)
            return "retry", colored_mode
        if key == ord("c") or key == ord("C"):
            play_sound("toggle_color")
            colored_mode = not colored_mode
            needs_redraw = True
            continue
        if key == ord("q") or key == ord("Q"):
            play_sound("quit")
            break
        now = time.monotonic()
        if now - last_blink >= PAUSE_BLINK_INTERVAL:
            blink_visible = not blink_visible
            last_blink = now
            needs_redraw = True
        time.sleep(0.02)

    stdscr.nodelay(False)
    return "quit", colored_mode

#-----------------------------------------------------------------------------