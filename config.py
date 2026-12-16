"""Pengaturan ukuran papan, bentuk tetromino, dan simbol balok."""

import os

# Ukuran papan game, dihitung dalam kotak.

width = 10
height = 20
LINE_CLEAR_DURATION = 1.0

# File untuk menyimpan skor tertinggi di folder project.

HIGH_SCORE_FILE = os.path.join(os.path.dirname(__file__), "high_score.txt")

# Setiap bentuk berisi koordinat (kolom, baris) untuk empat kotaknya.
# Koordinat di bawah ini dipakai untuk menggambar, memutar, dan menggerakkan balok.

shapes = [
    [(0, 1), (1, 1), (2, 1), (3, 1)],  # I
    [(1, 0), (2, 0), (1, 1), (2, 1)],  # O
    [(1, 0), (0, 1), (1, 1), (2, 1)],  # T
    [(1, 0), (2, 0), (0, 1), (1, 1)],  # S
    [(0, 0), (1, 0), (1, 1), (2, 1)],  # Z
    [(0, 0), (0, 1), (1, 1), (2, 1)],  # J
    [(2, 0), (0, 1), (1, 1), (2, 1)],  # L
]

# Simbol visual yang dipilih secara acak untuk balok.

block_symbols = [
    "[]", "55", "##", "AA", "BB", "CC", "DD", "EE", "FF", "GG", "HH", "II",
    "JJ", "KK", "LL", "MM", "NN", "OO", "PP", "QQ", "RR", "SS", "TT", "UU",
    "VV", "WW", "XX", "YY", "ZZ",
]

#-----------------------------------------------------------------------------