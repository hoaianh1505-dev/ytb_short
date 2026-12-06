"""Exclusive 100% original royalty-free 3-Act Storytime BGM composer (zero copyright risk).

Generates warm, musical multi-layered instrumental tracks tailored for US 3D Storytime Shorts:
  1. storytime_full_arc_90s.mp3  — 3-Act dynamic score (0-32s Playful Curiosity -> 32-62s Suspense/Danger -> 62-90s Warm Emotional Piano)
  2. storytime_playful_loop.mp3  — Lighthearted curious plucked marimba + warm pad loop (48s)
  3. storytime_emotional_loop.mp3 — Heartwarming felt-piano + soft strings swell loop (48s)
"""

from __future__ import annotations

import array
import math
import subprocess
import wave
from pathlib import Path

from .config import BGM_DIR

SAMPLE_RATE = 44100


def _midi_to_hz(midi_note: int) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def _add_note(
    buf: list[float],
    start_s: float,
    dur_s: float,
    freq: float,
    amp: float,
    timbre: str = "piano",
) -> None:
    """Synthesize a warm musical note with harmonics and natural ADSR envelope into buf."""
    start_idx = max(0, int(start_s * SAMPLE_RATE))
    n_samples = int(dur_s * SAMPLE_RATE)
    end_idx = min(len(buf), start_idx + n_samples)
    if end_idx <= start_idx:
        return

    two_pi_f = 2.0 * math.pi * freq

    if timbre == "marimba":
        attack = 0.008
        decay = max(0.08, dur_s * 0.45)
        for i in range(start_idx, end_idx):
            t = (i - start_idx) / SAMPLE_RATE
            env = (t / attack) if t < attack else math.exp(-(t - attack) / decay)
            val = (
                math.sin(two_pi_f * t)
                + 0.25 * math.sin(4.0 * two_pi_f * t) * math.exp(-t * 18.0)
            )
            buf[i] += amp * env * val
    elif timbre == "piano":
        attack = 0.015
        decay = max(0.25, dur_s * 0.65)
        for i in range(start_idx, end_idx):
            t = (i - start_idx) / SAMPLE_RATE
            env = (t / attack) if t < attack else math.exp(-(t - attack) / decay)
            # Warm felt-piano harmonic spectrum
            val = (
                0.70 * math.sin(two_pi_f * t)
                + 0.22 * math.sin(2.0 * two_pi_f * t) * math.exp(-t * 2.2)
                + 0.08 * math.sin(3.0 * two_pi_f * t) * math.exp(-t * 4.5)
            )
            buf[i] += amp * env * val
    elif timbre == "pad":
        attack = min(0.8, dur_s * 0.3)
        release = min(0.9, dur_s * 0.35)
        for i in range(start_idx, end_idx):
            t = (i - start_idx) / SAMPLE_RATE
            if t < attack:
                env = t / attack
            elif t > dur_s - release:
                env = max(0.0, (dur_s - t) / release)
            else:
                env = 1.0
            # Gentle detuned warm string pad
            val = (
                0.55 * math.sin(two_pi_f * t)
                + 0.25 * math.sin(two_pi_f * 1.003 * t)
                + 0.20 * math.sin(2.0 * two_pi_f * 0.998 * t)
            )
            buf[i] += amp * env * val
    elif timbre == "pulse_bass":
        attack = 0.012
        decay = max(0.12, dur_s * 0.4)
        for i in range(start_idx, end_idx):
            t = (i - start_idx) / SAMPLE_RATE
            env = (t / attack) if t < attack else math.exp(-(t - attack) / decay)
            val = 0.8 * math.sin(two_pi_f * t) + 0.2 * math.sin(2.0 * two_pi_f * t)
            buf[i] += amp * env * val
    elif timbre == "tick":
        for i in range(start_idx, end_idx):
            t = (i - start_idx) / SAMPLE_RATE
            env = math.exp(-t * 65.0)
            val = math.sin(two_pi_f * t) + 0.5 * math.sin(1.47 * two_pi_f * t)
            buf[i] += amp * env * val


def _render_to_mp3(buf: list[float], mp3_path: Path) -> Path:
    """Normalize buffer, add gentle stereo warmth via FFmpeg, and write 192kbps MP3."""
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(x) for x in buf), default=1.0)
    scale = 0.85 / max(peak, 1e-6)

    pcm = array.array("h", (max(-32767, min(32767, int(x * scale * 32767))) for x in buf))
    tmp_wav = mp3_path.with_suffix(".tmp.wav")
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())

    # Convert mono synth to lush stereo with subtle warm reverb/echo & gentle high-cut
    af = (
        "aformat=channel_layouts=stereo,"
        "aecho=0.8:0.75:45|90:0.25|0.15,"
        "lowpass=f=6500,"
        "loudnorm=I=-16:TP=-1.5:LRA=8"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_wav),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(mp3_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return mp3_path


def _compose_playful_section(buf: list[float], start_offset: float, bars: int, bpm: float = 112.0) -> None:
    """Act 1: Quirky, playful storytelling marimba + pizzicato bass (C major / A minor bounce)."""
    beat = 60.0 / bpm
    # 4-bar progression: Cmaj7 - Am7 - Fmaj7 - G6
    chords = [
        [60, 64, 67, 71],
        [57, 60, 64, 67],
        [53, 57, 60, 64],
        [55, 59, 62, 64],
    ]
    basses = [48, 45, 41, 43]
    melody_pattern = [0, 2, 1, 3, 2, 1, 3, 2]

    for bar in range(bars):
        t0 = start_offset + bar * 4 * beat
        ch = chords[bar % 4]
        bass = basses[bar % 4]

        # Soft warm background pad on bar start
        _add_note(buf, t0, 4 * beat, _midi_to_hz(ch[0] - 12), 0.10, "pad")
        _add_note(buf, t0, 4 * beat, _midi_to_hz(ch[2] - 12), 0.08, "pad")

        # Bouncy plucked bass on beats 1 and 3
        _add_note(buf, t0, beat * 0.9, _midi_to_hz(bass), 0.24, "pulse_bass")
        _add_note(buf, t0 + 2 * beat, beat * 0.9, _midi_to_hz(bass + 7), 0.18, "pulse_bass")

        # Playful marimba arpeggio (eighth notes)
        for step in range(8):
            note_midi = ch[melody_pattern[step] % len(ch)] + (12 if step in (3, 7) else 0)
            vel = 0.22 if step % 2 == 0 else 0.15
            _add_note(buf, t0 + step * (beat / 2), beat * 0.55, _midi_to_hz(note_midi), vel, "marimba")


def _compose_suspense_section(buf: list[float], start_offset: float, bars: int, bpm: float = 112.0) -> None:
    """Act 2: Iconic 'danger / mystery' shift — pulsing low D minor bass, ticking clock, sparse tense piano."""
    beat = 60.0 / bpm
    # Dark cinematic progression: Dm - Bb - Gm - A7sus4
    roots = [38, 34, 31, 33]
    high_chords = [
        [62, 65, 69],
        [62, 65, 70],
        [62, 67, 70],
        [61, 64, 69],
    ]

    for bar in range(bars):
        t0 = start_offset + bar * 4 * beat
        root = roots[bar % 4]
        ch = high_chords[bar % 4]

        # Tense dark drone pad
        _add_note(buf, t0, 4 * beat, _midi_to_hz(root + 12), 0.14, "pad")
        _add_note(buf, t0, 4 * beat, _midi_to_hz(root + 19), 0.10, "pad")

        # Heartbeat pulsing bass + subtle clock tick on every beat
        for b in range(4):
            _add_note(buf, t0 + b * beat, beat * 0.6, _midi_to_hz(root), 0.28, "pulse_bass")
            _add_note(buf, t0 + b * beat + beat * 0.5, beat * 0.35, _midi_to_hz(root), 0.16, "pulse_bass")
            _add_note(buf, t0 + b * beat, 0.08, 1950.0 if b % 2 == 0 else 1550.0, 0.08, "tick")

        # Sparse dramatic high piano motif
        _add_note(buf, t0, beat * 1.6, _midi_to_hz(ch[2] + 12), 0.19, "piano")
        _add_note(buf, t0 + 2.5 * beat, beat * 1.4, _midi_to_hz(ch[1] + 12), 0.16, "piano")


def _compose_emotional_section(buf: list[float], start_offset: float, bars: int, bpm: float = 112.0) -> None:
    """Act 3: Heartwarming emotional payoff — lush felt-piano arpeggios + warm swelling string pads (F major)."""
    beat = 60.0 / bpm
    # Classic heartwarming progression: Fmaj7 - C/E - Dm7 - Bbmaj7
    chords = [
        [53, 57, 60, 64],
        [52, 55, 60, 64],
        [50, 53, 57, 60],
        [46, 53, 57, 62],
    ]
    top_melody = [
        (0.0, 72, 1.5),
        (1.5, 74, 1.0),
        (2.5, 76, 1.5),
    ]

    for bar in range(bars):
        t0 = start_offset + bar * 4 * beat
        ch = chords[bar % 4]

        # Warm emotional string pad swell
        for n in ch[:3]:
            _add_note(buf, t0, 4.2 * beat, _midi_to_hz(n), 0.11, "pad")

        # Rolling felt-piano chords
        for idx, n in enumerate(ch):
            _add_note(buf, t0 + idx * 0.12, 3.6 * beat, _midi_to_hz(n), 0.18, "piano")
        _add_note(buf, t0 + 2 * beat, 2.2 * beat, _midi_to_hz(ch[1] + 12), 0.14, "piano")
        _add_note(buf, t0 + 3 * beat, 1.4 * beat, _midi_to_hz(ch[2] + 12), 0.13, "piano")

        # Gentle singing top melody on every second bar
        if bar % 2 == 0:
            for offset_b, midi_n, dur_b in top_melody:
                _add_note(buf, t0 + offset_b * beat, dur_b * beat, _midi_to_hz(midi_n), 0.18, "piano")


def generate_exclusive_bgm_pack(out_dir: Path | None = None) -> list[Path]:
    """Generate all 3 exclusive copyright-free Storytime BGM tracks into assets/bgm/."""
    target = out_dir or BGM_DIR
    target.mkdir(parents=True, exist_ok=True)
    bpm = 112.0
    bar_sec = 4.0 * (60.0 / bpm)  # ~2.143s per bar

    # 1. Signature 90-second 3-Act Arc (15 bars playful -> 14 bars suspense -> 13 bars emotional = ~90s)
    total_bars = 42
    arc_buf = [0.0] * int((total_bars * bar_sec + 2.0) * SAMPLE_RATE)
    _compose_playful_section(arc_buf, 0.0, bars=15, bpm=bpm)
    _compose_suspense_section(arc_buf, 15 * bar_sec, bars=14, bpm=bpm)
    _compose_emotional_section(arc_buf, 29 * bar_sec, bars=13, bpm=bpm)
    p1 = _render_to_mp3(arc_buf, target / "storytime_full_arc_90s.mp3")

    # 2. Playful Curiosity Loop (~34s)
    play_buf = [0.0] * int((16 * bar_sec + 1.0) * SAMPLE_RATE)
    _compose_playful_section(play_buf, 0.0, bars=16, bpm=bpm)
    p2 = _render_to_mp3(play_buf, target / "storytime_playful_loop.mp3")

    # 3. Emotional Warm Piano Loop (~34s)
    emo_buf = [0.0] * int((16 * bar_sec + 1.0) * SAMPLE_RATE)
    _compose_emotional_section(emo_buf, 0.0, bars=16, bpm=bpm)
    p3 = _render_to_mp3(emo_buf, target / "storytime_emotional_loop.mp3")

    return [p1, p2, p3]


def compose_dynamic_bgm_for_project(
    total_dur: float,
    suspense_start_s: float | None,
    emotional_start_s: float | None,
    out_mp3: Path,
) -> Path:
    """Compose a custom 100% copyright-free 3-act BGM whose mood shifts match the EXACT scene timestamps."""
    bpm = 112.0
    bar_sec = 4.0 * (60.0 / bpm)  # ~2.143s per bar
    total_bars = max(4, math.ceil((total_dur + 2.0) / bar_sec))

    s_bar = (
        max(1, min(total_bars - 2, round(suspense_start_s / bar_sec)))
        if suspense_start_s is not None and suspense_start_s > 0
        else max(1, int(total_bars * 0.38))
    )
    e_bar = (
        max(s_bar + 1, min(total_bars - 1, round(emotional_start_s / bar_sec)))
        if emotional_start_s is not None and emotional_start_s > 0
        else max(s_bar + 1, int(total_bars * 0.72))
    )

    play_bars = s_bar
    susp_bars = max(0, e_bar - s_bar)
    emo_bars = max(1, total_bars - e_bar)

    buf = [0.0] * int((total_bars * bar_sec + 2.0) * SAMPLE_RATE)
    if play_bars > 0:
        _compose_playful_section(buf, 0.0, bars=play_bars, bpm=bpm)
    if susp_bars > 0:
        _compose_suspense_section(buf, play_bars * bar_sec, bars=susp_bars, bpm=bpm)
    if emo_bars > 0:
        _compose_emotional_section(buf, (play_bars + susp_bars) * bar_sec, bars=emo_bars, bpm=bpm)

    return _render_to_mp3(buf, out_mp3)


# =============================================================================
# 100% ORIGINAL ROYALTY-FREE @don_gian1505 BGM COMPOSER (NumPy Studio Synth)
# =============================================================================

def _render_numpy_stereo_mp3(left, right, mp3_path: Path, eq_voice_pocket: bool = True) -> Path:
    """Master stereo float arrays to warm, voice-friendly 192kbps MP3 via FFmpeg."""
    import numpy as np

    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6))
    scale = 0.88 / peak
    interleaved = np.empty(left.size * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(left * scale * 32767.0, -32767, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(right * scale * 32767.0, -32767, 32767).astype(np.int16)

    tmp_wav = mp3_path.with_suffix(".tmp.wav")
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(interleaved.tobytes())

    # Gentle stereo glue, subtle warm echo, voice-clarity dip at 2.2kHz, -15 LUFS
    af_parts = [
        "aecho=0.82:0.72:55|110:0.22|0.12",
        "lowpass=f=9500",
        "highpass=f=38",
    ]
    if eq_voice_pocket:
        af_parts.append("equalizer=f=2200:t=q:w=1.2:g=-2.5")
    af_parts.append("loudnorm=I=-15:TP=-1.5:LRA=7")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_wav),
            "-af",
            ",".join(af_parts),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(mp3_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return mp3_path


def _karplus_pluck(freq: float, dur_s: float, brightness: float = 0.48, rng_seed: int = 0):
    """Karplus-Strong plucked string synthesis (authentic đàn tranh / guzheng timbre)."""
    import numpy as np

    n = max(16, int(dur_s * SAMPLE_RATE))
    period = max(2, int(round(SAMPLE_RATE / max(freq, 40.0))))
    rng = np.random.default_rng(rng_seed)
    buf = rng.uniform(-1.0, 1.0, period).astype(np.float64)
    # Soften initial pick transient
    buf = 0.65 * buf + 0.35 * np.roll(buf, 1)
    out = np.zeros(n, dtype=np.float64)
    decay = 0.9945 if freq < 450 else 0.992
    a = brightness
    b = 1.0 - brightness
    idx = 0
    for i in range(n):
        nxt = (idx + 1) % period
        val = buf[idx]
        out[i] = val
        buf[idx] = decay * (a * val + b * buf[nxt])
        idx = nxt
    # Smooth 4ms attack + tail fade
    att = min(n, int(0.004 * SAMPLE_RATE))
    if att > 1:
        out[:att] *= np.linspace(0.0, 1.0, att)
    rel = min(n, int(0.04 * SAMPLE_RATE))
    if rel > 1:
        out[-rel:] *= np.linspace(1.0, 0.0, rel)
    return out


def _synth_kick(dur_s: float = 0.24):
    import numpy as np

    n = int(dur_s * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    freq = 46.0 + 115.0 * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    env = np.minimum(1.0, t / 0.003) * np.exp(-t * 13.5)
    click = np.exp(-t * 95.0) * 0.22 * np.sin(2.0 * np.pi * 1100.0 * t)
    return np.tanh((np.sin(phase) * env + click) * 1.35)


def _synth_clap_or_hat(dur_s: float, mode: str = "hat", seed: int = 1):
    import numpy as np

    n = int(dur_s * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    rng = np.random.default_rng(seed)
    noise = rng.uniform(-1.0, 1.0, n)
    # Simple high-pass difference for crisp top-end
    hp = noise - np.concatenate(([0.0], noise[:-1])) * 0.88
    if mode == "hat":
        env = np.exp(-t * 48.0)
        return hp * env * 0.45
    # Snappy modern rim/clap
    env = (
        np.exp(-t * 24.0)
        + 0.6 * np.exp(-np.maximum(0.0, t - 0.011) * 30.0) * (t >= 0.011)
    )
    body = np.sin(2.0 * np.pi * 230.0 * t) * np.exp(-t * 32.0) * 0.35
    return (hp * env * 0.55 + body) * np.minimum(1.0, t / 0.002)


def _mix_stereo(left, right, start_s: float, mono_sig, amp: float, pan: float = 0.0) -> None:
    """Mix mono signal into stereo buffers with constant-power pan (-1..+1)."""
    s0 = int(start_s * SAMPLE_RATE)
    if s0 >= left.size:
        return
    s1 = min(left.size, s0 + mono_sig.size)
    if s1 <= s0:
        return
    seg = mono_sig[: s1 - s0] * amp
    angle = (pan + 1.0) * (math.pi / 4.0)
    left[s0:s1] += seg * math.cos(angle)
    right[s0:s1] += seg * math.sin(angle)


def generate_don_gian_pentatonic_remix(out_path: Path | None = None) -> Path:
    """100% Original Vietnamese Pentatonic Chill-Remix BGM (zero copyright risk, similar vibe to lynhansauremix).

    Key: A minor pentatonic (A, C, D, E, G) | Tempo: 124 BPM | 64 bars (~123.8s seamless loop).
    Features: Karplus-Strong plucked Đàn Tranh lead, warm offbeat remix bass, soft 4-on-the-floor kick,
    crisp shaker/hi-hat groove, and airy pentatonic flute counter-melody.
    """
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_pentatonic_remix.mp3")
    bpm = 124.0
    beat = 60.0 / bpm
    bar_sec = 4.0 * beat
    total_bars = 64  # ~123.87s
    total_samples = int((total_bars * bar_sec + 1.5) * SAMPLE_RATE)
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    kick = _synth_kick(0.24)
    clap = _synth_clap_or_hat(0.16, "clap", seed=11)
    hat_c = _synth_clap_or_hat(0.06, "hat", seed=22)
    hat_o = _synth_clap_or_hat(0.13, "hat", seed=33)

    # Original 4-bar Vietnamese folk-electronic progression: Am - F - C - G
    bass_roots = [45, 41, 48, 43]  # A2, F2, C3, G2
    pad_chords = [
        [57, 60, 64],  # Am
        [53, 57, 60],  # F
        [60, 64, 67],  # C
        [55, 59, 62],  # G
    ]

    # 100% original catchy pentatonic motifs (A4=69, C5=72, D5=74, E5=76, G5=79, A5=81)
    motif_a = [
        # (step_16th, midi_note, dur_beats)
        (0, 76, 0.75), (3, 79, 0.5), (6, 81, 0.75), (8, 79, 0.5), (10, 76, 0.5), (12, 74, 0.75), (14, 72, 0.5),
    ]
    motif_b = [
        (0, 72, 0.75), (3, 74, 0.5), (6, 76, 0.75), (8, 74, 0.5), (10, 72, 0.5), (12, 69, 1.0),
    ]
    motif_c = [
        (0, 76, 0.5), (2, 79, 0.5), (4, 81, 0.75), (7, 84, 0.5), (10, 81, 0.5), (12, 79, 0.75), (14, 76, 0.5),
    ]
    motif_d = [
        (0, 74, 0.75), (3, 76, 0.5), (6, 79, 0.75), (8, 76, 0.5), (10, 74, 0.5), (12, 72, 0.5), (14, 69, 0.75),
    ]
    motifs = [motif_a, motif_b, motif_c, motif_d]

    # Cache plucked notes for instant synthesis
    pluck_cache: dict[tuple[int, int], np.ndarray] = {}

    def get_pluck(midi_n: int, dur_b: float) -> np.ndarray:
        key = (midi_n, int(round(dur_b * 100)))
        if key not in pluck_cache:
            pluck_cache[key] = _karplus_pluck(_midi_to_hz(midi_n), dur_b * beat * 1.35, brightness=0.46, rng_seed=midi_n)
        return pluck_cache[key]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        section = (bar // 8) % 4  # 0: intro/chill, 1: full bounce, 2: flute+hook, 3: energetic breakdown/drop
        c_idx = bar % 4
        root = bass_roots[c_idx]
        chord = pad_chords[c_idx]

        # 1. Warm sidechained-feel background pad
        pad_n = int(bar_sec * SAMPLE_RATE)
        pt = np.arange(pad_n, dtype=np.float64) / SAMPLE_RATE
        # Subtle 1/4-note pumping envelope (classic chill-remix bounce)
        pump = 0.68 + 0.32 * (0.5 - 0.5 * np.cos(2.0 * np.pi * pt / beat))
        pad_env = np.minimum(1.0, pt / 0.12) * np.minimum(1.0, (bar_sec - pt) / 0.15) * pump
        pad_sig = np.zeros(pad_n, dtype=np.float64)
        for m in chord:
            f = _midi_to_hz(m)
            pad_sig += 0.34 * np.sin(2.0 * np.pi * f * pt) + 0.12 * np.sin(2.0 * np.pi * f * 1.003 * pt)
        _mix_stereo(left, right, t0, pad_sig * pad_env, 0.16, pan=0.0)

        # 2. Four-on-the-floor soft kick + offbeat Vinahouse/chill-house bass
        for b in range(4):
            bt = t0 + b * beat
            if section != 0 or bar >= 4:
                _mix_stereo(left, right, bt, kick, 0.42 if section in (1, 3) else 0.34, pan=0.0)
            # Snappy clap on beats 2 & 4
            if b in (1, 3) and section >= 1:
                _mix_stereo(left, right, bt, clap, 0.24, pan=0.08 if b == 1 else -0.08)
            # Crisp offbeat hi-hats
            _mix_stereo(left, right, bt + beat * 0.5, hat_o if b == 3 else hat_c, 0.16 if section >= 1 else 0.10, pan=-0.22 if b % 2 == 0 else 0.22)
            # Bouncy offbeat bass (classic Vietnamese remix bounce!)
            bass_t = bt + beat * 0.5
            bn = int(beat * 0.48 * SAMPLE_RATE)
            bt_arr = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
            bf = _midi_to_hz(root - 12 if (section == 3 and b == 0) else root)
            b_env = np.minimum(1.0, bt_arr / 0.008) * np.exp(-bt_arr * 8.5)
            b_sig = (0.78 * np.sin(2.0 * np.pi * bf * bt_arr) + 0.22 * np.sin(4.0 * np.pi * bf * bt_arr)) * b_env
            _mix_stereo(left, right, bass_t, b_sig, 0.34 if section >= 1 else 0.24, pan=0.0)

        # 3. Plucked Đàn Tranh pentatonic melody
        motif = motifs[c_idx]
        for step16, midi_n, dur_b in motif:
            note_t = t0 + step16 * (beat / 4.0)
            # Octave lift on section 2 & 3 for dynamic energy
            n_val = midi_n + (12 if (section == 2 and step16 in (6, 8)) else 0)
            sig = get_pluck(n_val, dur_b)
            pan = -0.25 if (step16 % 4 == 0) else 0.25
            _mix_stereo(left, right, note_t, sig, 0.30 if section >= 1 else 0.24, pan=pan)

        # 4. Soft airy bamboo flute counter-melody in section 2
        if section == 2:
            flute_note = chord[2] + 12
            fn = int(beat * 2.5 * SAMPLE_RATE)
            ft = np.arange(fn, dtype=np.float64) / SAMPLE_RATE
            vib = 1.0 + 0.004 * np.sin(2.0 * np.pi * 5.2 * ft)
            ff = _midi_to_hz(flute_note)
            f_env = np.minimum(1.0, ft / 0.18) * np.exp(-ft * 1.1)
            f_sig = (0.8 * np.sin(2.0 * np.pi * ff * vib * ft) + 0.2 * np.sin(4.0 * np.pi * ff * ft)) * f_env
            _mix_stereo(left, right, t0 + beat * 0.5, f_sig, 0.12, pan=0.35 if c_idx % 2 == 0 else -0.35)

    return _render_numpy_stereo_mp3(left, right, target, eq_voice_pocket=True)


def generate_don_gian_lofi_explainer(out_path: Path | None = None) -> Path:
    """100% Original Modern Lo-Fi / Tech Explainer Groove (108 BPM, 48 bars ~106s, zero copyright risk)."""
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_lofi_explainer.mp3")
    bpm = 108.0
    beat = 60.0 / bpm
    bar_sec = 4.0 * beat
    total_bars = 48
    total_samples = int((total_bars * bar_sec + 1.5) * SAMPLE_RATE)
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    kick = _synth_kick(0.22)
    snare = _synth_clap_or_hat(0.14, "clap", seed=77)
    hat = _synth_clap_or_hat(0.05, "hat", seed=88)

    # Warm jazzy explainer progression: Fmaj7 - Em7 - Dm7 - Cmaj7
    chords = [
        [53, 57, 60, 64],
        [52, 55, 59, 62],
        [50, 53, 57, 60],
        [48, 52, 55, 59],
    ]
    roots = [41, 40, 38, 36]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        c_idx = bar % 4
        ch = chords[c_idx]
        root = roots[c_idx]

        # Warm Rhodes electric piano chord
        rn = int(bar_sec * SAMPLE_RATE)
        rt = np.arange(rn, dtype=np.float64) / SAMPLE_RATE
        r_env = np.minimum(1.0, rt / 0.025) * np.exp(-rt * 0.75)
        r_sig = np.zeros(rn, dtype=np.float64)
        for m in ch:
            f = _midi_to_hz(m)
            r_sig += 0.25 * np.sin(2.0 * np.pi * f * rt) + 0.08 * np.sin(4.0 * np.pi * f * rt) * np.exp(-rt * 4.0)
        _mix_stereo(left, right, t0, r_sig * r_env, 0.24, pan=-0.12 if c_idx % 2 == 0 else 0.12)

        # Chill lo-fi beat
        _mix_stereo(left, right, t0, kick, 0.36, pan=0.0)
        _mix_stereo(left, right, t0 + beat * 2.5, kick, 0.28, pan=0.0)
        _mix_stereo(left, right, t0 + beat * 1.0, snare, 0.20, pan=0.06)
        _mix_stereo(left, right, t0 + beat * 3.0, snare, 0.22, pan=-0.06)
        for s in range(8):
            swing = 0.03 * beat if s % 2 == 1 else 0.0
            _mix_stereo(left, right, t0 + s * (beat * 0.5) + swing, hat, 0.10 if s % 2 == 0 else 0.07, pan=0.18)

        # Smooth round bass
        bn = int(beat * 1.8 * SAMPLE_RATE)
        bt = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
        bf = _midi_to_hz(root)
        b_sig = np.sin(2.0 * np.pi * bf * bt) * np.minimum(1.0, bt / 0.015) * np.exp(-bt * 1.6)
        _mix_stereo(left, right, t0, b_sig, 0.30, pan=0.0)
        _mix_stereo(left, right, t0 + beat * 2.5, b_sig[: int(beat * 1.2 * SAMPLE_RATE)], 0.24, pan=0.0)

        # Playful kalimba/marimba accent notes
        if bar >= 4:
            for step, n_idx in [(0, 3), (3, 2), (5, 1), (7, 3)]:
                kn = int(beat * 0.65 * SAMPLE_RATE)
                kt = np.arange(kn, dtype=np.float64) / SAMPLE_RATE
                kf = _midi_to_hz(ch[n_idx] + 12)
                k_sig = (np.sin(2.0 * np.pi * kf * kt) + 0.18 * np.sin(6.0 * np.pi * kf * kt) * np.exp(-kt * 25.0)) * np.exp(-kt * 6.5)
                _mix_stereo(left, right, t0 + step * (beat * 0.5), k_sig, 0.18, pan=0.28 if step % 2 == 0 else -0.28)

    return _render_numpy_stereo_mp3(left, right, target, eq_voice_pocket=True)


def generate_don_gian_epic_discovery(out_path: Path | None = None) -> Path:
    """100% Original Upbeat Discovery / Curious History Groove (118 BPM, 64 bars ~130s, zero copyright risk).

    Key: D minor / F major (Dm7 - Bbmaj7 - Fmaj7 - C) | Crisp plucked acoustic/kalimba hook,
    warm rolling synth arpeggio, punchy modern soft kick & rimshot groove, and airy cinematic strings.
    """
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_epic_discovery.mp3")
    bpm = 118.0
    beat = 60.0 / bpm
    bar_sec = 4.0 * beat
    total_bars = 64  # ~130.17s
    total_samples = int((total_bars * bar_sec + 1.5) * SAMPLE_RATE)
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    kick = _synth_kick(0.23)
    rim = _synth_clap_or_hat(0.13, "clap", seed=141)
    hat_c = _synth_clap_or_hat(0.055, "hat", seed=152)
    hat_o = _synth_clap_or_hat(0.12, "hat", seed=163)

    # Uplifting curiosity progression: Dm7 - Bbmaj7 - Fmaj7 - C
    roots = [38, 34, 41, 36]  # D2, Bb1, F2, C2
    chords = [
        [50, 53, 57, 60],  # Dm7
        [46, 50, 53, 57],  # Bbmaj7
        [53, 57, 60, 64],  # Fmaj7
        [48, 52, 55, 60],  # C
    ]
    # Catchy 4-bar original hook (D5=74, E5=76, F5=77, G5=79, A5=81, C6=84)
    hooks = [
        [(0, 74, 0.75), (3, 77, 0.5), (6, 81, 0.75), (8, 79, 0.5), (10, 77, 0.5), (12, 76, 0.75)],
        [(0, 74, 0.75), (3, 77, 0.5), (6, 79, 0.75), (10, 77, 0.5), (12, 74, 1.0)],
        [(0, 77, 0.5), (2, 79, 0.5), (4, 81, 0.75), (7, 84, 0.5), (10, 81, 0.5), (12, 79, 0.75)],
        [(0, 76, 0.75), (3, 79, 0.5), (6, 77, 0.75), (10, 76, 0.5), (12, 72, 1.0)],
    ]

    pluck_cache: dict[tuple[int, int], np.ndarray] = {}

    def get_pluck(midi_n: int, dur_b: float) -> np.ndarray:
        key = (midi_n, int(round(dur_b * 100)))
        if key not in pluck_cache:
            pluck_cache[key] = _karplus_pluck(
                _midi_to_hz(midi_n), dur_b * beat * 1.4, brightness=0.52, rng_seed=midi_n + 200
            )
        return pluck_cache[key]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        section = (bar // 8) % 4  # 0: curious intro, 1: full groove, 2: soaring strings, 3: energetic drive
        c_idx = bar % 4
        root = roots[c_idx]
        ch = chords[c_idx]

        # 1. Warm airy string pad (swells in sections 2 & 3)
        pn = int(bar_sec * SAMPLE_RATE)
        pt = np.arange(pn, dtype=np.float64) / SAMPLE_RATE
        pump = 0.72 + 0.28 * (0.5 - 0.5 * np.cos(2.0 * np.pi * pt / beat))
        p_env = np.minimum(1.0, pt / 0.16) * np.minimum(1.0, (bar_sec - pt) / 0.18) * pump
        p_sig = np.zeros(pn, dtype=np.float64)
        for m in ch:
            f = _midi_to_hz(m + (12 if section == 2 else 0))
            p_sig += 0.28 * np.sin(2.0 * np.pi * f * pt) + 0.10 * np.sin(2.0 * np.pi * f * 1.0025 * pt)
        _mix_stereo(left, right, t0, p_sig * p_env, 0.18 if section >= 2 else 0.13, pan=0.0)

        # 2. Modern documentary groove (punchy soft kick + crisp rimshot + 16th shaker/hat)
        for b in range(4):
            bt = t0 + b * beat
            if section >= 1 or bar >= 4:
                _mix_stereo(left, right, bt, kick, 0.38 if section in (1, 3) else 0.30, pan=0.0)
            if b in (1, 3) and section >= 1:
                _mix_stereo(left, right, bt, rim, 0.22, pan=0.10 if b == 1 else -0.10)
            _mix_stereo(left, right, bt + beat * 0.5, hat_o if b == 3 else hat_c, 0.14 if section >= 1 else 0.08, pan=-0.20 if b % 2 == 0 else 0.20)
            if section == 3:
                _mix_stereo(left, right, bt + beat * 0.25, hat_c, 0.06, pan=0.25)
                _mix_stereo(left, right, bt + beat * 0.75, hat_c, 0.07, pan=-0.25)

        # 3. Rolling warm sub-bass (syncopated documentary bounce)
        for b_off, dur_b, oct_up in [(0.0, 1.3, False), (1.5, 0.9, False), (2.5, 1.2, True)]:
            bn = int(beat * dur_b * SAMPLE_RATE)
            bt_arr = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
            bf = _midi_to_hz(root + (12 if oct_up else 0))
            b_env = np.minimum(1.0, bt_arr / 0.01) * np.exp(-bt_arr * 2.8)
            b_sig = (0.80 * np.sin(2.0 * np.pi * bf * bt_arr) + 0.20 * np.sin(4.0 * np.pi * bf * bt_arr)) * b_env
            _mix_stereo(left, right, t0 + b_off * beat, b_sig, 0.30 if section >= 1 else 0.22, pan=0.0)

        # 4. Crisp 8th-note curiosity arpeggio (gentle marimba/synth pulse)
        arp_order = [0, 1, 2, 3, 2, 1, 3, 2]
        for step in range(8):
            an = int(beat * 0.45 * SAMPLE_RATE)
            at = np.arange(an, dtype=np.float64) / SAMPLE_RATE
            af = _midi_to_hz(ch[arp_order[step]] + 12)
            a_sig = (np.sin(2.0 * np.pi * af * at) + 0.16 * np.sin(4.0 * np.pi * af * at) * np.exp(-at * 18.0)) * np.exp(-at * 8.0)
            _mix_stereo(left, right, t0 + step * (beat * 0.5), a_sig, 0.12 if section >= 1 else 0.15, pan=-0.32 if step % 2 == 0 else 0.32)

        # 5. Plucked lead melody hook
        for step16, midi_n, dur_b in hooks[c_idx]:
            note_t = t0 + step16 * (beat / 4.0)
            sig = get_pluck(midi_n, dur_b)
            pan = 0.22 if (step16 % 4 == 0) else -0.22
            _mix_stereo(left, right, note_t, sig, 0.28 if section >= 1 else 0.22, pan=pan)

    return _render_numpy_stereo_mp3(left, right, target, eq_voice_pocket=True)


def _synth_snap_or_wood(dur_s: float = 0.09, mode: str = "snap", seed: int = 9):
    import numpy as np

    n = int(dur_s * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    rng = np.random.default_rng(seed)
    if mode == "wood":
        # Crisp playful woodblock / rim click for 2D doodle storytelling
        env = np.exp(-t * 48.0)
        return (0.72 * np.sin(2.0 * np.pi * 820.0 * t) + 0.28 * np.sin(2.0 * np.pi * 1680.0 * t)) * env
    # Crisp finger snap (double-transient bandpassed click)
    noise = rng.uniform(-1.0, 1.0, n)
    hp = noise - np.concatenate(([0.0], noise[:-1])) * 0.82
    env = np.exp(-t * 55.0) + 0.55 * np.exp(-np.maximum(0.0, t - 0.008) * 65.0) * (t >= 0.008)
    tone = np.sin(2.0 * np.pi * 1950.0 * t) * np.exp(-t * 75.0) * 0.35
    return (hp * env * 0.55 + tone) * np.minimum(1.0, t / 0.0015)


def generate_don_gian_doodle_story(out_path: Path | None = None) -> Path:
    """100% Original Playful 2D Doodle Explainer BGM (114 BPM, 60 bars ~126s, zero copyright risk).

    Tailored specifically for Vietnamese 2D Doodle educational channels (@don_gian1505, whiteboard/stick-figure
    explainers): bright ukulele/pizzicato bounce, witty marimba melody, warm walking bass, crisp finger snaps
    and woodblock groove — super engaging, witty, never fatiguing under 8-10 min narration.
    """
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_doodle_story.mp3")
    bpm = 114.0
    beat = 60.0 / bpm
    bar_sec = 4.0 * beat
    total_bars = 60  # ~126.3s
    total_samples = int((total_bars * bar_sec + 1.5) * SAMPLE_RATE)
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    soft_kick = _synth_kick(0.16)
    snap = _synth_snap_or_wood(0.08, "snap", seed=301)
    wood_hi = _synth_snap_or_wood(0.07, "wood", seed=302)
    shaker = _synth_clap_or_hat(0.045, "hat", seed=303)

    # Bright, clever storytelling progression: C - G - Am - F (with playful C - E7 - Am - G turnaround)
    prog_a = [
        (48, [60, 64, 67]),  # C
        (43, [59, 62, 67]),  # G
        (45, [60, 64, 69]),  # Am
        (41, [60, 65, 69]),  # F
    ]
    prog_b = [
        (48, [60, 64, 67]),  # C
        (40, [59, 64, 68]),  # E7-ish witty lift
        (45, [60, 64, 69]),  # Am
        (43, [59, 62, 67]),  # G
    ]

    # Witty, staccato 2D doodle marimba motifs (C5=72, D5=74, E5=76, F5=77, G5=79, A5=81)
    melodies = [
        [(0, 76, 0.45), (2, 79, 0.45), (4, 76, 0.45), (6, 72, 0.6), (8, 74, 0.45), (10, 76, 0.45), (12, 79, 0.75)],
        [(0, 74, 0.45), (2, 76, 0.45), (4, 79, 0.6), (7, 76, 0.45), (10, 74, 0.45), (12, 71, 0.75)],
        [(0, 72, 0.45), (2, 76, 0.45), (4, 81, 0.6), (7, 79, 0.45), (10, 76, 0.45), (12, 72, 0.75)],
        [(0, 77, 0.45), (2, 76, 0.45), (4, 74, 0.45), (6, 72, 0.45), (8, 74, 0.6), (12, 76, 0.75)],
    ]

    pluck_cache: dict[tuple[int, int], np.ndarray] = {}

    def get_uke(midi_n: int, dur_b: float) -> np.ndarray:
        key = (midi_n, int(round(dur_b * 100)))
        if key not in pluck_cache:
            pluck_cache[key] = _karplus_pluck(
                _midi_to_hz(midi_n), dur_b * beat * 1.15, brightness=0.58, rng_seed=midi_n + 400
            )
        return pluck_cache[key]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        section = (bar // 8) % 3  # 0: light & curious, 1: full playful bounce, 2: witty glockenspiel lift
        prog = prog_b if (bar // 4) % 2 == 1 else prog_a
        c_idx = bar % 4
        root, ch = prog[c_idx]

        # 1. Playful ukulele / pizzicato offbeat strums (classic doodle explainer charm!)
        for strum_b, vel in [(0.0, 0.22), (1.0, 0.16), (1.5, 0.14), (2.5, 0.18), (3.0, 0.16)]:
            st = t0 + strum_b * beat
            for idx_n, m in enumerate(ch):
                sig = get_uke(m, 0.45)
                _mix_stereo(left, right, st + idx_n * 0.012, sig, vel, pan=-0.26 if c_idx % 2 == 0 else 0.26)

        # 2. Warm bouncy pizzicato walking bass (beats 1, 2.5, 3, 4)
        bass_steps = [(0.0, root), (1.5, root + 7), (2.0, root + 12), (3.0, root + 7)]
        for b_off, bm in bass_steps:
            bn = int(beat * 0.65 * SAMPLE_RATE)
            bt = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
            bf = _midi_to_hz(bm)
            b_sig = (0.82 * np.sin(2.0 * np.pi * bf * bt) + 0.18 * np.sin(4.0 * np.pi * bf * bt)) * np.minimum(1.0, bt / 0.008) * np.exp(-bt * 6.5)
            _mix_stereo(left, right, t0 + b_off * beat, b_sig, 0.28, pan=0.0)

        # 3. Light, crisp storytelling percussion (soft kick + finger snaps on 2 & 4 + woodblock)
        _mix_stereo(left, right, t0, soft_kick, 0.24, pan=0.0)
        _mix_stereo(left, right, t0 + beat * 2.0, soft_kick, 0.20, pan=0.0)
        _mix_stereo(left, right, t0 + beat * 1.0, snap, 0.26, pan=0.14)
        _mix_stereo(left, right, t0 + beat * 3.0, snap, 0.28, pan=-0.14)
        if section >= 1:
            _mix_stereo(left, right, t0 + beat * 1.5, wood_hi, 0.15, pan=-0.30)
            _mix_stereo(left, right, t0 + beat * 3.5, wood_hi, 0.13, pan=0.30)
            for s in range(8):
                _mix_stereo(left, right, t0 + s * (beat * 0.5), shaker, 0.07 if s % 2 == 0 else 0.045, pan=0.22 if s % 2 == 0 else -0.22)

        # 4. Witty marimba melody + sparkling glockenspiel accent in section 2
        for step16, midi_n, dur_b in melodies[c_idx]:
            nt = t0 + step16 * (beat / 4.0)
            mn = int(dur_b * beat * SAMPLE_RATE)
            mt = np.arange(mn, dtype=np.float64) / SAMPLE_RATE
            mf = _midi_to_hz(midi_n)
            m_sig = (
                np.sin(2.0 * np.pi * mf * mt)
                + 0.22 * np.sin(8.0 * np.pi * mf * mt) * np.exp(-mt * 24.0)
            ) * np.minimum(1.0, mt / 0.005) * np.exp(-mt * 7.2)
            _mix_stereo(left, right, nt, m_sig, 0.26 if section >= 1 else 0.20, pan=0.24 if (step16 % 4 == 0) else -0.24)
            if section == 2 and step16 in (0, 4, 12):
                gf = _midi_to_hz(midi_n + 12)
                g_sig = np.sin(2.0 * np.pi * gf * mt) * np.exp(-mt * 9.5)
                _mix_stereo(left, right, nt, g_sig, 0.10, pan=-0.35 if step16 == 4 else 0.35)

    return _render_numpy_stereo_mp3(left, right, target, eq_voice_pocket=True)


def _apply_stereo_ping_pong_delay(left, right, delay_s: float = 0.459, feedback: float = 0.46, wet: float = 0.42):
    """Apply lush stereo ping-pong delay (L -> R -> L) for deep cosmic spaciousness."""
    import numpy as np

    d = max(1, int(delay_s * SAMPLE_RATE))
    out_l = left.copy()
    out_r = right.copy()
    tap_l = left.copy()
    tap_r = right.copy()
    gain = wet
    for _ in range(5):
        if gain < 0.02:
            break
        # Cross-feed L <-> R with gentle high-frequency damping (simple 1-pole smoothing)
        new_l = np.zeros_like(tap_l)
        new_r = np.zeros_like(tap_r)
        if d < tap_l.size:
            damped_r = 0.65 * tap_r[:-d] + 0.35 * np.roll(tap_r[:-d], 1)
            damped_l = 0.65 * tap_l[:-d] + 0.35 * np.roll(tap_l[:-d], 1)
            new_l[d:] = damped_r
            new_r[d:] = damped_l
        out_l += new_l * gain
        out_r += new_r * gain
        tap_l, tap_r = new_l, new_r
        gain *= feedback
    return out_l, out_r


def generate_don_gian_cosmic_mystery(out_path: Path | None = None) -> Path:
    """100% Original Spacious Cosmic / Mystery Documentary BGM (98 BPM, 56 bars ~137s, zero copyright risk).

    Deep, atmospheric, hypnotic space-mystery soundtrack inspired by top science/history explainers:
    Cm9 -> Abmaj7 -> Fm9 -> G7sus4, 5-voice lush detuned cosmic pad with slow breathing swell,
    crystalline stereo ping-pong glass arpeggio, floating felt-piano notes, subtle distant sonar tick,
    and deep warm cinema sub-bass.
    """
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_cosmic_mystery.mp3")
    bpm = 98.0
    beat = 60.0 / bpm  # ~0.6122s
    bar_sec = 4.0 * beat  # ~2.449s
    total_bars = 56  # ~137.1s
    total_samples = int((total_bars * bar_sec + 3.0) * SAMPLE_RATE)

    # Separate dry beds and FX-send beds (for crystalline ping-pong space delay!)
    bed_l = np.zeros(total_samples, dtype=np.float64)
    bed_r = np.zeros(total_samples, dtype=np.float64)
    fx_l = np.zeros(total_samples, dtype=np.float64)
    fx_r = np.zeros(total_samples, dtype=np.float64)

    deep_kick = _synth_kick(0.32)
    tick_hi = _synth_snap_or_wood(0.055, "wood", seed=501)
    shaker = _synth_clap_or_hat(0.05, "hat", seed=502)

    # Atmospheric mysterious progression: Cm9 - Abmaj7 - Fm9 - G7sus4
    roots = [36, 32, 29, 31]  # C2, Ab1, F1, G1
    chords = [
        [48, 55, 58, 62, 63],  # Cm9  (C3, G3, Bb3, D4, Eb4)
        [44, 51, 55, 56, 60],  # Abmaj7 (Ab2, Eb3, G3, Ab3, C4)
        [41, 48, 51, 55, 56],  # Fm9  (F2, C3, Eb3, G3, Ab3)
        [43, 50, 53, 55, 60],  # G7sus4 (G2, D3, F3, G3, C4)
    ]
    # Haunting sparse crystal glass motif (C5=72, D5=74, Eb5=75, F5=77, G5=79, Ab5=80, Bb5=82)
    crystal_motifs = [
        [(0, 79), (3, 75), (6, 74), (10, 72), (14, 79)],
        [(0, 80), (3, 79), (6, 75), (10, 72), (14, 75)],
        [(0, 77), (3, 75), (6, 72), (10, 74), (14, 77)],
        [(0, 79), (3, 74), (6, 72), (10, 71), (14, 74)],
    ]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        section = (bar // 8) % 4  # 0: cosmic void intro, 1: mystery pulse, 2: deep space swell, 3: hypnotic drive
        c_idx = bar % 4
        root = roots[c_idx]
        ch = chords[c_idx]

        # 1. Lush 5-voice detuned cosmic pad with slow breathing LFO
        pn = int((bar_sec + 0.6) * SAMPLE_RATE)
        pt = np.arange(pn, dtype=np.float64) / SAMPLE_RATE
        breath = 0.72 + 0.28 * np.sin(2.0 * np.pi * pt / (bar_sec * 1.5))
        p_env = np.minimum(1.0, pt / 0.55) * np.minimum(1.0, np.maximum(0.0, (bar_sec + 0.6 - pt) / 0.75)) * breath
        pad_l_sig = np.zeros(pn, dtype=np.float64)
        pad_r_sig = np.zeros(pn, dtype=np.float64)
        for idx_n, m in enumerate(ch):
            f = _midi_to_hz(m)
            # Detuned stereo pair for wide lush analog shimmer
            pad_l_sig += (0.24 * np.sin(2.0 * np.pi * f * 0.9985 * pt) + 0.08 * np.sin(4.0 * np.pi * f * pt))
            pad_r_sig += (0.24 * np.sin(2.0 * np.pi * f * 1.0015 * pt) + 0.08 * np.sin(4.0 * np.pi * f * 1.001 * pt))
            if section >= 2 and idx_n in (1, 4):
                # High airy shimmer octave
                pad_l_sig += 0.07 * np.sin(2.0 * np.pi * (f * 2.0) * 0.999 * pt)
                pad_r_sig += 0.07 * np.sin(2.0 * np.pi * (f * 2.0) * 1.001 * pt)

        s0 = int(t0 * SAMPLE_RATE)
        s1 = min(total_samples, s0 + pn)
        pad_gain = 0.24 if section >= 2 else 0.19
        bed_l[s0:s1] += pad_l_sig[: s1 - s0] * p_env[: s1 - s0] * pad_gain
        bed_r[s0:s1] += pad_r_sig[: s1 - s0] * p_env[: s1 - s0] * pad_gain

        # 2. Deep cinema sub-bass drone + subtle hypnotic pulse
        bn = int((bar_sec + 0.2) * SAMPLE_RATE)
        bt = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
        bf = _midi_to_hz(root)
        b_pulse = (0.78 + 0.22 * np.cos(2.0 * np.pi * bt / beat)) if section >= 1 else 1.0
        b_env = np.minimum(1.0, bt / 0.18) * np.minimum(1.0, np.maximum(0.0, (bar_sec + 0.2 - bt) / 0.35)) * b_pulse
        b_sig = (0.85 * np.sin(2.0 * np.pi * bf * bt) + 0.15 * np.sin(4.0 * np.pi * bf * bt)) * b_env
        _mix_stereo(bed_l, bed_r, t0, b_sig, 0.34 if section >= 1 else 0.26, pan=0.0)

        # 3. Spacious mystery percussion (heartbeat deep kick + distant clock ticks — never harsh)
        if section >= 1:
            _mix_stereo(bed_l, bed_r, t0, deep_kick, 0.30, pan=0.0)
            _mix_stereo(bed_l, bed_r, t0 + beat * 2.5, deep_kick, 0.20, pan=0.0)
            for b in range(4):
                _mix_stereo(fx_l, fx_r, t0 + b * beat + beat * 0.5, tick_hi, 0.075 if b % 2 == 0 else 0.05, pan=-0.38 if b % 2 == 0 else 0.38)
            if section == 3:
                for s in range(8):
                    _mix_stereo(bed_l, bed_r, t0 + s * (beat * 0.5), shaker, 0.055 if s % 2 == 0 else 0.035, pan=0.28 if s % 2 == 0 else -0.28)

        # 4. Crystalline glass-bell / muted pluck sent into stereo ping-pong space delay!
        for step16, midi_n in crystal_motifs[c_idx]:
            nt = t0 + step16 * (beat / 4.0)
            cn = int(beat * 1.4 * SAMPLE_RATE)
            ct = np.arange(cn, dtype=np.float64) / SAMPLE_RATE
            cf = _midi_to_hz(midi_n)
            # Pure glassy bell + subtle ethereal harmonic
            c_sig = (
                0.72 * np.sin(2.0 * np.pi * cf * ct)
                + 0.20 * np.sin(2.0 * np.pi * cf * 2.0 * ct) * np.exp(-ct * 5.0)
                + 0.08 * np.sin(2.0 * np.pi * cf * 3.0 * ct) * np.exp(-ct * 11.0)
            ) * np.minimum(1.0, ct / 0.008) * np.exp(-ct * 3.2)
            pan = -0.45 if (step16 % 4 == 0) else 0.45
            _mix_stereo(fx_l, fx_r, nt, c_sig, 0.22 if section >= 1 else 0.17, pan=pan)

        # 5. Floating emotional felt-piano notes in sections 2 & 3
        if section >= 2:
            for p_off, pm in [(0.0, ch[2] + 12), (2.0, ch[4] + 12)]:
                fn = int(beat * 2.8 * SAMPLE_RATE)
                ft = np.arange(fn, dtype=np.float64) / SAMPLE_RATE
                ff = _midi_to_hz(pm)
                f_sig = (
                    0.75 * np.sin(2.0 * np.pi * ff * ft)
                    + 0.20 * np.sin(4.0 * np.pi * ff * ft) * np.exp(-ft * 2.5)
                    + 0.05 * np.sin(6.0 * np.pi * ff * ft) * np.exp(-ft * 6.0)
                ) * np.minimum(1.0, ft / 0.02) * np.exp(-ft * 1.25)
                _mix_stereo(fx_l, fx_r, t0 + p_off * beat, f_sig, 0.20, pan=0.20 if p_off == 0.0 else -0.20)

    # Apply lush dotted-eighth stereo ping-pong delay to the FX layer!
    delayed_l, delayed_r = _apply_stereo_ping_pong_delay(fx_l, fx_r, delay_s=beat * 0.75, feedback=0.52, wet=0.48)
    left = bed_l + delayed_l
    right = bed_r + delayed_r

    # Master with wider cathedral-style cosmic reverb & voice-friendly EQ pocket
    mp3_path = target
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6))
    scale = 0.88 / peak
    interleaved = np.empty(left.size * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(left * scale * 32767.0, -32767, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(right * scale * 32767.0, -32767, 32767).astype(np.int16)

    tmp_wav = mp3_path.with_suffix(".tmp.wav")
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(interleaved.tobytes())

    af = (
        "aecho=0.85:0.78:95|190|310:0.28|0.18|0.10,"
        "lowpass=f=8800,"
        "highpass=f=32,"
        "equalizer=f=2200:t=q:w=1.2:g=-3.0,"
        "loudnorm=I=-15:TP=-1.5:LRA=8"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_wav),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(mp3_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return mp3_path


def generate_don_gian_co_phong_space_remix(out_path: Path | None = None) -> Path:
    """100% Original Cổ Phong Space-Remix BGM (128 BPM, 72 bars ~135s, zero copyright risk).

    Matches the exact energetic, spacious, hypnotic vibe of Vietnamese Cổ Phong Chill-House/Remix tracks
    (NOT sad!): bright heroic Em -> C -> G -> D progression, shimmering Karplus-Strong Đàn Tranh (Guzheng)
    with stereo ping-pong delay, airy Bamboo Flute (Sáo Trúc) lead with natural vibrato, punchy 4-on-the-floor
    remix kick, bouncy offbeat bass, crisp open hi-hat groove, and atmospheric space reverb.
    """
    import numpy as np

    target = out_path or (BGM_DIR / "don_gian_co_phong_space_remix.mp3")
    bpm = 128.0
    beat = 60.0 / bpm  # 0.46875s
    bar_sec = 4.0 * beat  # 1.875s
    total_bars = 72  # 135.0s
    total_samples = int((total_bars * bar_sec + 2.5) * SAMPLE_RATE)

    bed_l = np.zeros(total_samples, dtype=np.float64)
    bed_r = np.zeros(total_samples, dtype=np.float64)
    fx_l = np.zeros(total_samples, dtype=np.float64)
    fx_r = np.zeros(total_samples, dtype=np.float64)

    kick = _synth_kick(0.22)
    clap = _synth_clap_or_hat(0.15, "clap", seed=601)
    hat_c = _synth_clap_or_hat(0.05, "hat", seed=602)
    hat_o = _synth_clap_or_hat(0.14, "hat", seed=603)

    # Bright, heroic, mystical cổ phong progression (NOT sad!): Em - C - G - D
    roots = [40, 36, 43, 38]  # E2, C2, G2, D2
    chords = [
        [52, 55, 59, 64],  # Em
        [48, 52, 55, 60],  # C
        [55, 59, 62, 67],  # G
        [50, 54, 57, 62],  # D
    ]

    # 100% original uplifting East Asian pentatonic hooks (E5=76, G5=79, A5=81, B5=83, D6=86, E6=88)
    guzheng_hooks = [
        [(0, 76, 0.5), (2, 79, 0.5), (4, 83, 0.75), (7, 81, 0.5), (10, 79, 0.5), (12, 76, 0.5), (14, 79, 0.5)],
        [(0, 81, 0.75), (3, 79, 0.5), (6, 76, 0.75), (10, 74, 0.5), (12, 76, 0.5), (14, 79, 0.5)],
        [(0, 83, 0.5), (2, 86, 0.5), (4, 83, 0.75), (7, 81, 0.5), (10, 79, 0.5), (12, 81, 0.5), (14, 83, 0.5)],
        [(0, 81, 0.75), (3, 79, 0.5), (6, 74, 0.75), (10, 76, 0.5), (12, 79, 0.5), (14, 81, 0.5)],
    ]
    # Soaring bamboo flute phrases for Drop / Chorus sections
    flute_phrases = [
        [(0.0, 83, 1.5), (1.5, 86, 1.0), (2.5, 83, 1.4)],
        [(0.0, 81, 1.5), (1.5, 79, 1.0), (2.5, 76, 1.4)],
        [(0.0, 79, 1.25), (1.25, 83, 1.25), (2.5, 86, 1.4)],
        [(0.0, 81, 1.5), (1.5, 79, 1.0), (2.5, 74, 1.4)],
    ]

    pluck_cache: dict[tuple[int, int], np.ndarray] = {}

    def get_guzheng(midi_n: int, dur_b: float) -> np.ndarray:
        key = (midi_n, int(round(dur_b * 100)))
        if key not in pluck_cache:
            pluck_cache[key] = _karplus_pluck(
                _midi_to_hz(midi_n), dur_b * beat * 1.45, brightness=0.50, rng_seed=midi_n + 700
            )
        return pluck_cache[key]

    for bar in range(total_bars):
        t0 = bar * bar_sec
        # Dynamic remix arrangement (72 bars = 9 x 8-bar blocks)
        block = bar // 8
        is_breakdown = block in (0, 4)
        is_drop = block in (2, 3, 6, 7, 8)
        c_idx = bar % 4
        root = roots[c_idx]
        ch = chords[c_idx]

        # 1. Spacious wide cosmic pad with 1/4-note sidechain pump (classic remix energy!)
        pn = int(bar_sec * SAMPLE_RATE)
        pt = np.arange(pn, dtype=np.float64) / SAMPLE_RATE
        pump = (0.52 + 0.48 * (0.5 - 0.5 * np.cos(2.0 * np.pi * pt / beat))) if not is_breakdown else 0.85
        p_env = np.minimum(1.0, pt / 0.14) * np.minimum(1.0, (bar_sec - pt) / 0.16) * pump
        pl = np.zeros(pn, dtype=np.float64)
        pr = np.zeros(pn, dtype=np.float64)
        for m in ch:
            f = _midi_to_hz(m)
            pl += 0.25 * np.sin(2.0 * np.pi * f * 0.9985 * pt) + 0.08 * np.sin(4.0 * np.pi * f * pt)
            pr += 0.25 * np.sin(2.0 * np.pi * f * 1.0015 * pt) + 0.08 * np.sin(4.0 * np.pi * f * 1.001 * pt)
        s0 = int(t0 * SAMPLE_RATE)
        s1 = min(total_samples, s0 + pn)
        pgain = 0.20 if is_drop else 0.16
        bed_l[s0:s1] += pl[: s1 - s0] * p_env[: s1 - s0] * pgain
        bed_r[s0:s1] += pr[: s1 - s0] * p_env[: s1 - s0] * pgain

        # 2. Classic Vietnamese Remix 4-on-the-floor kick + bouncy offbeat bass + crisp open hi-hat
        for b in range(4):
            bt = t0 + b * beat
            if not is_breakdown or bar % 8 >= 4:
                _mix_stereo(bed_l, bed_r, bt, kick, 0.46 if is_drop else 0.36, pan=0.0)
            if not is_breakdown:
                if b in (1, 3):
                    _mix_stereo(bed_l, bed_r, bt, clap, 0.25, pan=0.08 if b == 1 else -0.08)
                # Signature remix offbeat open hi-hat ("xịt" on every '&')
                _mix_stereo(bed_l, bed_r, bt + beat * 0.5, hat_o if is_drop else hat_c, 0.18 if is_drop else 0.12, pan=-0.22 if b % 2 == 0 else 0.22)
                # Signature bouncy offbeat remix bass!
                bn = int(beat * 0.48 * SAMPLE_RATE)
                bt_arr = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
                bf = _midi_to_hz(root + (12 if (is_drop and b == 3) else 0))
                b_env = np.minimum(1.0, bt_arr / 0.006) * np.exp(-bt_arr * 8.2)
                b_sig = (0.76 * np.sin(2.0 * np.pi * bf * bt_arr) + 0.24 * np.sin(4.0 * np.pi * bf * bt_arr)) * b_env
                _mix_stereo(bed_l, bed_r, bt + beat * 0.5, b_sig, 0.38 if is_drop else 0.28, pan=0.0)
            else:
                # Subtle floating sub bass during spacious breakdown
                if b == 0:
                    bn = int(bar_sec * SAMPLE_RATE)
                    bt_arr = np.arange(bn, dtype=np.float64) / SAMPLE_RATE
                    bf = _midi_to_hz(root)
                    b_sig = np.sin(2.0 * np.pi * bf * bt_arr) * np.minimum(1.0, bt_arr / 0.15) * np.exp(-bt_arr * 0.7)
                    _mix_stereo(bed_l, bed_r, t0, b_sig, 0.24, pan=0.0)

        # 3. Shimmering Đàn Tranh (Guzheng) hook -> into stereo ping-pong space delay!
        for step16, midi_n, dur_b in guzheng_hooks[c_idx]:
            nt = t0 + step16 * (beat / 4.0)
            sig = get_guzheng(midi_n, dur_b)
            pan = -0.32 if (step16 % 4 == 0) else 0.32
            _mix_stereo(fx_l, fx_r, nt, sig, 0.32 if is_drop else 0.25, pan=pan)

        # 4. Ethereal Bamboo Flute (Sáo Trúc) soaring lead in Drop sections!
        if is_drop:
            for f_off, fm, f_dur in flute_phrases[c_idx]:
                fn = int(f_dur * beat * SAMPLE_RATE)
                ft = np.arange(fn, dtype=np.float64) / SAMPLE_RATE
                vib = 1.0 + 0.0045 * np.sin(2.0 * np.pi * 5.6 * ft) * np.minimum(1.0, ft / 0.25)
                ff = _midi_to_hz(fm)
                f_env = np.minimum(1.0, ft / 0.10) * np.minimum(1.0, np.maximum(0.0, (f_dur * beat - ft) / 0.18))
                # Warm woody breathy bamboo flute harmonics
                f_sig = (
                    0.76 * np.sin(2.0 * np.pi * ff * vib * ft)
                    + 0.18 * np.sin(4.0 * np.pi * ff * vib * ft)
                    + 0.06 * np.sin(6.0 * np.pi * ff * ft)
                ) * f_env
                _mix_stereo(fx_l, fx_r, t0 + f_off * beat, f_sig, 0.20, pan=0.18 if c_idx % 2 == 0 else -0.18)

    # Apply spacious dotted-eighth stereo ping-pong delay to Guzheng & Flute
    delayed_l, delayed_r = _apply_stereo_ping_pong_delay(fx_l, fx_r, delay_s=beat * 0.75, feedback=0.45, wet=0.40)
    left = bed_l + delayed_l
    right = bed_r + delayed_r

    mp3_path = target
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6))
    scale = 0.88 / peak
    interleaved = np.empty(left.size * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(left * scale * 32767.0, -32767, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(right * scale * 32767.0, -32767, 32767).astype(np.int16)

    tmp_wav = mp3_path.with_suffix(".tmp.wav")
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(interleaved.tobytes())

    af = (
        "aecho=0.84:0.74:70|145:0.24|0.14,"
        "lowpass=f=10500,"
        "highpass=f=36,"
        "equalizer=f=2200:t=q:w=1.2:g=-2.8,"
        "loudnorm=I=-14.5:TP=-1.5:LRA=7"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_wav),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(mp3_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return mp3_path


def generate_don_gian_bgm_pack(out_dir: Path | None = None) -> list[Path]:
    """Generate 100% copyright-free @don_gian1505 BGM library into assets/bgm/."""
    target = out_dir or BGM_DIR
    return [
        generate_don_gian_co_phong_space_remix(target / "don_gian_co_phong_space_remix.mp3"),
        generate_don_gian_cosmic_mystery(target / "don_gian_cosmic_mystery.mp3"),
        generate_don_gian_doodle_story(target / "don_gian_doodle_story.mp3"),
        generate_don_gian_pentatonic_remix(target / "don_gian_pentatonic_remix.mp3"),
        generate_don_gian_lofi_explainer(target / "don_gian_lofi_explainer.mp3"),
        generate_don_gian_epic_discovery(target / "don_gian_epic_discovery.mp3"),
    ]


if __name__ == "__main__":
    files = generate_exclusive_bgm_pack() + generate_don_gian_bgm_pack()
    for f in files:
        print(f"Generated exclusive BGM: {f}")
