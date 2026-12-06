"""
Studio v8.4 10-Second Demo Final Assembler (`demo_v84_medieval_10s`):
  - Concatenates all 4 rendered 24fps 1080x1920 clips (`s01.mp4 .. s04.mp4`)
  - Rotates fresh BGM (`us_funny_chaos_bounce.mp3`, volume=0.28) with TWIST MUSIC DROP dead silent on Shot 4B (`one percent`)!
  - Adds 3 crisp intentional physical SFX beats (camera/flashlight click blast, royal boom, battery twist sting)
  - Broadcast masters to `-14 LUFS`
  - Burns Studio v8.0 Pop-Scale `Lilita One` captions (`captions_v80.py`) + exports `captions.srt`
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"d:\YTB_SHORT")
from ytb_flow.captions_v80 import build_v80_captions  # noqa: E402

PROJECT_DIR = Path(r"d:\YTB_SHORT\projects\demo_v84_medieval_10s")
CLIPS_DIR = PROJECT_DIR / "clips"
OUT_DIR = PROJECT_DIR / "output"
TIMING_PATH = Path(r"d:\YTB_SHORT\animated-shorts\episodes\demo_v84\timing.json")
VOICE_WAV = Path(r"d:\YTB_SHORT\animated-shorts\public\demo_v84\voice_fast.wav")
VOICE_MP3 = Path(r"d:\YTB_SHORT\animated-shorts\public\demo_v84\voice.mp3")
BGM_PATH = Path(r"d:\YTB_SHORT\assets\bgm\us_funny_chaos_bounce.mp3")
SFX_DIR = Path(r"d:\YTB_SHORT\assets\sfx")

EXTRA_RED = {"BLINDED", "PERCENT", "ONE", "BATTERY", "RED", "BUTTON"}
EXTRA_GOLD = {"1348", "THREE-DOLLAR", "FLASHLIGHT", "KING", "SUN", "GOD", "PERFECT"}


def run(cmd: list[str], desc: str):
    print(f"[RUN] {desc}", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout[-1500:])
        print(res.stderr[-1500:])
        raise RuntimeError(f"Failed ({desc}): exit {res.returncode}")


def pick_sfx(cands: tuple[str, ...]) -> Path | None:
    for name in cands:
        p = SFX_DIR / name
        if p.exists():
            return p
    return None


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timing = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    shots = timing["shots"]
    voice_in = VOICE_WAV if VOICE_WAV.exists() else VOICE_MP3

    # 1. Concat all 4 clips cleanly
    concat_txt = PROJECT_DIR / "concat_list.txt"
    concat_txt.write_text(
        "\n".join(f"file '{(CLIPS_DIR / f's{int(s['id']):02d}.mp4').as_posix()}'" for s in shots),
        encoding="utf-8",
    )
    raw_mp4 = PROJECT_DIR / "raw_concat.mp4"
    run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_mp4)],
        "Concatenate 4 Studio v8.4 demo clips",
    )

    # Probe exact video duration so audio & video match cleanly
    v_dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(raw_mp4)],
            text=True,
        ).strip()
    )

    # 2. Mix Voice + BGM (with Twist Music Drop right on Shot 4B!) + 3 intentional SFX -> `-14 LUFS`
    s2 = shots[1]
    s3 = shots[2]
    s4 = shots[3]
    t_click = round(float(s2["start"]) + (float(s2["end"]) - float(s2["start"])) * 0.32, 2)
    t_throne = round(float(s3["start"]) + 0.05, 2)
    t_drop = round(float(s4["start"]) + (float(s4["end"]) - float(s4["start"])) * 0.50, 2)

    sfx_list = [
        (t_click, pick_sfx(("whoosh_fast.mp3", "camera_shutter.mp3", "pop.wav", "hook_boom.wav")), 0.62),
        (t_throne, pick_sfx(("coin_collect.wav", "ding.wav", "sub_impact_soft.wav")), 0.55),
        (t_drop, pick_sfx(("boom_twist.mp3", "hook_boom.wav", "sub_impact_soft.wav")), 0.88),
    ]
    sfx_active = [(t, p, g) for t, p, g in sfx_list if p is not None]

    inputs = ["-i", str(voice_in), "-stream_loop", "-1", "-i", str(BGM_PATH)]
    flt = [
        "[0:a]volume=1.05[v]",
        f"[1:a]atrim=0:{v_dur:.3f},volume='if(gte(t,{t_drop}),0.0,0.26)':eval=frame[b]",
    ]
    mix_labels = ["[v]", "[b]"]
    for idx, (t_sec, spath, gain) in enumerate(sfx_active, start=2):
        inputs += ["-i", str(spath)]
        ms = max(0, int(round(t_sec * 1000)))
        lbl = f"[s{idx}]"
        flt.append(f"[{idx}:a]adelay={ms}|{ms},volume={gain:.2f}{lbl}")
        mix_labels.append(lbl)

    n_mix = len(mix_labels)
    flt.append(
        f"{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:dropout_transition=0:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )
    mixed_wav = PROJECT_DIR / "mixed_master.wav"
    run(
        ["ffmpeg", "-y", "-v", "error"] + inputs + [
            "-filter_complex", ";".join(flt),
            "-map", "[aout]", "-ar", "48000", "-ac", "2", "-t", f"{v_dur:.3f}", str(mixed_wav),
        ],
        f"Mix Voice + BGM (Drop@{t_drop}s) + {len(sfx_active)} SFX to -14 LUFS",
    )

    # 3. Build Studio v8.0 Pop-Scale `Lilita One` Captions (.ass + .srt)
    ass_path = PROJECT_DIR / "captions.ass"
    srt_path = OUT_DIR / "captions.srt"
    vf_caps = build_v80_captions(
        timing,
        ass_path=ass_path,
        srt_path=srt_path,
        words_per_chunk=2,
        y_pos=1440,
        extra_red=EXTRA_RED,
        extra_gold=EXTRA_GOLD,
    )

    # 4. Burn captions + mux mastered audio into final 9:16 MP4!
    final_mp4 = OUT_DIR / "demo_v84_10s.mp4"
    run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_mp4), "-i", str(mixed_wav),
            "-vf", vf_caps,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(final_mp4),
        ],
        "Burn Lilita One captions & mux final 10s Studio v8.4 demo MP4",
    )
    print(f"[DONE] Studio v8.4 10s Demo -> {final_mp4} ({v_dur:.2f}s)")


if __name__ == "__main__":
    main()
