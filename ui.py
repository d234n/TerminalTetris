"""Compatibility facade for the terminal Tetris UI modules."""

from board_ui import (
    BORDER_COLOR_PAIR,
    NEXT_PANEL_WIDTH,
    NEXT_PANEL_X,
    RIGHT_PANEL_INNER_WIDTH,
    RIGHT_PANEL_WIDTH,
    RIGHT_PANEL_X,
    STATUS_PANEL_WIDTH,
    STATUS_PANEL_X,
    border_attribute as _border_attribute,
    draw_board as _draw_board,
    draw_right_panel as _draw_right_panel,
    setup_colors,
)

#-----------------------------------------------------------------------------

from game_over_ui import draw_game_over
from main_game_ui import draw, draw_info_panel as _draw_info_panel, draw_next_panel as _draw_next_panel
from pause_screen_ui import PAUSE_BLINK_INTERVAL, draw_pause, pause_game
from terminal_ui import draw_terminal_size
from title_screen_ui import (
    _TITLE_ART,
    _TITLE_FONT,
    _TITLE_SEGMENTS,
    build_title_segments as _build_title_segments,
    draw_title_screen,
)

#-----------------------------------------------------------------------------

__all__ = [
    "BORDER_COLOR_PAIR",
    "NEXT_PANEL_WIDTH",
    "NEXT_PANEL_X",
    "PAUSE_BLINK_INTERVAL",
    "RIGHT_PANEL_INNER_WIDTH",
    "RIGHT_PANEL_WIDTH",
    "RIGHT_PANEL_X",
    "STATUS_PANEL_WIDTH",
    "STATUS_PANEL_X",
    "draw",
    "draw_game_over",
    "draw_pause",
    "draw_terminal_size",
    "draw_title_screen",
    "pause_game",
    "setup_colors",
]

#-----------------------------------------------------------------------------