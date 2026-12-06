"""
Studio v8.0 Lossless Guarded Silence Tightener (ported from @caesarscales kit)
Trims ONLY true dead silence (< -58 dB) with 90 ms protective guards on BOTH sides of every word
so word tails, breaths, and soft consonants (-58..-45 dB) are NEVER clipped!

Usage:
  python -m ytb_flow.tighten_voice input.mp3 output_tight.wav [--keep 0.10]
"""

from __future__ import annotations

import argparse
import io
import subprocess
import wave
import numpy as np


def tighten_audio(src: str, dst: str, speed: float = 1.0, keep_sec: float = 0.10) -> tuple[float, float]:
    sr = 48000
    thr_db = -58.0
    guard_s = 0.09
    win_s = 0.01

    af = f"atempo={speed}" if abs(speed - 1.0) > 1e-3 else "anull"
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", src, "-af", af, "-ac", "1", "-ar", str(sr), "-sample_fmt", "s16", "-f", "wav", "-"],
        capture_output=True,
        check=True,
    ).stdout

    with wave.open(io.BytesIO(raw), "rb") as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    n = int(win_s * sr)
    frames = len(pcm) // n
    rms = np.sqrt(np.mean(pcm[: frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    loud = 20.0 * np.log10(rms) > thr_db
    g = int(guard_s / win_s)
    keep_mask = np.convolve(loud.astype(int), np.ones(2 * g + 1, dtype=int), mode="same") > 0

    chunks = []
    i = 0
    while i < frames:
        j = i
        while j < frames and keep_mask[j] == keep_mask[i]:
            j += 1
        seg = pcm[i * n : j * n]
        if not keep_mask[i] and 0 < i and j < frames:
            k = min(len(seg), int(keep_sec * sr))
            h = k // 2
            seg = np.concatenate([seg[:h], seg[len(seg) - (k - h) :]])
        chunks.append(seg)
        i = j

    out_pcm = np.concatenate(chunks + [pcm[frames * n :]])
    out_s16 = np.clip(out_pcm * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(dst, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(out_s16.tobytes())

    return len(pcm) / sr, len(out_pcm) / sr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--keep", type=float, default=0.10)
    args = ap.parse_args()
    d0, d1 = tighten_audio(args.src, args.dst, speed=args.speed, keep_sec=args.keep)
    print(f"[TIGHTEN] {d0:.2f}s -> {d1:.2f}s (speed={args.speed}x, min_gap={args.keep}s)")


if __name__ == "__main__":
    main()
