"""
Generate 5 high-quality, 100% copyright-free US Storytime Shorts BGM tracks (65s each, 192kbps MP3)
saved directly to d:\\YTB_SHORT\\assets\\bgm\\:
  1. us_mystery_pizzicato.mp3   — Sneaky @RicksClips3000 storytelling pluck + Rhodes + woodblock
  2. us_dark_twist_thriller.mp3 — Creepy red-door suspense music-box + pulsing sub-bass + strings
  3. us_clever_heist_groove.mp3 — Bouncy genius-loophole / money-twist jazzy groove + snaps
  4. us_lofi_midnight_story.mp3 — Warm late-night Rhodes chords + mellow sub + subtle vinyl
  5. us_epic_escalation_pulse.mp3 — Driving 122 BPM synth arpeggio + punchy beat for fast-cut Shorts
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
import numpy as np

SR = 44100
DUR = 65.0
OUT_DIR = Path(r"d:\YTB_SHORT\assets\bgm")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_tone(buf: np.ndarray, start_s: float, dur_s: float, freq: float, amp: float, timbre: str = "rhodes"):
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    i1 = min(len(buf), i0 + n)
    n = i1 - i0
    t = np.arange(n, dtype=np.float32) / SR

    if timbre == "pizz":
        sig = (
            1.0 * np.sin(2 * np.pi * freq * t)
            + 0.45 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 14)
            + 0.20 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 22)
        )
        env = np.minimum(1.0, t / 0.006) * np.exp(-t * 7.5)
    elif timbre == "musicbox":
        sig = (
            1.0 * np.sin(2 * np.pi * freq * t)
            + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 6)
            + 0.18 * np.sin(2 * np.pi * freq * 4.02 * t) * np.exp(-t * 12)
        )
        env = np.minimum(1.0, t / 0.004) * np.exp(-t * 3.8)
    elif timbre == "sub":
        sig = np.sin(2 * np.pi * freq * t) + 0.18 * np.sin(2 * np.pi * freq * 2 * t)
        env = np.minimum(1.0, t / 0.02) * np.exp(-t * 2.2)
    elif timbre == "pad":
        sig = (
            0.5 * np.sin(2 * np.pi * freq * t)
            + 0.3 * np.sin(2 * np.pi * (freq * 1.004) * t)
            + 0.2 * np.sin(2 * np.pi * (freq * 2.0) * t)
        )
        attack = np.minimum(1.0, t / 0.35)
        release = np.minimum(1.0, np.maximum(0.0, (dur_s - t) / 0.4))
        env = attack * release
    elif timbre == "arp":
        sig = (
            0.7 * np.sin(2 * np.pi * freq * t)
            + 0.3 * np.tanh(1.6 * np.sin(2 * np.pi * freq * 2 * t))
        )
        env = np.minimum(1.0, t / 0.005) * np.exp(-t * 10.0)
    else:  # warm rhodes electric piano
        sig = (
            1.0 * np.sin(2 * np.pi * freq * t)
            + 0.28 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 5.0)
            + 0.12 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 12.0)
        )
        env = np.minimum(1.0, t / 0.012) * np.exp(-t * 2.4)

    buf[i0:i1] += (sig * env * amp).astype(np.float32)


def add_perc(buf: np.ndarray, start_s: float, kind: str, amp: float = 0.25, rng: np.random.Generator | None = None):
    rng = rng or np.random.default_rng(1)
    i0 = int(start_s * SR)
    dur_s = 0.18 if kind == "kick" else 0.09
    n = int(dur_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    i1 = min(len(buf), i0 + n)
    n = i1 - i0
    t = np.arange(n, dtype=np.float32) / SR

    if kind == "kick":
        f = 135.0 * np.exp(-t * 26.0) + 46.0
        phase = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(phase) * np.exp(-t * 15.0)
    elif kind == "wood":
        sig = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 48.0) + 0.4 * np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 60.0)
    elif kind == "snap":
        noise = rng.standard_normal(n).astype(np.float32)
        sig = noise * np.exp(-t * 42.0) * 0.7 + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 55.0) * 0.3
    else:  # soft hihat
        noise = rng.standard_normal(n).astype(np.float32)
        sig = (noise - np.roll(noise, 1)) * 0.5 * np.exp(-t * 65.0)

    buf[i0:i1] += (sig * amp).astype(np.float32)


def save_stereo_mp3(mono: np.ndarray, filename: str):
    # Subtle stereo width via tiny Haas delay (11ms) + soft-clip normalization
    delay = int(0.011 * SR)
    L = mono.copy()
    R = np.roll(mono, delay) * 0.96
    stereo = np.stack([L, R], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-6
    stereo = np.tanh((stereo / peak) * 1.15) * 0.88

    # Gentle fade-in (0.4s) & fade-out (2.0s)
    fi = int(0.4 * SR)
    fo = int(2.0 * SR)
    stereo[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    stereo[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)
    wav_path = OUT_DIR / (Path(filename).stem + ".tmp.wav")
    mp3_path = OUT_DIR / filename

    import wave
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-b:a", "192k", str(mp3_path)],
        check=True,
    )
    wav_path.unlink(missing_ok=True)
    print(f"  [BGM] Created: {mp3_path.name}")


def gen_mystery_pizzicato():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 106.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(10)
    # Dm - Bb - Gm - A7 progression
    chords = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]
    bass = [38, 34, 31, 33]
    mel = [62, 65, 69, 65, 67, 65, 64, 61]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos in (0, 3, 6):
            add_tone(buf, t, 0.35, midi_to_hz(bass[bar]), 0.32, "pizz")
        if pos in (2, 6):
            for n in chords[bar]:
                add_tone(buf, t, 0.42, midi_to_hz(n), 0.11, "rhodes")
        if pos in (0, 2, 4, 5, 7) and (s // 32) >= 0:
            add_tone(buf, t, 0.25, midi_to_hz(mel[(s + bar) % len(mel)]), 0.12, "pizz")
        if pos % 2 == 0:
            add_perc(buf, t, "wood", 0.14 if pos % 4 == 0 else 0.08, rng)
        if pos == 0:
            add_tone(buf, t, beat * 4.0, midi_to_hz(chords[bar][0] + 12), 0.06, "pad")
    save_stereo_mp3(buf, "us_mystery_pizzicato.mp3")


def gen_dark_twist_thriller():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 96.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(20)
    # Cm - Ab - Fm - G7
    roots = [36, 32, 29, 31]
    arp = [[60, 63, 67, 72], [56, 60, 63, 68], [53, 56, 60, 65], [55, 59, 62, 67]]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos in (0, 4):
            add_tone(buf, t, beat * 2.0, midi_to_hz(roots[bar]), 0.36, "sub")
            add_perc(buf, t, "kick", 0.24, rng)
        if pos == 1:
            add_perc(buf, t, "kick", 0.13, rng)  # heartbeat double thump!
        add_tone(buf, t, 0.65, midi_to_hz(arp[bar][pos % 4] + (12 if pos >= 4 else 0)), 0.13, "musicbox")
        if pos == 0:
            for n in arp[bar][:3]:
                add_tone(buf, t, beat * 4.0, midi_to_hz(n - 12), 0.055, "pad")
    save_stereo_mp3(buf, "us_dark_twist_thriller.mp3")


def gen_clever_heist_groove():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 116.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(30)
    # Am7 - Fmaj7 - Dm7 - E7
    chords = [[57, 60, 64, 67], [53, 57, 60, 64], [50, 53, 57, 60], [52, 56, 59, 62]]
    walk = [45, 48, 50, 52, 41, 45, 48, 50, 38, 41, 45, 48, 40, 44, 47, 50]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos % 2 == 0:
            add_tone(buf, t, 0.35, midi_to_hz(walk[(bar * 4 + pos // 2) % len(walk)]), 0.34, "pizz")
        if pos in (0, 3, 6):
            for n in chords[bar]:
                add_tone(buf, t, 0.30, midi_to_hz(n), 0.095, "rhodes")
        if pos in (2, 6):
            add_perc(buf, t, "snap", 0.22, rng)
        add_perc(buf, t, "hat", 0.10 if pos % 2 == 0 else 0.06, rng)
        if pos == 0:
            add_perc(buf, t, "kick", 0.26, rng)
    save_stereo_mp3(buf, "us_clever_heist_groove.mp3")


def gen_lofi_midnight_story():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 88.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(40)
    # Fm9 - DbMaj7 - Bbm7 - C7
    chords = [[53, 56, 60, 63, 67], [49, 53, 56, 60], [46, 49, 53, 56], [48, 52, 55, 58]]
    roots = [41, 37, 34, 36]
    steps = int(DUR / (beat / 2))
    for s in range(steps):
        t = s * (beat / 2)
        bar = (s // 8) % 4
        pos = s % 8
        if pos == 0:
            add_tone(buf, t, beat * 3.8, midi_to_hz(roots[bar]), 0.30, "sub")
            for idx, n in enumerate(chords[bar]):
                add_tone(buf, t + idx * 0.025, beat * 3.6, midi_to_hz(n), 0.085, "rhodes")
        if pos in (0, 5):
            add_perc(buf, t, "kick", 0.24, rng)
        if pos in (2, 6):
            add_perc(buf, t, "wood", 0.14, rng)
        add_perc(buf, t, "hat", 0.06, rng)
    # Subtle warm vinyl dust
    buf += (rng.standard_normal(len(buf)).astype(np.float32) * 0.004)
    save_stereo_mp3(buf, "us_lofi_midnight_story.mp3")


def gen_epic_escalation_pulse():
    buf = np.zeros(int(DUR * SR), dtype=np.float32)
    bpm = 122.0
    beat = 60.0 / bpm
    rng = np.random.default_rng(50)
    # Em - C - G - D driving arpeggio!
    roots = [40, 36, 43, 38]
    arps = [[52, 55, 59, 64], [48, 52, 55, 60], [55, 59, 62, 67], [50, 54, 57, 62]]
    steps = int(DUR / (beat / 4))
    for s in range(steps):
        t = s * (beat / 4)
        bar = (s // 16) % 4
        pos = s % 16
        add_tone(buf, t, 0.16, midi_to_hz(arps[bar][pos % 4]), 0.13, "arp")
        if pos % 4 == 0:
            add_tone(buf, t, 0.35, midi_to_hz(roots[bar]), 0.28, "sub")
            add_perc(buf, t, "kick", 0.28, rng)
        if pos in (4, 12):
            add_perc(buf, t, "snap", 0.22, rng)
        if pos % 2 == 1:
            add_perc(buf, t, "hat", 0.09, rng)
        if pos == 0:
            add_tone(buf, t, beat * 4.0, midi_to_hz(arps[bar][0] + 12), 0.06, "pad")
    save_stereo_mp3(buf, "us_epic_escalation_pulse.mp3")


if __name__ == "__main__":
    print("Generating 5 copyright-free US Storytime BGM tracks...")
    gen_mystery_pizzicato()
    gen_dark_twist_thriller()
    gen_clever_heist_groove()
    gen_lofi_midnight_story()
    gen_epic_escalation_pulse()
    print("ALL 5 BGM TRACKS READY IN:", OUT_DIR)
