"""Play Clipper Tools PC speaker tones through an available host audio device."""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave

from .numeric import NUMERIC_TYPES


def play_tone(frequency, seconds, audible):
    if not seconds:
        return
    started = time.monotonic()
    if audible and 21 <= frequency <= 20000:
        try:
            if os.name == "nt" and frequency >= 37:
                import winsound
                winsound.Beep(frequency, max(1, round(seconds * 1000)))
                return
            player = shutil.which("afplay" if sys.platform == "darwin" else "aplay")
            if player:
                # A square wave, like the gated output of a PC speaker timer.
                period = max(2, round(44100 / frequency))
                rate = period * frequency
                cycle = bytes([144]) * (period // 2) + bytes([112]) * (period - period // 2)
                block = cycle * max(1, 8192 // period)
                with tempfile.TemporaryDirectory() as work:
                    path = os.path.join(work, "tone.wav")
                    with wave.open(path, "wb") as stream:
                        stream.setparams((1, 1, rate, 0, "NONE", "not compressed"))
                        remaining = round(seconds * rate)
                        while remaining:
                            count = min(remaining, len(block))
                            stream.writeframesraw(block[:count])
                            remaining -= count
                    if subprocess.run([player, path], stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL).returncode == 0:
                        return
        except (OSError, RuntimeError):
            pass
    time.sleep(max(0, seconds - (time.monotonic() - started)))


def sound(audible, frequency=None, duration=None, timer=False):
    if isinstance(frequency, str):
        data = frequency.encode("cp437")
        tones = struct.iter_unpack("<HH", data[:len(data) // 4 * 4])
        timer = duration
    elif type(frequency) in NUMERIC_TYPES and type(duration) in NUMERIC_TYPES:
        tones = [(int(frequency) & 65535, int(duration) & 65535)]
    else:
        return ""
    for pitch, ticks in tones:
        play_tone(pitch, ticks / (18.2 if timer is True else 100), audible)
    return ""
