"""Fast 5-second audio remux helper: swap BGM / volume / SFX on an existing final_short.mp4 without re-encoding video."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from .assemble import _master_voice_track, _mix_cinematic_sfx, _prepare_synced_scene_audio, _run_ffmpeg
from .config import BGM_DIR
from .ideate_script import load_project
from .sfx_gen import VARIED_TRANSITION_SFX
from .voice import probe_duration


def remux_project_audio(
    slug_or_path: str,
    bgm_name: str = "lynhansauremix.mp3",
    bgm_volume: float = 0.24,
    speed: float = 1.45,
    sfx_gain: float = 0.45,
) -> Path:
    project, project_dir = load_project(slug_or_path)
    out_dir = project_dir / "output"
    final_mp4 = out_dir / "final_short.mp4"
    if not final_mp4.exists():
        raise FileNotFoundError(f"Missing {final_mp4}")

    bgm_path = Path(bgm_name) if Path(bgm_name).exists() else (BGM_DIR / bgm_name)
    if not bgm_path.exists():
        raise FileNotFoundError(f"Missing BGM: {bgm_path}")

    tmp = out_dir / "_remux_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)

    pause_sec = 0.05 if speed >= 1.2 else 0.12
    a_lines: list[str] = []
    sfx_events: list[tuple[float, str]] = [(0.0, "hook_boom")]
    cursor = 0.0
    susp_done = emo_done = False

    for idx, scene in enumerate(project.scenes):
        src = project_dir / (scene.audio_path or f"audio/scene_{scene.scene_id:02d}.mp3")
        is_last = idx == len(project.scenes) - 1
        pad = 0.0 if is_last else pause_sec
        dur = (scene.audio_duration or probe_duration(src)) / speed + pad

        if scene.phase in ("conflict", "twist") and not susp_done:
            susp_done = True
            sfx_events.append((max(0.0, cursor - 0.05), "danger_drop"))
        elif scene.phase in ("payoff", "cta") and not emo_done:
            emo_done = True
            sfx_events.append((max(0.0, cursor - 0.05), "warm_chime"))
        elif idx > 0:
            sfx_key = VARIED_TRANSITION_SFX[(idx - 1) % len(VARIED_TRANSITION_SFX)]
            sfx_events.append((max(0.0, cursor - 0.12), sfx_key))

        na = tmp / f"a_{scene.scene_id:02d}.wav"
        _prepare_synced_scene_audio(src, pad, na, speed=speed)
        a_lines.append(f"file '{na.name}'")
        cursor += dur

    (tmp / "a_list.txt").write_text("\n".join(a_lines) + "\n", encoding="utf-8")
    raw_v = tmp / "voice_raw.wav"
    mast_v = tmp / "voice_m.wav"
    _run_ffmpeg(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "a_list.txt", "-c:a", "pcm_s16le", raw_v.name], cwd=tmp)
    _master_voice_track(raw_v, mast_v)

    total_dur = probe_duration(mast_v)
    fade_start = max(0.0, total_dur - 2.0)
    with_bgm = tmp / "with_bgm.wav"
    fc = (
        f"[0:a]volume=1.0[v];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,"
        f"loudnorm=I=-14:TP=-1.5:LRA=9,"
        f"aloop=loop=-1:size=2e+09,atrim=0:{total_dur:.3f},"
        f"volume={bgm_volume:.3f},afade=t=out:st={fade_start:.3f}:d=2.0[b];"
        f"[v][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[outa]"
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(mast_v),
            "-i",
            str(bgm_path),
            "-filter_complex",
            fc,
            "-map",
            "[outa]",
            "-c:a",
            "pcm_s16le",
            str(with_bgm),
        ]
    )

    final_wav = _mix_cinematic_sfx(with_bgm, sfx_events, tmp / "final_a.wav", sfx_gain=sfx_gain)
    out_v2 = out_dir / "final_short_v2.mp4"
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(final_mp4),
            "-i",
            str(final_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-shortest",
            str(out_v2),
        ]
    )
    final_mp4.unlink()
    out_v2.rename(final_mp4)
    shutil.rmtree(tmp)
    print(f"REMUX DONE! {final_mp4} | BGM={bgm_path.name}@{bgm_volume} (normalized -14 LUFS) | {len(sfx_events)} SFX cues")
    return final_mp4


if __name__ == "__main__":
    slug = sys.argv[1] if len(sys.argv) > 1 else "han_quoc_phat_trien_than_ky"
    vol = float(sys.argv[2]) if len(sys.argv) > 2 else 0.18
    remux_project_audio(slug, bgm_volume=vol)
