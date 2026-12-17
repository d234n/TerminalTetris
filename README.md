# Terminal Tetris

Terminal Tetris adalah permainan Tetris berbasis terminal yang dibuat dengan Python dan `curses`.

Fitur utama:

- Pergerakan dan rotasi tetromino.
- Preview balok berikutnya.
- Skor dan penyimpanan high score lokal.
- Mode warna yang dapat diubah dengan `C`.
- Mode titik pada sel kosong yang dapat diubah dengan `X`.
- Animasi hard drop dengan motion blur.
- Animasi penghapusan baris selama satu detik dari tengah ke arah kiri dan kanan.
- Pause screen, game over screen, dan title screen.
- Try again langsung dari game over screen.
- Efek suara untuk berbagai interaksi menggunakan mixer `pygame-ce`.

## Persyaratan

- Python 3.8 atau lebih baru.
- Terminal minimal 108 kolom dan 27 baris.
- Dukungan warna terminal.
- Windows: paket `windows-curses`.
- `pygame-ce` untuk mixer audio.

## Instalasi

Masuk ke folder project, lalu pasang dependency:

```text
python -m pip install -r requirements.txt
```

Pada Windows, pasang dukungan `curses` jika belum tersedia:

```text
python -m pip install windows-curses
```

Jalankan game dengan:

```text
python start_game.py
```

Pada Linux dan macOS, `curses` biasanya sudah tersedia sebagai bagian dari Python.

## Kontrol

| Tombol | Fungsi |
| --- | --- |
| Panah kiri | Memindahkan balok ke kiri |
| Panah kanan | Memindahkan balok ke kanan |
| Panah atas | Memutar balok |
| Panah bawah / PgDn | Menurunkan balok lebih cepat |
| Spasi saat bermain | Hard drop dengan motion blur |
| C | Mengaktifkan atau menonaktifkan mode warna |
| X | Mengaktifkan atau menonaktifkan titik pada sel kosong |
| ESC | Membuka pause screen |

### Title screen

- `Space`: memulai permainan.
- `C`: mengubah mode warna.
- `X`: mengubah mode titik.

### Pause screen

- `ESC`: melanjutkan permainan.
- `C`: mengubah mode warna.
- `X`: mengubah mode titik.
- `T`: kembali ke title screen.
- `Q`: masuk ke game over screen.

### Game over screen

- `Space`: mencoba permainan baru tanpa kembali ke title screen.
- `C`: mengubah mode warna.
- `T`: kembali ke title screen.
- `Q`: keluar dari game.

## Mekanik permainan

Balok jatuh secara otomatis. Susun balok agar satu baris terisi penuh.
Setiap baris yang dihapus memberikan 100 poin dan high score disimpan di
`high_score.txt`.

Saat melakukan hard drop, balok menampilkan efek motion blur. Saat satu atau lebih
baris penuh dihapus, permainan menampilkan animasi penghilangan dari titik tengah
baris menuju kedua sisi selama satu detik.

Mode titik mengganti sel kosong di dalam papan dengan karakter `. ` agar posisi
ruang kosong lebih mudah dibaca. Mode ini tidak mengubah aturan permainan.

## Menjalankan pengujian

```text
python -m unittest discover -s tests -v
```

Pada beberapa instalasi Windows, pengujian yang mengimpor `curses` membutuhkan
paket `windows-curses` dan terminal yang mendukung curses.

## Struktur project

```text
terminal-tetris/
├── start_game.py              # Entry point permainan
├── game.py                    # Loop utama dan alur semua screen
├── game_logic.py              # Aturan gerak, rotasi, baris, dan high score
├── config.py                  # Ukuran papan dan bentuk tetromino
├── board_ui.py                # Papan, border, panel, dan kotak teks
├── main_game_ui.py            # UI permainan utama dan panel informasi
├── title_screen_ui.py         # UI title screen dan demo balok
├── pause_screen_ui.py         # UI dan input pause screen
├── game_over_ui.py            # UI dan input game over screen
├── terminal_ui.py             # Pesan ukuran terminal
├── ui.py                      # Facade kompatibilitas modul UI
├── sound.py                   # Generator dan playback efek suara
├── requirements.txt           # Dependency Python project
├── high_score.txt             # Penyimpanan skor tertinggi
└── tests/                     # Pengujian project
```

## Troubleshooting

Jika muncul pesan ukuran terminal, perbesar terminal hingga minimal 108 kolom dan
27 baris.

Jika Windows menampilkan `ModuleNotFoundError: No module named 'curses'`, jalankan:

```text
python -m pip install windows-curses
```

Jika mixer audio tidak dapat diinisialisasi, game menggunakan fallback audio
Windows jika tersedia. Pastikan output speaker Windows aktif dan volume tidak mute.