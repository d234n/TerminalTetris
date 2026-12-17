"""Efek suara sintetis di Windows."""

from __future__ import annotations

import atexit
import io
import math
import os
from pathlib import Path
import sys
import tempfile
import wave

try:
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame
except ImportError:  # pragma: no cover - fallback jika dependency belum tersedia
    pygame = None

import struct

if sys.platform == "win32":
    import winsound
else:  # pragma: no cover - fallback untuk sistem non-Windows
    winsound = None


_SOUNDS = {
    "soft_drop": ((560, 34),),
    "hard_drop": (
        (920, 28),
        (800, 28),
        (700, 28),
        (600, 28),
        (520, 28),
        (440, 28),
        (360, 40),
        (280, 90),
    ),
    
    "line_clear": ((720, 55), (900, 55), (1120, 80)),
    "pause": ((520, 100),),
    "resume": ((620, 70), (860, 90)),
    "toggle_color": ((900, 70),),
    "toggle_dots": ((620, 55), (780, 75)),
    "title": ((720, 85), (980, 100)),
    "game_over": ((440, 130), (330, 190)),
    "quit": ((440, 120),),
}

_SAMPLE_RATE = 44100
_VOLUME = 0.48
_SOUND_VOLUMES = {
    "soft_drop": 0.62,
    "pause": 0.60,
    "resume": 0.60,
    "toggle_color": 0.60,
    "toggle_dots": 0.60,
    "game_over": 0.60,
    "quit": 0.60,
}

#-----------------------------------------------------------------------------

def _make_wave(sequence, volume):
    """Buat WAV PCM mono dari rangkaian (frekuensi, durasi_ms)."""
    samples = []

    for frequency, duration_ms in sequence:

        sample_count = int(_SAMPLE_RATE * duration_ms / 1000)

        for index in range(sample_count):
            envelope = min(1.0, index / 160) * min(1.0, (sample_count - index) / 320)
            value = int(
                32767
                * volume
                * envelope
                * math.sin(2 * math.pi * frequency * index / _SAMPLE_RATE)
            )

            samples.append(struct.pack("<h", value))

        samples.extend([b"\x00\x00"] * int(_SAMPLE_RATE * 0.018))

    output = io.BytesIO()
    with wave.open(output, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(_SAMPLE_RATE)
        wav_file.writeframes(b"".join(samples))
    return output.getvalue()


_SOUND_DATA = {
    name: _make_wave(sequence, _SOUND_VOLUMES.get(name, _VOLUME))
    for name, sequence in _SOUNDS.items()
}

_SOUND_DIRECTORY = tempfile.TemporaryDirectory(prefix="terminal_tetris_sounds_")
_SOUND_FILES = {}

for sound_name, sound_data in _SOUND_DATA.items():

    sound_path = Path(_SOUND_DIRECTORY.name) / f"{sound_name}.wav"
    sound_path.write_bytes(sound_data)
    _SOUND_FILES[sound_name] = str(sound_path)

_PYGAME_READY = False
_PYGAME_SOUNDS = {}

if pygame is not None:
    try:
        pygame.mixer.pre_init(_SAMPLE_RATE, -16, 1, 256)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(32)
        _PYGAME_SOUNDS = {
            name: pygame.mixer.Sound(path)
            for name, path in _SOUND_FILES.items()
        }
        _PYGAME_READY = True
    except pygame.error:
        _PYGAME_SOUNDS = {}
        try:
            pygame.mixer.quit()
        except pygame.error:
            pass

#-----------------------------------------------------------------------------

def _cleanup_sounds():

    if _PYGAME_READY:
        pygame.mixer.stop()
        pygame.mixer.quit()
    if winsound is not None:
        winsound.PlaySound(None, 0)
    _SOUND_DIRECTORY.cleanup()


atexit.register(_cleanup_sounds)

#-----------------------------------------------------------------------------

def _play_sound_file(sound_path):

    if winsound is None:
        return
    try:
        winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (OSError, RuntimeError):
        pass

#-----------------------------------------------------------------------------

def play_sound(name):
    """Mulai efek suara sintetis tanpa memblokir loop permainan."""
    sound_path = _SOUND_FILES.get(name)
    if sound_path is None:
        return
    if _PYGAME_READY:
        channel = pygame.mixer.find_channel()
        if channel is not None:
            channel.play(_PYGAME_SOUNDS[name])
        return
    if winsound is None:
        return
    _play_sound_file(sound_path)

#-----------------------------------------------------------------------------