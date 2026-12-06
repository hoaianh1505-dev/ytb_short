"""Procedural 100% copyright-free varied YouTube explainer SFX generator.

Generates 8 distinct broadcast-clean WAV sound effects in assets/sfx/:
  - hook_boom.wav    : Deep warm cinematic sub-impact for 0:00 hook
  - whoosh.wav       : Smooth airy swipe transition
  - pop_bubble.wav   : Playful 2D cartoon doodle pop
  - marker_swipe.wav : Crisp whiteboard marker / paper flick
  - spark_ding.wav   : Bright lightbulb / breakthrough ding
  - tick_click.wav   : Snappy mechanical clock/stat click
  - danger_drop.wav  : Dramatic low-end hit for Act 2 crisis
  - warm_chime.wav   : Gentle sparkling harmonic chime for payoff
"""

from __future__ import annotations

import array
import math
import random
import wave
from pathlib import Path

from .config import ASSETS_DIR

SFX_DIR = ASSETS_DIR / "sfx"
SAMPLE_RATE = 44100


def _write_wav(samples: list[float], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(x) for x in samples), default=1.0)
    scale = 0.88 / max(peak, 1e-6)
    pcm = array.array("h", (max(-32767, min(32767, int(x * scale * 32767))) for x in samples))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())
    return path


def _gen_boom(dur_s: float = 1.1, f_start: float = 115.0, f_end: float = 36.0) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    rng = random.Random(42)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = f_end + (f_start - f_end) * math.exp(-t * 8.0)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = (t / 0.012) if t < 0.012 else math.exp(-(t - 0.012) * 3.6)
        punch = rng.uniform(-1.0, 1.0) * 0.25 * math.exp(-t * 45.0)
        out[i] = env * (0.85 * math.sin(phase) + 0.15 * math.sin(2.0 * phase)) + punch
    return out


def _gen_whoosh(dur_s: float = 0.38) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(101)
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        env = math.sin(math.pi * norm) ** 1.6
        cutoff = 0.03 + 0.24 * math.sin(math.pi * norm)
        lp = lp + cutoff * (rng.uniform(-1.0, 1.0) - lp)
        out[i] = env * lp
    return out


def _gen_pop_bubble(dur_s: float = 0.16) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 280.0 + 620.0 * (norm ** 1.4)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(math.pi * norm) * math.exp(-t * 14.0)
        out[i] = env * math.sin(phase)
    return out


def _gen_marker_swipe(dur_s: float = 0.24) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(202)
    bp = 0.0
    prev = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        env = math.sin(math.pi * norm) ** 1.2
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - prev * 0.85
        prev = noise
        bp = bp + 0.35 * (hp - bp)
        out[i] = env * bp
    return out


def _gen_spark_ding(dur_s: float = 0.65) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        env = (t / 0.005) if t < 0.005 else math.exp(-(t - 0.005) * 6.5)
        out[i] = env * (0.65 * math.sin(2.0 * math.pi * 1318.5 * t) + 0.35 * math.sin(2.0 * math.pi * 2637.0 * t) * math.exp(-t * 9.0))
    return out


def _gen_tick_click(dur_s: float = 0.10) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 60.0)
        out[i] = env * (math.sin(2.0 * math.pi * 1850.0 * t) + 0.5 * math.sin(2.0 * math.pi * 3100.0 * t))
    return out


def _gen_warm_chime(dur_s: float = 1.6) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    notes = [(0.0, 698.46), (0.07, 880.00), (0.14, 1046.50), (0.22, 1567.98)]
    for start_s, freq in notes:
        s_idx = int(start_s * SAMPLE_RATE)
        for i in range(s_idx, n):
            t = (i - s_idx) / SAMPLE_RATE
            env = (t / 0.01) if t < 0.01 else math.exp(-(t - 0.01) * 2.8)
            val = 0.7 * math.sin(2.0 * math.pi * freq * t) + 0.3 * math.sin(4.0 * math.pi * freq * t) * math.exp(-t * 6.0)
            out[i] += 0.35 * env * val
    return out


def _gen_paper_flip(dur_s: float = 0.28) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(303)
    lp = 0.0
    prev = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        flutter = 0.65 + 0.35 * math.sin(2.0 * math.pi * 28.0 * t)
        env = (math.sin(math.pi * norm) ** 1.1) * flutter
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - 0.72 * prev
        prev = noise
        lp = lp + 0.42 * (hp - lp)
        out[i] = env * lp
    return out


def _gen_chalk_write(dur_s: float = 0.32) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(404)
    prev = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        stroke = math.sin(math.pi * ((norm * 2.0) % 1.0))
        env = math.sin(math.pi * norm) * (0.4 + 0.6 * stroke)
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - 0.92 * prev
        prev = noise
        out[i] = env * hp * (0.7 + 0.3 * math.sin(2.0 * math.pi * 2400.0 * t))
    return out


def _gen_camera_shutter(dur_s: float = 0.18) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(505)
    for i in range(n):
        t = i / SAMPLE_RATE
        c1 = math.exp(-t * 95.0)
        c2 = math.exp(-max(0.0, t - 0.065) * 110.0) if t >= 0.065 else 0.0
        click = (c1 + 0.8 * c2) * (rng.uniform(-1.0, 1.0) * 0.7 + 0.3 * math.sin(2.0 * math.pi * 2200.0 * t))
        out[i] = click
    return out


def _gen_typewriter_clack(dur_s: float = 0.26) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(606)
    hits = [0.0, 0.075, 0.155]
    for h in hits:
        s_idx = int(h * SAMPLE_RATE)
        for i in range(s_idx, min(n, s_idx + int(0.06 * SAMPLE_RATE))):
            t = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-t * 120.0)
            out[i] += env * (0.6 * rng.uniform(-1.0, 1.0) + 0.4 * math.sin(2.0 * math.pi * 1650.0 * t))
    return out


def _gen_boing_cartoon(dur_s: float = 0.42) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        wobble = 1.0 + 0.18 * math.sin(2.0 * math.pi * 16.0 * t)
        freq = (190.0 + 260.0 * (1.0 - math.exp(-t * 9.0))) * wobble
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = (t / 0.008) if t < 0.008 else math.exp(-(t - 0.008) * 5.5)
        out[i] = env * (0.75 * math.sin(phase) + 0.25 * math.sin(2.0 * phase))
    return out


def _gen_record_scratch(dur_s: float = 0.34) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 950.0 - 780.0 * (norm ** 0.7) + 180.0 * math.sin(2.0 * math.pi * 22.0 * t)
        phase += 2.0 * math.pi * max(80.0, freq) / SAMPLE_RATE
        env = math.sin(math.pi * norm) ** 0.8
        out[i] = env * (0.7 * math.sin(phase) + 0.3 * math.sin(3.0 * phase))
    return out


def _gen_cash_bling(dur_s: float = 0.55) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    notes = [(0.0, 1567.98), (0.06, 2093.00), (0.12, 2637.02)]
    for start_s, freq in notes:
        s_idx = int(start_s * SAMPLE_RATE)
        for i in range(s_idx, n):
            t = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-t * 9.5)
            out[i] += 0.45 * env * (math.sin(2.0 * math.pi * freq * t) + 0.35 * math.sin(4.0 * math.pi * freq * t))
    return out


def _gen_laser_zap(dur_s: float = 0.22) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 1900.0 * math.exp(-norm * 3.8) + 220.0
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(math.pi * norm) * math.exp(-t * 6.0)
        out[i] = env * math.sin(phase)
    return out


def _gen_drum_tension(dur_s: float = 0.55) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    for hit_t, amp in [(0.0, 0.75), (0.18, 1.0)]:
        s_idx = int(hit_t * SAMPLE_RATE)
        phase = 0.0
        for i in range(s_idx, n):
            t = (i - s_idx) / SAMPLE_RATE
            freq = 58.0 + 75.0 * math.exp(-t * 18.0)
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            env = math.exp(-t * 7.5)
            out[i] += amp * env * math.sin(phase)
    return out


def _gen_magic_glitter(dur_s: float = 0.75) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    notes = [(0.0, 1046.5), (0.05, 1318.5), (0.10, 1567.98), (0.15, 2093.0), (0.21, 2637.02)]
    for start_s, freq in notes:
        s_idx = int(start_s * SAMPLE_RATE)
        for i in range(s_idx, n):
            t = (i - s_idx) / SAMPLE_RATE
            env = (t / 0.006) if t < 0.006 else math.exp(-(t - 0.006) * 5.8)
            out[i] += 0.28 * env * math.sin(2.0 * math.pi * freq * t)
    return out


VARIED_TRANSITION_SFX = [
    "pop_bubble",
    "whoosh",
    "paper_flip",
    "marker_swipe",
    "tick_click",
    "spark_ding",
    "chalk_write",
    "camera_shutter",
    "typewriter_clack",
    "boing_cartoon",
    "laser_zap",
    "cash_bling",
    "ui_pop_soft",
    "whoosh_deep",
    "camera_zoom",
    "notification_ding",
    "page_turn_crisp",
    "sub_impact_soft",
    "sparkle_reveal",
    "rewind_zip",
    "pencil_sketch",
    "stamp_thud",
]


def _gen_ui_pop_soft(dur_s: float = 0.12) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 420.0 + 360.0 * (norm ** 1.1)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(math.pi * norm) * math.exp(-t * 18.0)
        out[i] = env * math.sin(phase)
    return out


def _gen_whoosh_deep(dur_s: float = 0.45) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(701)
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        env = math.sin(math.pi * norm) ** 1.8
        cutoff = 0.015 + 0.12 * math.sin(math.pi * norm)
        lp = lp + cutoff * (rng.uniform(-1.0, 1.0) - lp)
        sub = 0.35 * math.sin(2.0 * math.pi * (85.0 - 35.0 * norm) * t)
        out[i] = env * (lp * 1.4 + sub)
    return out


def _gen_camera_zoom(dur_s: float = 0.26) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 260.0 + 480.0 * norm
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(math.pi * norm) ** 1.3
        out[i] = env * (0.65 * math.sin(phase) + 0.25 * math.sin(2.0 * phase))
    return out


def _gen_notification_ding(dur_s: float = 0.48) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        env1 = (t / 0.005) if t < 0.005 else math.exp(-(t - 0.005) * 9.0)
        s1 = env1 * math.sin(2.0 * math.pi * 880.0 * t)
        s2 = 0.0
        if t >= 0.085:
            t2 = t - 0.085
            env2 = (t2 / 0.005) if t2 < 0.005 else math.exp(-(t2 - 0.005) * 7.0)
            s2 = env2 * math.sin(2.0 * math.pi * 1318.5 * t2)
        out[i] = 0.55 * s1 + 0.65 * s2
    return out


def _gen_page_turn_crisp(dur_s: float = 0.22) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(705)
    prev = 0.0
    lp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        env = (math.sin(math.pi * norm) ** 1.1) * (0.6 + 0.4 * math.sin(math.pi * norm * 3.0))
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - 0.78 * prev
        prev = noise
        lp = lp + 0.42 * (hp - lp)
        out[i] = env * lp
    return out


def _gen_sub_impact_soft(dur_s: float = 0.65) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 48.0 + 55.0 * math.exp(-t * 10.0)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = (t / 0.015) if t < 0.015 else math.exp(-(t - 0.015) * 5.2)
        out[i] = env * math.sin(phase)
    return out


def _gen_sparkle_reveal(dur_s: float = 0.58) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    freqs = [1046.5, 1318.5, 1568.0, 2093.0]
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for idx, f in enumerate(freqs):
            st = idx * 0.055
            if t >= st:
                dt = t - st
                env = min(1.0, dt / 0.008) * math.exp(-dt * 7.5)
                val += 0.32 * env * math.sin(2.0 * math.pi * f * dt)
        out[i] = val
    return out


def _gen_rewind_zip(dur_s: float = 0.30) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        freq = 320.0 + 1350.0 * (norm ** 1.6)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.sin(math.pi * norm)
        out[i] = env * (0.7 * math.sin(phase) + 0.3 * math.sin(2.0 * phase))
    return out


def _gen_pencil_sketch(dur_s: float = 0.34) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(709)
    prev = 0.0
    bp = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        norm = t / dur_s
        stroke = abs(math.sin(math.pi * norm * 4.0))
        env = math.sin(math.pi * norm) * (0.35 + 0.65 * stroke)
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - 0.86 * prev
        prev = noise
        bp = bp + 0.32 * (hp - bp)
        out[i] = env * bp
    return out


def _gen_stamp_thud(dur_s: float = 0.28) -> list[float]:
    n = int(dur_s * SAMPLE_RATE)
    out = [0.0] * n
    rng = random.Random(710)
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 58.0 + 95.0 * math.exp(-t * 25.0)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        thud = math.exp(-t * 14.0) * math.sin(phase)
        slap = rng.uniform(-1.0, 1.0) * 0.45 * math.exp(-t * 55.0)
        out[i] = thud + slap
    return out


def ensure_sfx_pack(out_dir: Path | None = None) -> dict[str, Path]:
    """Ensure all 28 exclusive 100% copyright-free procedural SFX files exist and return their paths."""
    target = out_dir or SFX_DIR
    files = {
        "hook_boom": target / "hook_boom.wav",
        "whoosh": target / "whoosh.wav",
        "pop_bubble": target / "pop_bubble.wav",
        "marker_swipe": target / "marker_swipe.wav",
        "spark_ding": target / "spark_ding.wav",
        "tick_click": target / "tick_click.wav",
        "danger_drop": target / "danger_drop.wav",
        "warm_chime": target / "warm_chime.wav",
        "paper_flip": target / "paper_flip.wav",
        "chalk_write": target / "chalk_write.wav",
        "camera_shutter": target / "camera_shutter.wav",
        "typewriter_clack": target / "typewriter_clack.wav",
        "boing_cartoon": target / "boing_cartoon.wav",
        "record_scratch": target / "record_scratch.wav",
        "cash_bling": target / "cash_bling.wav",
        "laser_zap": target / "laser_zap.wav",
        "drum_tension": target / "drum_tension.wav",
        "magic_glitter": target / "magic_glitter.wav",
        "ui_pop_soft": target / "ui_pop_soft.wav",
        "whoosh_deep": target / "whoosh_deep.wav",
        "camera_zoom": target / "camera_zoom.wav",
        "notification_ding": target / "notification_ding.wav",
        "page_turn_crisp": target / "page_turn_crisp.wav",
        "sub_impact_soft": target / "sub_impact_soft.wav",
        "sparkle_reveal": target / "sparkle_reveal.wav",
        "rewind_zip": target / "rewind_zip.wav",
        "pencil_sketch": target / "pencil_sketch.wav",
        "stamp_thud": target / "stamp_thud.wav",
    }
    generators = {
        "hook_boom": lambda: _gen_boom(1.0, 120.0, 38.0),
        "whoosh": lambda: _gen_whoosh(0.38),
        "pop_bubble": lambda: _gen_pop_bubble(0.16),
        "marker_swipe": lambda: _gen_marker_swipe(0.24),
        "spark_ding": lambda: _gen_spark_ding(0.65),
        "tick_click": lambda: _gen_tick_click(0.10),
        "danger_drop": lambda: _gen_boom(1.35, 95.0, 30.0),
        "warm_chime": lambda: _gen_warm_chime(1.6),
        "paper_flip": lambda: _gen_paper_flip(0.28),
        "chalk_write": lambda: _gen_chalk_write(0.32),
        "camera_shutter": lambda: _gen_camera_shutter(0.18),
        "typewriter_clack": lambda: _gen_typewriter_clack(0.26),
        "boing_cartoon": lambda: _gen_boing_cartoon(0.42),
        "record_scratch": lambda: _gen_record_scratch(0.34),
        "cash_bling": lambda: _gen_cash_bling(0.55),
        "laser_zap": lambda: _gen_laser_zap(0.22),
        "drum_tension": lambda: _gen_drum_tension(0.55),
        "magic_glitter": lambda: _gen_magic_glitter(0.75),
        "ui_pop_soft": lambda: _gen_ui_pop_soft(0.12),
        "whoosh_deep": lambda: _gen_whoosh_deep(0.45),
        "camera_zoom": lambda: _gen_camera_zoom(0.26),
        "notification_ding": lambda: _gen_notification_ding(0.48),
        "page_turn_crisp": lambda: _gen_page_turn_crisp(0.22),
        "sub_impact_soft": lambda: _gen_sub_impact_soft(0.65),
        "sparkle_reveal": lambda: _gen_sparkle_reveal(0.58),
        "rewind_zip": lambda: _gen_rewind_zip(0.30),
        "pencil_sketch": lambda: _gen_pencil_sketch(0.34),
        "stamp_thud": lambda: _gen_stamp_thud(0.28),
    }
    for name, path in files.items():
        if not path.exists():
            _write_wav(generators[name](), path)
    # Auto-discover any additional real SFX (.wav / .mp3) downloaded into assets/sfx/
    if target.exists():
        for extra in sorted(target.iterdir()):
            if extra.is_file() and not extra.name.startswith("_tmp_") and extra.suffix.lower() in {".wav", ".mp3"}:
                files.setdefault(extra.stem.lower(), extra)
    return files


if __name__ == "__main__":
    pack = ensure_sfx_pack()
    for name, path in pack.items():
        print(f"SFX ready: {name} -> {path}")
