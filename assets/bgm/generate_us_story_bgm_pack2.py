"""
Generate 5 MORE diverse copyright-free US Storytime BGM tracks (Pack 2 -> 10 total tracks in assets/bgm/):
  6. us_detective_noir_jazz.mp3     — 92 BPM, G minor (Investigation / Mystery)
  7. us_funny_chaos_bounce.mp3      — 128 BPM, C major (Comedy / Absurd Twist)
  8. us_sci_fi_glitch_mystery.mp3   — 112 BPM, F# minor (Time-Loop / Weird Rule / Matrix Glitch)
  9. us_heartbeat_countdown.mp3     — 132 BPM, D minor (Countdown / High-Stakes Tension)
 10. us_emotional_piano_reveal.mp3  — 78 BPM, Bb major (Emotional / Wholesome Plot Twist)
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from generate_us_story_bgm import DUR, SR, add_perc, add_tone, midi_to_hz, save_stereo_mp3  # noqa: E402


def gen_detective_noir_jazz():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 92.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(60)
    # Gm7 - Cm7 - Eb7 - D7
    chords = [[55, 58, 62, 65], [48, 51, 55, 58], [51, 55, 58, 61], [50, 54, 57, 60]]
    walk = [43, 46, 48, 50, 36, 39, 41, 43, 39, 43, 46, 48, 38, 42, 45, 48]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos % 2 == 0:
            add_tone(buf, t, 0.45, midi_to_hz(walk[(bar * 4 + pos // 2) % len(walk)]), 0.34, "pizz")
        if pos in (0, 5):
            for n in chords[bar]:
                add_tone(buf, t, 0.75, midi_to_hz(n), 0.085, "rhodes")
        if pos in (2, 6):
            add_perc(buf, t, "hat", 0.14, rng)
        if pos == 0:
            add_perc(buf, t, "kick", 0.18, rng)
    save_stereo_mp3(buf, "us_detective_noir_jazz.mp3")


def gen_funny_chaos_bounce():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 128.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(70)
    # C - G - Am - F playful comedy bounce!
    chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    bass = [48, 43, 45, 41]
    mel = [72, 74, 76, 72, 79, 76, 74, 72]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos in (0, 3, 4, 6):
            add_tone(buf, t, 0.22, midi_to_hz(bass[bar] + (7 if pos == 3 else 0)), 0.30, "pizz")
        if pos in (2, 6):
            for n in chords[bar]:
                add_tone(buf, t, 0.20, midi_to_hz(n), 0.10, "pizz")
            add_perc(buf, t, "snap", 0.22, rng)
        if pos in (0, 1, 3, 5, 7):
            add_tone(buf, t, 0.18, midi_to_hz(mel[(s + bar) % len(mel)]), 0.12, "musicbox")
        if pos in (0, 4):
            add_perc(buf, t, "kick", 0.24, rng)
    save_stereo_mp3(buf, "us_funny_chaos_bounce.mp3")


def gen_scifi_glitch_mystery():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 112.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(80)
    # F#m - D - A - C#7
    roots = [42, 38, 45, 37]
    arps = [[54, 57, 61, 66], [50, 54, 57, 62], [57, 61, 64, 69], [49, 53, 56, 61]]
    steps = int(DUR / (beat / 4))
    for s in range(steps):
        t = s * (beat / 4)
        bar = (s // 16) % 4
        pos = s % 16
        if pos % 2 == 0:
            add_tone(buf, t, 0.22, midi_to_hz(arps[bar][(pos // 2) % 4] + (12 if pos >= 8 else 0)), 0.11, "musicbox")
        if pos in (0, 6, 10):
            add_tone(buf, t, 0.35, midi_to_hz(roots[bar]), 0.30, "sub")
        if pos in (0, 8):
            add_perc(buf, t, "kick", 0.24, rng)
        if pos in (4, 12):
            add_perc(buf, t, "wood", 0.14, rng)
        if pos == 0:
            add_tone(buf, t, beat * 4.0, midi_to_hz(arps[bar][0]), 0.065, "pad")
    save_stereo_mp3(buf, "us_sci_fi_glitch_mystery.mp3")


def gen_heartbeat_countdown():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 132.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(90)
    # Dm - Dm - Bb - A intense ticking countdown!
    roots = [38, 38, 34, 33]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        # Crisp clock tick every half-beat
        add_perc(buf, t, "wood", 0.16 if pos % 2 == 0 else 0.09, rng)
        if pos in (0, 1, 4):
            add_perc(buf, t, "kick", 0.28 if pos != 1 else 0.16, rng)
        if pos in (0, 4):
            add_tone(buf, t, 0.40, midi_to_hz(roots[bar]), 0.32, "sub")
        if pos in (2, 6):
            add_tone(buf, t, 0.18, midi_to_hz(roots[bar] + 19), 0.14, "arp")
        if pos == 0:
            add_tone(buf, t, beat * 4.0, midi_to_hz(roots[bar] + 12), 0.06, "pad")
    save_stereo_mp3(buf, "us_heartbeat_countdown.mp3")


def gen_emotional_piano_reveal():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 78.0
    beat = 60.0 / bpm
    # Bb - F - Gm - Eb heartwarming / bittersweet reveal
    chords = [[58, 62, 65, 70], [53, 57, 60, 65], [55, 58, 62, 67], [51, 55, 58, 63]]
    roots = [46, 41, 43, 39]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos == 0:
            add_tone(buf, t, beat * 4.0, midi_to_hz(roots[bar]), 0.28, "sub")
            for n in chords[bar][:3]:
                add_tone(buf, t, beat * 4.0, midi_to_hz(n - 12), 0.055, "pad")
        add_tone(buf, t, 0.95, midi_to_hz(chords[bar][pos % 4]), 0.13, "rhodes")
    save_stereo_mp3(buf, "us_emotional_piano_reveal.mp3")


if __name__ == "__main__":
    print("Generating Pack 2 (5 more US Storytime BGM tracks)...")
    gen_detective_noir_jazz()
    gen_funny_chaos_bounce()
    gen_scifi_glitch_mystery()
    gen_heartbeat_countdown()
    gen_emotional_piano_reveal()
    print("PACK 2 COMPLETE!")
