import curses

from config import height
from board_ui import draw_board, draw_right_panel, text_box
from board_ui import BORDER_COLOR_PAIR

#-----------------------------------------------------------------------------

# Pola tiga baris untuk setiap huruf pada logo layar judul.
_TITLE_FONT = {
    "A": ("####", "#__#", "#  #"),
    "E": ("####", "#---", "####"),
    "I": ("###", " # ", "###"),
    "L": ("#   ", "#   ", "### "),
    "M": ("#   #", "## ##", "# # #"),
    "N": ("##  #", "# # #", "#  ##"),
    "R": ("####", "### ", "#  #"),
    "S": ("### ", "#__ ", "___#"),
    "T": ("###", " # ", " # "),
}

#-----------------------------------------------------------------------------

def build_title_segments(row):
    """Susun potongan teks untuk satu baris logo dan warna hurufnya."""
    segments = []
    letter_index = 0
    for word_index, word in enumerate(("TERMINAL", "TETRIS")):
        if word_index:
            segments.append(("   ", None))
        for character_index, letter in enumerate(word):
            if character_index:
                segments.append((" ", None))
            segments.append((_TITLE_FONT[letter][row], letter_index))
            letter_index += 1
    return tuple(segments)


_TITLE_SEGMENTS = tuple(build_title_segments(row) for row in range(3))
_TITLE_ART = tuple("".join(text for text, _ in segments) for segments in _TITLE_SEGMENTS)

#-----------------------------------------------------------------------------

def draw_title_screen(
    stdscr,
    board,
    shape=(),
    x=0,
    y=0,
    block_symbol="",
    colored_mode=False,
    color_pairs=None,
    motion_blur_rows=(),
    blink_visible=True,
    dotted_mode=False,
):
    
    """Gambar papan demo, logo, dan petunjuk untuk memulai game."""

    color_pairs = color_pairs or {}
    stdscr.erase()
    draw_board(stdscr, board, shape, x, y, block_symbol, colored_mode, color_pairs, motion_blur_rows, dotted_mode=dotted_mode)

    inner_width = 72
    title_width = max(map(len, _TITLE_ART))
    title_box_width = title_width + 2
    title_box_top = "+" + "-" * title_width + "+"
    title_box_bottom = title_box_top
    prompt_box_width = 25
    content = {
        5: title_box_top,
        6: "|" + _TITLE_ART[0] + "|",
        7: "|" + _TITLE_ART[1] + "|",
        8: "|" + _TITLE_ART[2] + "|",
        9: title_box_bottom,
    }
    prompt_top, prompt_middle, prompt_bottom = text_box(
        "Press Space to start." if blink_visible else "", prompt_box_width
    )
    content.update({11: prompt_top, 12: prompt_middle, 13: prompt_bottom})
    for start_row, text in ((15, "[C] Toggle color"), (19, "[X] Toggle dots")):
        top, middle, bottom = text_box(text, prompt_box_width)
        content.update({start_row: top, start_row + 1: middle, start_row + 2: bottom})
    colorful_rows = {
        6: (len(_TITLE_ART[0]), _TITLE_SEGMENTS[0], title_box_width),
        7: (len(_TITLE_ART[1]), _TITLE_SEGMENTS[1], title_box_width),
        8: (len(_TITLE_ART[2]), _TITLE_SEGMENTS[2], title_box_width),
    }
    draw_right_panel(stdscr, content, colored_mode, color_pairs, colorful_rows=colorful_rows)
    stdscr.refresh()

#-----------------------------------------------------------------------------