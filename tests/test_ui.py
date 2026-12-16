"""Tes bahwa fungsi UI menggambar elemen pada posisi yang diharapkan."""

import unittest
from unittest.mock import patch

from config import block_symbols, height, width
import ui
from ui import BORDER_COLOR_PAIR, PAUSE_BLINK_INTERVAL, RIGHT_PANEL_INNER_WIDTH, RIGHT_PANEL_X, _TITLE_ART, _TITLE_FONT, _TITLE_SEGMENTS, _draw_board, draw, draw_game_over, draw_pause, draw_title_screen, pause_game

#-----------------------------------------------------------------------------

class FakeScreen:
    #---------------------------------------------
    def __init__(self, keys=(), size=(40, 120)):
        self.writes = []
        self.attributes = []
        self.keys = iter(keys)
        self.refresh_count = 0
        self.size = size
    #---------------------------------------------
    def erase(self):
        pass
    #---------------------------------------------
    def addstr(self, row, col, text, *args):
        self.writes.append((row, col, text))
        if args:
            self.attributes.append((row, col, args[0]))
    #---------------------------------------------
    def refresh(self):
        self.refresh_count += 1
    #---------------------------------------------
    def nodelay(self, enabled):
        pass
    #---------------------------------------------
    def getch(self):
        return next(self.keys)
    #---------------------------------------------
    def getmaxyx(self):
        return self.size

#---------------------------------------------

class PauseScreenTests(unittest.TestCase):

    #---------------------------------------------

    def test_board_side_borders_alternate_hash_and_percent(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]

        draw(screen, board, [(0, 0)], 3, 0, 0, 0, "AA", False, {})

        for row in range(height):
            left_border = "|%|" if row % 2 == 0 else "|#|"
            right_border = "|#|" if row % 2 == 0 else "|%|"
            self.assertIn((3 + row, 2, left_border), screen.writes)
            self.assertIn((3 + row, 5 + width * 2, right_border), screen.writes)

    #---------------------------------------------

    def test_draw_pause_keeps_board_visible_and_places_menu_on_right(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        board[10][2] = "ZZ"
        original_board = [row[:] for row in board]
        shape = [(0, 0)]

        draw_pause(screen, board, shape, 3, 1, 200, 500, "AA", False, {}, blink_visible=False)

        self.assertIn((13, 9, "ZZ"), screen.writes)
        self.assertIn((4, 11, "AA"), screen.writes)
        self.assertIn((1, 29, " " + "__" * 38 + "_"), screen.writes)
        self.assertIn((2, 29, "|" + "#%" * 38 + "|"), screen.writes)
        self.assertIn((23, 29, "|" + "%#" * 38 + "|"), screen.writes)
        self.assertIn((24, 29, " " + "¯¯" * 38 + "¯"), screen.writes)
        resume_row = next(write for write in screen.writes if write[:2] == (8, 32))
        self.assertEqual(resume_row[2], "[ESC] Resume".center(72))
        self.assertIn((11, 32, "[C] Change color".center(72)), screen.writes)
        self.assertIn((14, 32, "[Q] Quit".center(72)), screen.writes)
        self.assertNotIn((13, 9, ":;"), screen.writes)
        self.assertEqual(board, original_board)

    #---------------------------------------------

    def test_draw_pause_blinks_active_and_landed_blocks(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        board[5][4] = "AA"

        draw_pause(screen, board, [(0, 0)], 3, 0, 0, 0, "BB", False, {}, blink_visible=True)

        self.assertIn((3, 5, ".."), screen.writes)
        self.assertIn((3, 11, "::"), screen.writes)
        self.assertIn((8, 13, "::"), screen.writes)
        self.assertNotIn((3, 11, "BB"), screen.writes)

        screen = FakeScreen()
        draw_pause(screen, board, [(0, 0)], 3, 0, 0, 0, "BB", False, {}, blink_visible=False)

        self.assertIn((3, 11, "BB"), screen.writes)
        self.assertIn((8, 13, "AA"), screen.writes)
        self.assertNotIn((3, 11, ";;"), screen.writes)

    #---------------------------------------------

    def test_paused_piece_blink_uses_block_color_only_when_color_mode_is_on(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        board[5][4] = "AA"

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id + 10) as color_pair:
            draw_pause(screen, board, [(0, 0)], 3, 0, 0, 0, "BB", True, {"AA": 3, "BB": 2}, blink_visible=True)

        self.assertIn((3, 11, "::"), screen.writes)
        self.assertIn((8, 13, "::"), screen.writes)
        self.assertIn((3, 11, 12), screen.attributes)
        self.assertIn((8, 13, 13), screen.attributes)
        self.assertEqual([call.args[0] for call in color_pair.call_args_list], [2, 3])

        screen = FakeScreen()
        with patch("ui.curses.color_pair") as color_pair:
            draw_pause(screen, board, [(0, 0)], 3, 0, 0, 0, "BB", False, {"AA": 3, "BB": 2}, blink_visible=True)

        self.assertIn((3, 11, "::"), screen.writes)
        self.assertIn((8, 13, "::"), screen.writes)
        self.assertIn((3, 11, ui.curses.A_NORMAL), screen.attributes)
        color_pair.assert_not_called()

    #---------------------------------------------

    def test_pause_blink_toggles_while_still_accepting_escape(self):
        screen = FakeScreen([-1, -1, 27])
        board = [[""] * width for _ in range(height)]

        with patch("ui.time.monotonic", side_effect=(0.0, 0.79, 0.81)), patch("ui.time.sleep"):
            should_quit, colored_mode = pause_game(
                screen, board, [(0, 0)], 3, 0, 0, 0, "AA", False, {}
            )

        self.assertFalse(should_quit)
        self.assertFalse(colored_mode)
        self.assertEqual(screen.refresh_count, 2)

    #---------------------------------------------

    def test_draw_places_ascii_title_and_hud_in_full_height_right_panel(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id):
            draw(screen, board, [(0, 0)], 3, 0, 250, 900, "AA", True, {"AA": 1})

        self.assertIn((1, 48, " " + "__" * 29 + "_"), screen.writes)
        self.assertIn((2, 48, "|" + "#%" * 29 + "|"), screen.writes)
        self.assertIn((23, 48, "|" + "%#" * 29 + "|"), screen.writes)
        self.assertIn((24, 48, " " + "¯¯" * 29 + "¯"), screen.writes)
        self.assertIn((9, 51, "Score: 250".center(54)), screen.writes)
        self.assertIn((12, 51, "Best: 900".center(54)), screen.writes)
        self.assertIn((15, 51, "Color: ON".center(54)), screen.writes)
        self.assertEqual(len({len(line) for line in _TITLE_ART}), 1)
        self.assertFalse(any(title_line in text for _, _, text in screen.writes for title_line in _TITLE_ART))
        self.assertFalse(any("Terminal TETRIS" in text for _, _, text in screen.writes))
        self.assertFalse(any("STATUS" in text or "Stack, clear, score!" in text for _, _, text in screen.writes))
    
    #---------------------------------------------

    def test_next_piece_preview_is_centered_in_narrow_middle_panel(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        horizontal_shape = [(0, 0), (1, 0), (2, 0), (3, 0)]
        color_pairs = {"AA": 2, BORDER_COLOR_PAIR: 3}

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id + 10):
            draw(
                screen,
                board,
                (),
                0,
                0,
                0,
                0,
                "",
                True,
                color_pairs,
                next_shape=horizontal_shape,
                next_block_symbol="AA",
            )

        self.assertIn((1, 29, " " + "__" * 8 + "_"), screen.writes)
        self.assertIn((4, 32, "   Next:    "), screen.writes)
        for col in (34, 36, 38, 40):
            self.assertIn((12, col, "AA"), screen.writes)
            self.assertIn((12, col, 12), screen.attributes)
        self.assertIn((1, 48, " " + "__" * 29 + "_"), screen.writes)
        self.assertIn((9, 51, "Score: 0".center(54)), screen.writes)

    #---------------------------------------------

    def test_next_panel_fits_horizontal_piece_between_board_and_status(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        horizontal_shape = [(0, 0), (1, 0), (2, 0), (3, 0)]

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id + 10):
            draw(
                screen,
                board,
                (),
                0,
                0,
                0,
                0,
                "",
                True,
                {"AA": 2, BORDER_COLOR_PAIR: 3},
                next_shape=horizontal_shape,
                next_block_symbol="AA",
            )

        self.assertIn((1, 29, " " + "__" * 8 + "_"), screen.writes)
        self.assertIn((2, 29, "|" + "#%" * 8 + "|"), screen.writes)
        self.assertIn((4, 32, "   Next:    "), screen.writes)
        for col in (34, 36, 38, 40):
            self.assertIn((12, col, "AA"), screen.writes)
            self.assertIn((12, col, 12), screen.attributes)
        self.assertIn((1, 48, " " + "__" * 29 + "_"), screen.writes)

    #---------------------------------------------

    def test_title_screen_uses_game_layout_and_blinks_start_prompt(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]

        draw_title_screen(screen, board, blink_visible=True)

        self.assertIn((1, 2, " " + "__" * (width + 2) + "_"), screen.writes)
        self.assertIn((1, 29, " " + "__" * 38 + "_"), screen.writes)
        self.assertIn((2, 29, "|" + "#%" * 38 + "|"), screen.writes)
        self.assertIn((23, 29, "|" + "%#" * 38 + "|"), screen.writes)
        self.assertIn((24, 29, " " + "¯¯" * 38 + "¯"), screen.writes)
        for row, title_line in enumerate(_TITLE_ART, start=6):
            self.assertIn((row, 32, title_line.center(72)), screen.writes)
        self.assertIn((15, 32, "Press Space to start.".center(72)), screen.writes)
        self.assertEqual(len(next(text for row, col, text in screen.writes if (row, col) == (1, 2))), 2 * width + 6)
        self.assertEqual(len(next(text for row, col, text in screen.writes if (row, col) == (1, 29))), 78)

        screen = FakeScreen()
        draw_title_screen(screen, board, blink_visible=False)
        self.assertIn((15, 32, "".center(72)), screen.writes)

    #---------------------------------------------

    def test_title_screen_colors_wordmark_and_all_borders_when_color_mode_is_on(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        color_pairs = {symbol: index + 1 for index, symbol in enumerate(block_symbols)}
        color_pairs[BORDER_COLOR_PAIR] = len(block_symbols) + 1
        pair_attribute = lambda pair_id: pair_id + 100

        with patch("ui.curses.color_pair", side_effect=pair_attribute):
            draw_title_screen(screen, board, colored_mode=True, color_pairs=color_pairs)

        cyan_attribute = pair_attribute(color_pairs[BORDER_COLOR_PAIR])
        for position in ((1, 2), (3, 2), (3, 29), (3, 104), (24, 2), (24, 29)):
            self.assertIn((*position, cyan_attribute), screen.attributes)

        palette = [color_pairs[symbol] for symbol in block_symbols]
        for title_row, segments in enumerate(_TITLE_SEGMENTS):
            screen_row = 6 + title_row
            cursor = RIGHT_PANEL_X + 3 + (RIGHT_PANEL_INNER_WIDTH - len(_TITLE_ART[title_row])) // 2
            for segment, letter_index in segments:
                expected_attribute = ui.curses.A_NORMAL
                if letter_index is not None:
                    expected_attribute = pair_attribute(palette[letter_index % len(palette)])
                self.assertIn((screen_row, cursor, segment), screen.writes)
                self.assertIn((screen_row, cursor, expected_attribute), screen.attributes)
                cursor += len(segment)
    
    #---------------------------------------------

    def test_status_panel_border_is_cyan_only_in_color_mode(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]
        color_pairs = {BORDER_COLOR_PAIR: 9, "AA": 1}

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id + 100):
            draw(screen, board, [(0, 0)], 3, 0, 0, 0, "AA", True, color_pairs)

        self.assertIn((1, 48, 109), screen.attributes)
        self.assertIn((3, 48, 109), screen.attributes)
        self.assertIn((3, 105, 109), screen.attributes)

    #---------------------------------------------

    def test_pause_and_game_over_borders_turn_cyan_with_color_mode(self):
        board = [[""] * width for _ in range(height)]
        color_pairs = {BORDER_COLOR_PAIR: 9}

        pause_screen = FakeScreen()
        game_over_screen = FakeScreen([ord("x")])
        with patch("ui.curses.color_pair", return_value=109):
            draw_pause(pause_screen, board, (), 0, 0, 0, 0, "", True, color_pairs)
            draw_game_over(game_over_screen, board, 0, 0, True, color_pairs)

        for screen in (pause_screen, game_over_screen):
            self.assertIn((1, 29, 109), screen.attributes)
            self.assertIn((3, 29, 109), screen.attributes)
            self.assertIn((3, 104, 109), screen.attributes)
            self.assertIn((24, 29, 109), screen.attributes)

    #---------------------------------------------

    def test_game_over_uses_same_right_box_and_keeps_final_board(self):
        screen = FakeScreen([ord("x")])
        board = [[""] * width for _ in range(height)]
        board[-1][0] = "AA"

        draw_game_over(screen, board, 1200, 3400, False, {})

        self.assertIn((1, 29, " " + "__" * 38 + "_"), screen.writes)
        self.assertIn((2, 29, "|" + "#%" * 38 + "|"), screen.writes)
        self.assertIn((23, 29, "|" + "%#" * 38 + "|"), screen.writes)
        self.assertIn((24, 29, " " + "¯¯" * 38 + "¯"), screen.writes)
        self.assertIn((4, 32, "GAME OVER!".center(72)), screen.writes)
        self.assertIn((10, 32, "Final score: 1200".center(72)), screen.writes)
        self.assertIn((13, 32, "Best score: 3400".center(72)), screen.writes)
        self.assertIn((17, 32, "Press any button to quit.".center(72)), screen.writes)
        self.assertIn((22, 5, "!!"), screen.writes)

    #---------------------------------------------

    def test_game_over_blink_swaps_at_hash_checkerboard_and_landed_blocks(self):
        screen = FakeScreen([-1, ord("x")])
        board = [[""] * width for _ in range(height)]
        board[5][4] = "AA"

        with patch("ui.time.monotonic", side_effect=(0.0, PAUSE_BLINK_INTERVAL)), patch("ui.time.sleep"):
            draw_game_over(screen, board, 500, 1000, False, {})

        self.assertIn((3, 5, "@ "), screen.writes)
        self.assertIn((3, 7, "# "), screen.writes)
        self.assertIn((8, 13, "!!"), screen.writes)
        self.assertIn((3, 5, "# "), screen.writes)
        self.assertIn((3, 7, "@ "), screen.writes)
        self.assertIn((8, 13, "AA"), screen.writes)
        self.assertEqual(screen.refresh_count, 2)

    #---------------------------------------------

    def test_game_over_fills_every_empty_cell_with_alternating_at_and_hash(self):
        board = [[""] * width for _ in range(height)]
        board[5][4] = "AA"

        for blink_visible in (True, False):
            screen = FakeScreen()
            _draw_board(
                screen,
                board,
                (),
                0,
                0,
                "",
                False,
                {},
                game_over_blink=True,
                blink_visible=blink_visible,
            )

            for row in range(height):
                for col in range(width):
                    drawn_cell = next(
                        text
                        for screen_row, screen_col, text in screen.writes
                        if (screen_row, screen_col) == (3 + row, 5 + col * 2)
                    )
                    if board[row][col]:
                        expected = "!!" if blink_visible else board[row][col]
                        self.assertEqual(drawn_cell, expected)
                    else:
                        at_cell = (row + col) % 2 == (0 if blink_visible else 1)
                        self.assertEqual(drawn_cell, "@ " if at_cell else "# ")

    #---------------------------------------------

    def test_draw_colors_motion_blur_to_match_the_block_when_color_mode_is_on(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]

        with patch("ui.curses.color_pair", return_value=8):
            draw(
                screen,
                board,
                [(0, 0)],
                3,
                5,
                0,
                0,
                "AA",
                True,
                {"AA": 1},
                motion_blur_rows=(4,),
            )

        self.assertIn((7, 11, "AA"), screen.writes)
        self.assertIn((7, 11, 8 | ui.curses.A_DIM), screen.attributes)

    #---------------------------------------------

    def test_draw_keeps_motion_blur_monochrome_when_color_mode_is_off(self):
        screen = FakeScreen()
        board = [[""] * width for _ in range(height)]

        with patch("ui.curses.color_pair", return_value=8) as color_pair:
            draw(
                screen,
                board,
                [(0, 0)],
                3,
                5,
                0,
                0,
                "AA",
                False,
                {"AA": 1},
                motion_blur_rows=(4,),
            )

        self.assertIn((7, 11, "AA"), screen.writes)
        self.assertIn((7, 11, ui.curses.A_DIM), screen.attributes)
        color_pair.assert_not_called()

    #---------------------------------------------

    def test_t_and_i_keep_their_original_glyph_shapes(self):
        self.assertEqual(_TITLE_FONT["T"][1], " # ")
        self.assertEqual(_TITLE_FONT["I"][1], " # ")

    #---------------------------------------------

    def test_c_toggles_color_while_paused_and_esc_resumes(self):
        screen = FakeScreen([ord("c"), 27])
        board = [[""] * width for _ in range(height)]

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id):
            should_quit, colored_mode = pause_game(
                screen, board, [(0, 0)], 3, 0, 0, 0, "AA", False, {"AA": 1}
            )

        self.assertFalse(should_quit)
        self.assertTrue(colored_mode)
        self.assertEqual(screen.refresh_count, 2)
    
    #---------------------------------------------

    def test_q_quits_and_preserves_color_mode(self):
        screen = FakeScreen([ord("Q")])
        board = [[""] * width for _ in range(height)]

        with patch("ui.curses.color_pair", side_effect=lambda pair_id: pair_id):
            should_quit, colored_mode = pause_game(
                screen, board, [(0, 0)], 3, 0, 0, 0, "AA", True, {"AA": 1}
            )

        self.assertTrue(should_quit)
        self.assertTrue(colored_mode)

    #---------------------------------------------

if __name__ == "__main__":
    unittest.main()

#-----------------------------------------------------------------------------