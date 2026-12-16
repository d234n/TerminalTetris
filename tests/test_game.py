"""Tes untuk animasi jatuh dan simulasi layar judul."""

import unittest
from unittest.mock import patch

from config import height, width
from game import HARD_DROP_FRAME_DELAY, _TitleDemo, _animate_hard_drop, _show_title_screen

#-----------------------------------------------------------------------------

class FakeTerminal:
    #---------------------------------------------
    def __init__(self, keys):
        self.keys = iter(keys)
        self.size = (40, 120)
        self.nodelay_value = None
    #---------------------------------------------
    def getmaxyx(self):
        return self.size
    #---------------------------------------------
    def getch(self):
        return next(self.keys)
    #---------------------------------------------
    def nodelay(self, value):
        self.nodelay_value = value

#-----------------------------------------------------------------------------

class HardDropAnimationTests(unittest.TestCase):

    #---------------------------------------------

    def test_hard_drop_draws_each_step_with_a_three_frame_trail(self):
        board = [[""] * width for _ in range(height)]

        with patch("game.draw") as draw_mock, patch("game.time.sleep") as sleep_mock:
            landing_y = _animate_hard_drop(
                object(), board, [(0, 0)], 0, 0, 0, 0, "AA", False, {"AA": 1}
            )

        self.assertEqual(landing_y, height - 1)
        self.assertEqual(draw_mock.call_count, height - 1)
        self.assertEqual(sleep_mock.call_count, height - 1)
        self.assertEqual({call.args[0] for call in sleep_mock.call_args_list}, {HARD_DROP_FRAME_DELAY})
        self.assertEqual(draw_mock.call_args_list[0].kwargs["motion_blur_rows"], (0,))
        self.assertEqual(
            draw_mock.call_args_list[-1].kwargs["motion_blur_rows"],
            (height - 4, height - 3, height - 2),
        )

#-----------------------------------------------------------------------------

class TitleDemoTests(unittest.TestCase):

    #---------------------------------------------

    def test_fast_demo_piece_moves_with_motion_trail_without_locking(self):
        demo = _TitleDemo({})
        demo.fast_drop = True
        demo.target_x = demo.x
        demo.last_fall = 0.0
        demo.shape = [(0, 0)]

        frame_blurs = [demo.step(0.5)]
        now = 0.5
        for _ in range(height - 2):
            now += HARD_DROP_FRAME_DELAY
            frame_blurs.append(demo.step(now))

        self.assertEqual(demo.y, height - 1)
        self.assertEqual(len(frame_blurs), height - 1)
        self.assertEqual(frame_blurs[0], (0,))
        self.assertEqual(frame_blurs[-1], (height - 4, height - 3, height - 2))
        self.assertTrue(all(not cell for row in demo.board for cell in row))

        demo.step(now + HARD_DROP_FRAME_DELAY)
        self.assertTrue(any(cell for row in demo.board for cell in row))

    #---------------------------------------------

    def test_normal_demo_piece_uses_gameplay_fall_delay(self):
        demo = _TitleDemo({})
        demo.fast_drop = False
        demo.target_x = demo.x
        demo.last_fall = 0.0

        self.assertEqual(demo.step(0.49), ())
        self.assertEqual(demo.y, 0)
        self.assertEqual(demo.step(0.5), ())
        self.assertEqual(demo.y, 1)

    #---------------------------------------------

    def test_demo_locks_piece_and_clears_a_full_row(self):
        demo = _TitleDemo({})
        demo.board[height - 1] = ["AA"] * width
        demo.board[height - 1][0] = ""
        demo.shape = [(0, 0)]
        demo.x = 0
        demo.y = height - 1
        demo.block_symbol = "BB"

        with (
            patch("game.random.choice", side_effect=[[(0, 0)], "CC"]),
            patch("game.random.randrange", return_value=0),
            patch("game.random.randint", return_value=3),
            patch("game.random.random", return_value=1.0),
        ):
            demo._lock_piece()

        self.assertTrue(all(cell == "" for row in demo.board for cell in row))

    #---------------------------------------------

    def test_title_ignores_other_keys_toggles_color_with_c_and_starts_on_space(self):
        terminal = FakeTerminal([ord("q"), ord("c"), ord(" ")])

        with (
            patch("game.draw_title_screen") as draw_mock,
            patch("game.time.sleep"),
        ):
            colored_mode = _show_title_screen(terminal, {"AA": 1})

        self.assertTrue(colored_mode)
        self.assertEqual(draw_mock.call_count, 2)
        self.assertFalse(draw_mock.call_args_list[0].args[6])
        self.assertTrue(draw_mock.call_args_list[1].args[6])
        self.assertTrue(terminal.nodelay_value)

    #---------------------------------------------

    def test_space_starts_title_screen_with_color_mode_off_by_default(self):
        terminal = FakeTerminal([ord(" ")])

        with patch("game.draw_title_screen"), patch("game.time.sleep"):
            colored_mode = _show_title_screen(terminal, {"AA": 1})

        self.assertFalse(colored_mode)

    #---------------------------------------------

if __name__ == "__main__":
    unittest.main()

#-----------------------------------------------------------------------------