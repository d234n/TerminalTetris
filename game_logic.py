"""Aturan permainan: gerakan balok, baris, dan skor tertinggi."""

from config import HIGH_SCORE_FILE, height, width

#-----------------------------------------------------------------------------

def load_high_score():

    """Baca skor tertinggi. Gunakan 0 jika file belum ada atau isinya tidak valid."""

    try:
        with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
            value = file.read().strip()
        if value.isdigit():
            return int(value)
        return 0
    except (FileNotFoundError, ValueError):
        return 0

#-----------------------------------------------------------------------------

def save_high_score(score):

    """Simpan skor, dan jangan biarkan skor negatif masuk ke file."""

    try:
        with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as file:
            file.write(str(max(0, score)))
    except OSError:
        pass

#-----------------------------------------------------------------------------

def update_high_score(current_score, best_score):

    """Simpan skor baru hanya jika lebih tinggi dari skor sebelumnya."""

    if current_score > best_score:
        best_score = current_score
        save_high_score(best_score)
    return best_score

#-----------------------------------------------------------------------------

def rotate(shape):

    """Putar semua koordinat balok 90 derajat."""

    return [(3 - y, x) for x, y in shape]

#-----------------------------------------------------------------------------

def can_move(board, shape, x, y):

    """Periksa apakah balok bisa ditempatkan di posisi (x, y)."""

    for dx, dy in shape:
        nx = x + dx
        ny = y + dy

        if nx < 0 or nx >= width or ny >= height:
            return False

        if ny >= 0 and board[ny][nx]:
            return False

    return True

#-----------------------------------------------------------------------------

def clear_lines(board):

    """Hapus baris penuh, lalu kembalikan jumlah baris yang dihapus."""
    
    remaining = []
    for row in board:
        if not all(row):
            remaining.append(row)

    cleared = height - len(remaining)

    while len(remaining) < height:
        remaining.insert(0, [""] * width)

    board[:] = remaining
    return cleared

#-----------------------------------------------------------------------------