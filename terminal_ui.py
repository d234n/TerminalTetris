def draw_terminal_size(stdscr, rows, cols):

    """Beri tahu pemain ukuran terminal saat ini."""
    
    stdscr.erase()
    stdscr.addstr(0, 0, f"Terminal terbaca: {rows} baris x {cols} kolom")
    stdscr.addstr(1, 0, "Kirim angka ukuran terminal ini.")
    stdscr.refresh()

#-----------------------------------------------------------------------------