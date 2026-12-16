"""
=================================================
Loop utama game
=================================================
"""

import curses
import random
import time

from config import LINE_CLEAR_DURATION, block_symbols, height, shapes, width
from game_logic import can_move, clear_lines, load_high_score, rotate, update_high_score
from sound import play_sound
from ui import PAUSE_BLINK_INTERVAL, draw, draw_game_over, draw_terminal_size, draw_title_screen, pause_game, setup_colors

FALL_DELAY = 0.5
HARD_DROP_FRAME_DELAY = 0.02

#-----------------------------------------------------------------------------

def _hard_drop_frames(board, shape, x, start_y):

    """Hitung posisi jatuh dan baris bayangan untuk setiap frame animasi."""

    landing_y = start_y
    while can_move(board, shape, x, landing_y + 1):
        landing_y += 1

    frames = tuple(
        (
            frame_y,
            tuple(range(max(start_y, frame_y - 3), frame_y)),
        )
        for frame_y in range(start_y + 1, landing_y + 1)
    )
    return landing_y, frames

#-----------------------------------------------------------------------------

def _animate_hard_drop(
    stdscr,
    board,
    shape,
    x,
    start_y,
    score,
    best_score,
    block_symbol,
    colored_mode,
    color_pairs,
    next_shape=(),
    next_block_symbol="",
):
    
    """Tampilkan animasi jatuh cepat, lalu kembalikan posisi akhirnya."""

    landing_y, frames = _hard_drop_frames(board, shape, x, start_y)
    play_sound("hard_drop")

    for frame_y, blur_rows in frames:
        draw(
            stdscr,
            board,
            shape,
            x,
            frame_y,
            score,
            best_score,
            block_symbol,
            colored_mode,
            color_pairs,
            motion_blur_rows=blur_rows,
            next_shape=next_shape,
            next_block_symbol=next_block_symbol,
        )
        time.sleep(HARD_DROP_FRAME_DELAY)

    return landing_y


def _animate_line_clear(
    stdscr,
    board,
    rows,
    score,
    best_score,
    colored_mode,
    color_pairs,
    next_shape,
    next_block_symbol,
):
    
    """Tampilkan baris penuh yang menghilang dari tengah selama satu detik."""

    started_at = time.monotonic()
    while True:
        progress = min(1.0, (time.monotonic() - started_at) / LINE_CLEAR_DURATION)
        draw(
            stdscr,
            board,
            (),
            0,
            0,
            score,
            best_score,
            "",
            colored_mode,
            color_pairs,
            line_clear_rows=rows,
            line_clear_progress=progress,
            next_shape=next_shape,
            next_block_symbol=next_block_symbol,
        )
        if progress >= 1.0:
            return
        time.sleep(0.03)

#-----------------------------------------------------------------------------

class _TitleDemo:

    """Simulasi balok yang bergerak di title screen sebelum game dimulai."""

    def __init__(self, color_pairs):
        self.board = [[""] * width for _ in range(height)]
        self.color_pairs = color_pairs
        self.colored_mode = False
        self.frame = 0
        self.last_fall = time.monotonic()
        self.drop_frames = None
        self.drop_complete = False
        self._spawn_piece()

    #---------------------------------------------

    def _spawn_piece(self):

        """Pilih balok dan posisi tujuan baru untuk demo."""

        self.shape = random.choice(shapes)

        for _ in range(random.randrange(4)):
            self.shape = rotate(self.shape)

        self.block_symbol = random.choice(block_symbols)
        self.x = 3
        self.y = 0
        self.target_x = random.randint(0, width - 4)
        self.fast_drop = random.random() < 0.22
        self.drop_frames = None
        self.drop_complete = False

    #---------------------------------------------

    def _lock_piece(self):

        """Letakkan balok demo di papan, hapus baris penuh, lalu lanjutkan."""

        for dx, dy in self.shape:
            nx = self.x + dx
            ny = self.y + dy
            if 0 <= ny < height:
                self.board[ny][nx] = self.block_symbol

        clear_lines(self.board)
        self._spawn_piece()
        if not can_move(self.board, self.shape, self.x, self.y):
            self.board = [[""] * width for _ in range(height)]
            self._spawn_piece()

    #---------------------------------------------        

    def step(self, now):

        """Majukan simulasi satu frame dan kembalikan baris efek bayangan."""

        self.frame += 1

        if self.frame % 2 == 0 and self.x != self.target_x:
            direction = 1 if self.x < self.target_x else -1
            if can_move(self.board, self.shape, self.x + direction, self.y):
                self.x += direction

        if self.drop_complete:
            self._lock_piece()
            return ()

        if self.drop_frames is not None:
            if not self.drop_frames:
                self._lock_piece()
                return ()

            self.y, blur_rows = self.drop_frames.pop(0)
            if not self.drop_frames:
                self.drop_complete = True
            return blur_rows

        if now - self.last_fall < FALL_DELAY:
            return ()

        self.last_fall = now
        if self.fast_drop:
            self.fast_drop = False
            _, frames = _hard_drop_frames(self.board, self.shape, self.x, self.y)
            self.drop_frames = list(frames)
            if self.drop_frames:
                self.y, blur_rows = self.drop_frames.pop(0)
                if not self.drop_frames:
                    self.drop_complete = True
                return blur_rows
            self._lock_piece()
            return ()

        if can_move(self.board, self.shape, self.x, self.y + 1):
            self.y += 1
        else:
            self._lock_piece()
        return ()

#-----------------------------------------------------------------------------

def _show_title_screen(stdscr, color_pairs):

    """Tampilkan title screen sampai player menekan Spasi."""

    demo = _TitleDemo(color_pairs)
    blink_visible = True
    last_blink = time.monotonic()
    stdscr.nodelay(True)

    while True:
        rows, cols = stdscr.getmaxyx()
        if rows < height + 7 or cols < 108:
            draw_terminal_size(stdscr, rows, cols)
            time.sleep(0.1)
            continue

        key = stdscr.getch()
        if key == ord(" "):
            play_sound("title")
            return demo.colored_mode
        if key in (ord("c"), ord("C")) and demo.color_pairs:
            play_sound("toggle_color")
            demo.colored_mode = not demo.colored_mode

        now = time.monotonic()
        if now - last_blink >= PAUSE_BLINK_INTERVAL:
            blink_visible = not blink_visible
            last_blink = now

        motion_blur_rows = demo.step(now)
        draw_title_screen(
            stdscr,
            demo.board,
            demo.shape,
            demo.x,
            demo.y,
            demo.block_symbol,
            demo.colored_mode,
            demo.color_pairs,
            motion_blur_rows,
            blink_visible,
        )
        time.sleep(HARD_DROP_FRAME_DELAY if demo.drop_frames is not None else 0.06)

#-----------------------------------------------------------------------------

def main(stdscr):

    """Jalankan permainan di terminal yang dikelola oleh curses."""

    curses.curs_set(0)
    stdscr.keypad(True)
    stdscr.nodelay(True)

    color_pairs = setup_colors()
    while True:
        colored_mode = _show_title_screen(stdscr, color_pairs)

        board = [[""] * width for _ in range(height)]
        score = 0
        best_score = load_high_score()
        game_over = False
        return_to_title = False

        shape = random.choice(shapes)
        block_symbol = random.choice(block_symbols)
        next_shape = random.choice(shapes)
        next_block_symbol = random.choice(block_symbols)
        x, y = 3, 0

        last_fall = time.monotonic()
        fall_delay = FALL_DELAY

        while not game_over:
            rows, cols = stdscr.getmaxyx()
            #---------------------------------------------
            if rows < height + 7 or cols < 108:
                draw_terminal_size(stdscr, rows, cols)
                time.sleep(0.1)
                continue

            key = stdscr.getch()
            #---------------------------------------------
            if key == 27:
                play_sound("pause")
                action, colored_mode = pause_game(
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
                )

                if action == "game_over":
                    game_over = True
                    break
                if action == "title":
                    return_to_title = True
                    break

                last_fall = time.monotonic()
                continue
            #---------------------------------------------
            if key in (ord("q"), ord("Q")):
                play_sound("quit")
                break
            elif key in (ord("c"), ord("C")) and color_pairs:
                play_sound("toggle_color")
                colored_mode = not colored_mode
            #---------------------------------------------
            if key == curses.KEY_LEFT:
                if can_move(board, shape, x - 1, y):
                    x -= 1
            elif key == curses.KEY_RIGHT:
                if can_move(board, shape, x + 1, y):
                    x += 1
            elif key == curses.KEY_UP:
                rotated = rotate(shape)
                if can_move(board, rotated, x, y):
                    shape = rotated
            elif key == curses.KEY_DOWN:
                if can_move(board, shape, x, y + 1):
                    play_sound("soft_drop")
                    y += 1
            elif key == ord(" "):
                y = _animate_hard_drop(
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
                    next_shape,
                    next_block_symbol,
                )
                last_fall = 0

            now = time.monotonic()

            if now - last_fall >= fall_delay:
                if can_move(board, shape, x, y + 1):
                    y += 1
                else:
                    for dx, dy in shape:
                        nx = x + dx
                        ny = y + dy

                        if 0 <= ny < height:
                            board[ny][nx] = block_symbol

                    completed_rows = tuple(
                        row_index
                        for row_index, row_cells in enumerate(board)
                        if all(row_cells)
                    )
                    if completed_rows:
                        play_sound("line_clear")
                        _animate_line_clear(
                            stdscr,
                            board,
                            completed_rows,
                            score,
                            best_score,
                            colored_mode,
                            color_pairs,
                            next_shape,
                            next_block_symbol,
                        )

                    cleared = clear_lines(board)
                    score += cleared * 100
                    best_score = update_high_score(score, best_score)

                    shape = next_shape
                    block_symbol = next_block_symbol
                    next_shape = random.choice(shapes)
                    next_block_symbol = random.choice(block_symbols)
                    x, y = 3, 0

                    if not can_move(board, shape, x, y):
                        game_over = True

                last_fall = now

            draw(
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
                next_shape=next_shape,
                next_block_symbol=next_block_symbol,
            )
            time.sleep(0.03)

        if return_to_title:
            continue

        game_over_action = draw_game_over(stdscr, board, score, best_score, colored_mode, color_pairs)
        if game_over_action == "title":
            continue
        break

#-----------------------------------------------------------------------------
