"""FFmpeg voice-synced video assembler, broadcast audio mastering, viral US captions, and upload pack."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .bgm_gen import compose_dynamic_bgm_for_project
from .captions import generate_captions
from .config import (
    ASSETS_DIR,
    BGM_DIR,
    SCENE_TAIL_PAUSE_SEC,
    VIDEO_FPS,
    get_video_dimensions,
)
from .ideate_script import ensure_project_folders, load_project
from .schemas import ShortProject
from .sfx_gen import VARIED_TRANSITION_SFX, ensure_sfx_pack
from .voice import probe_duration


def _run_ffmpeg(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "Unknown ffmpeg error")[-1200:]
        raise RuntimeError(f"FFmpeg command failed:\n{tail}")


def _has_audio_stream(media_path: Path) -> bool:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "a:0",
        "-show_entries",
        "stream=codec_type",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode == 0 and "audio" in (proc.stdout or "")


def _prepare_synced_scene_clip(
    clip_src: Path,
    target_dur: float,
    out_path: Path,
    width: int = 1080,
    height: int = 1920,
    scene_index: int = 0,
    cinematic_grade: bool = True,
) -> None:
    """Normalize a single scene clip OR static image (with varied lively Zoom-In / Zoom-Out / Pan) to widthxheight 30fps."""
    is_image = clip_src.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    if is_image:
        frames = max(2, int(round(target_dur * VIDEO_FPS)))
        # Gentle full-frame 8-way camera motion (1.00 -> 1.05x max) so ZERO top/side text or details ever get cropped off!
        mode = scene_index % 8
        if mode == 0:
            # Gentle smooth Zoom-In Center (1.00 -> 1.05)
            zp = f"zoompan=z='1.0+0.05*(on/{frames})':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 1:
            # Gentle smooth Zoom-Out Center (1.05 -> 1.00)
            zp = f"zoompan=z='1.05-0.05*(on/{frames})':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 2:
            # Gentle Pan Left -> Right at 1.04x zoom
            zp = f"zoompan=z='1.04':d={frames}:x='(iw-iw/zoom)*(on/{frames})':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 3:
            # Gentle Pan Right -> Left at 1.04x zoom
            zp = f"zoompan=z='1.04':d={frames}:x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 4:
            # Gentle Diagonal Zoom-In Top-Left -> Center (1.00 -> 1.05)
            zp = f"zoompan=z='1.0+0.05*(on/{frames})':d={frames}:x='(iw-iw/zoom)*0.25*(1-on/{frames})+(iw/2-(iw/zoom/2))*(on/{frames})':y='(ih-ih/zoom)*0.25*(1-on/{frames})+(ih/2-(ih/zoom/2))*(on/{frames})':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 5:
            # Gentle Tilt Bottom -> Top at 1.04x zoom
            zp = f"zoompan=z='1.04':d={frames}:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{frames})':s={width}x{height}:fps={VIDEO_FPS}"
        elif mode == 6:
            # Gentle Diagonal Zoom-Out Bottom-Right -> Center (1.05 -> 1.00)
            zp = f"zoompan=z='1.05-0.05*(on/{frames})':d={frames}:x='(iw-iw/zoom)*0.75*(1-on/{frames})+(iw/2-(iw/zoom/2))*(on/{frames})':y='(ih-ih/zoom)*0.75*(1-on/{frames})+(ih/2-(ih/zoom/2))*(on/{frames})':s={width}x{height}:fps={VIDEO_FPS}"
        else:
            # Gentle Tilt Top -> Bottom at 1.04x zoom
            zp = f"zoompan=z='1.04':d={frames}:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(on/{frames})':s={width}x{height}:fps={VIDEO_FPS}"

        # Subtle varied visual entry transition (preserves exact clip duration for 100% locked audio/caption sync!)
        entry_fx = ""
        if scene_index > 0:
            if scene_index % 3 == 1:
                entry_fx = ",fade=t=in:st=0:d=0.14:color=white"
            elif scene_index % 3 == 2:
                entry_fx = ",fade=t=in:st=0:d=0.14:color=black"

        # Razor-thin 2.5% symmetric trim keeps 95% full-frame details intact; channel badge cleanly covers bottom-right corner
        sw = int(width * 1.5)
        sh = int(height * 1.5)
        vf = (
            f"crop=iw*0.95:ih*0.95:iw*0.025:ih*0.025,"
            f"scale={sw}:{sh}:force_original_aspect_ratio=increase,"
            f"crop={sw}:{sh},"
            f"{zp}{entry_fx},"
            f"format=yuv420p"
        )
        _run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                str(clip_src),
                "-t",
                f"{target_dur:.3f}",
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-an",
                str(out_path),
            ]
        )
        return

    clip_dur = max(0.5, probe_duration(clip_src))
    grade = ",eq=contrast=1.03:saturation=1.04" if cinematic_grade else ""
    # Full-frame Zero-Loss scaling for video clips (NO aggressive edge crop! Channel badge covers bottom-right corner)
    scale_crop = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},"
        f"fps={VIDEO_FPS}{grade},format=yuv420p"
    )

    if clip_dur >= target_dur - 0.02:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(clip_src),
            "-t",
            f"{target_dur:.3f}",
            "-vf",
            scale_crop,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(out_path),
        ]
        _run_ffmpeg(cmd)
        return

    ratio = target_dur / clip_dur
    if ratio <= 1.45:
        # Smooth slow-motion stretch (keeps continuous motion, zero freeze frames)
        vf = f"setpts={ratio:.4f}*PTS,{scale_crop}"
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(clip_src),
            "-t",
            f"{target_dur:.3f}",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(out_path),
        ]
        _run_ffmpeg(cmd)
    else:
        # Seamless loop with -stream_loop so the video never freezes dead
        cmd = [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(clip_src),
            "-t",
            f"{target_dur:.3f}",
            "-vf",
            scale_crop,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(out_path),
        ]
        _run_ffmpeg(cmd)


def _apply_greenscreen_meme_overlay(
    scene_mp4: Path,
    meme_name: str,
    position: str = "bottom_right",
    width: int = 1920,
    height: int = 1080,
) -> None:
    """Composite a green-screen meme clip from assets/memes/ onto scene_mp4 using FFmpeg colorkey."""
    meme_dir = ASSETS_DIR / "memes"
    meme_path = meme_dir / f"{meme_name}.mp4"
    if not meme_path.exists():
        meme_path = meme_dir / meme_name
    if not meme_path.exists():
        return

    pos = (position or "bottom_right").strip().lower()
    if pos == "bottom_left":
        xy = "x=40:y=H-h-140"
    elif pos == "top_right":
        xy = "x=W-w-40:y=40"
    elif pos == "center":
        xy = "x=(W-w)/2:y=(H-h)/2"
    else:
        xy = "x=W-w-40:y=H-h-140"

    overlay_w = int(width * (0.48 if pos == "center" else 0.34))
    tmp_out = scene_mp4.with_name(f"{scene_mp4.stem}_meme.mp4")
    fc = (
        f"[1:v]scale={overlay_w}:-2,format=rgba,"
        f"colorkey=0x00FF00:0.28:0.12,setpts=PTS+0.25/TB[meme];"
        f"[0:v][meme]overlay={xy}:eof_action=pass:shortest=0,format=yuv420p[vout]"
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(scene_mp4),
            "-i",
            str(meme_path),
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(tmp_out),
        ]
    )
    if tmp_out.exists() and tmp_out.stat().st_size > 1000:
        tmp_out.replace(scene_mp4)


def _mix_meme_audio_into_scene(
    scene_wav: Path,
    meme_name: str,
    meme_volume: float = 0.08,
    delay_ms: int = 250,
) -> None:
    """Mix the green-screen meme's own audio track subtly beneath the scene voiceover, synced with overlay start."""
    meme_dir = ASSETS_DIR / "memes"
    meme_path = meme_dir / f"{meme_name}.mp4"
    if not meme_path.exists():
        meme_path = meme_dir / meme_name
    if not meme_path.exists() or not _has_audio_stream(meme_path):
        return

    scene_dur = probe_duration(scene_wav)
    if scene_dur <= 0.3:
        return
    max_meme_dur = max(0.3, scene_dur - (delay_ms / 1000.0))
    fade_st = max(0.0, max_meme_dur - 0.25)
    tmp_out = scene_wav.with_name(f"{scene_wav.stem}_memea.wav")
    fc = (
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo[voice];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,"
        f"atrim=0:{max_meme_dur:.3f},asetpts=PTS-STARTPTS,"
        f"loudnorm=I=-22:TP=-3:LRA=6,"
        f"alimiter=limit=0.50,"
        f"afade=t=in:st=0:d=0.08,afade=t=out:st={fade_st:.3f}:d=0.25,"
        f"volume={meme_volume:.3f},"
        f"adelay={delay_ms}|{delay_ms}[meme];"
        f"[voice][meme]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[outa]"
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(scene_wav),
            "-i",
            str(meme_path),
            "-filter_complex",
            fc,
            "-map",
            "[outa]",
            "-c:a",
            "pcm_s16le",
            str(tmp_out),
        ]
    )
    if tmp_out.exists() and tmp_out.stat().st_size > 1000:
        tmp_out.replace(scene_wav)


def _prepare_synced_scene_audio(
    audio_src: Path,
    pad_tail_sec: float,
    out_path: Path,
    clip_src: Path | None = None,
    sfx_volume: float = 0.0,
    speed: float = 1.0,
) -> None:
    """Normalize scene voiceover to 48kHz stereo WAV with optional pitch-preserving speedup (atempo)."""
    spd = max(0.5, min(2.0, float(speed)))
    voice_dur = probe_duration(audio_src) / spd
    total_dur = voice_dur + pad_tail_sec

    tempo_filter = f"atempo={spd:.3f}," if abs(spd - 1.0) > 0.01 else ""
    use_sfx = bool(sfx_volume > 0 and clip_src and _has_audio_stream(clip_src))
    if not use_sfx:
        af_parts = [
            f"{tempo_filter}highpass=f=75",
            "aresample=48000",
            "aformat=channel_layouts=stereo",
        ]
        if pad_tail_sec > 0:
            af_parts.append(f"apad=pad_dur={pad_tail_sec:.3f}")
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(audio_src),
            "-af",
            ",".join(af_parts),
            "-c:a",
            "pcm_s16le",
            str(out_path),
        ]
        _run_ffmpeg(cmd)
        return

    # Mix subtle ambient SFX under voiceover
    pad_filter = f",apad=pad_dur={pad_tail_sec:.3f}" if pad_tail_sec > 0 else ""
    filter_complex = (
        f"[0:a]{tempo_filter}highpass=f=75,aresample=48000,aformat=channel_layouts=stereo{pad_filter}[v];"
        f"[1:a]highpass=f=120,aresample=48000,aformat=channel_layouts=stereo,"
        f"atrim=0:{total_dur:.3f},apad=whole_dur={total_dur:.3f},volume={sfx_volume:.3f}[s];"
        f"[v][s]amix=inputs=2:duration=first:normalize=0[outa]"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(audio_src),
        "-i",
        str(clip_src),
        "-filter_complex",
        filter_complex,
        "-map",
        "[outa]",
        "-c:a",
        "pcm_s16le",
        str(out_path),
    ]
    _run_ffmpeg(cmd)


def _master_voice_track(raw_wav: Path, mastered_wav: Path) -> None:
    """Broadcast-grade US YouTube Shorts voice mastering (-14 LUFS loudness, crisp compression)."""
    af = (
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=60:makeup=2,"
        "loudnorm=I=-14:TP=-1.5:LRA=9,"
        "alimiter=limit=0.95"
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_wav),
            "-af",
            af,
            "-c:a",
            "pcm_s16le",
            str(mastered_wav),
        ]
    )


def _write_upload_pack(project: ShortProject, output_dir: Path, final_video: Path, duration_sec: float) -> Path:
    """Write a ready-to-copy YouTube Studio US upload pack."""
    meta = project.metadata
    hashtags_str = " ".join(
        h if h.startswith("#") else f"#{h}" for h in (meta.hashtags or ["#shorts", "#facts", "#viral"])
    )
    alt_titles_md = "\n".join(f"- {t}" for t in meta.alt_titles) if meta.alt_titles else "- (none)"
    tags_csv = ", ".join(meta.tags) if meta.tags else "shorts, viral shorts, facts, storytime"

    content = f"""# YouTube Shorts US Upload Pack

- **Final Video**: `{final_video}`
- **Duration**: `{duration_sec:.2f}s` (1080x1920, 30fps, H.264 + AAC -14 LUFS)
- **Voice**: `{project.voice}` ({project.tts_engine})
- **Target Audience**: {project.target_audience}

## Primary Title (<60 chars)
```text
{meta.title}
```

## A/B Alternative Titles
{alt_titles_md}

## Description (Copy & Paste into YouTube Studio)
```text
{meta.description}

{hashtags_str}
```

## Pinned Comment (Post immediately after publishing)
```text
{meta.pinned_comment or "Wait until the end... did you expect that? Drop your thoughts below!"}
```

## Tags
```text
{tags_csv}
```

## Full Spoken Script
"""
    for s in project.scenes:
        content += f"- **Scene {s.scene_id:02d} ({s.phase}, {s.audio_duration or 0:.2f}s)**: {s.narration}\n"

    pack_path = output_dir / "youtube_upload_pack.md"
    pack_path.write_text(content, encoding="utf-8")
    return pack_path


def _resolve_bgm(bgm_arg: str | None, disable_bgm: bool = False) -> Path | None:
    if disable_bgm:
        return None
    if bgm_arg:
        p = Path(bgm_arg)
        if p.exists():
            return p.resolve()
        candidate = BGM_DIR / bgm_arg
        if candidate.exists():
            return candidate.resolve()
        raise FileNotFoundError(f"BGM file not found: {bgm_arg}")
    # Auto-pick our signature 3-act BGM first if present, otherwise first track in assets/bgm/
    if BGM_DIR.exists():
        preferred = BGM_DIR / "storytime_full_arc_90s.mp3"
        if preferred.exists():
            return preferred.resolve()
        for ext in ("*.mp3", "*.wav", "*.m4a", "*.ogg"):
            tracks = sorted(BGM_DIR.glob(ext))
            if tracks:
                return tracks[0].resolve()
    return None


def _mix_cinematic_sfx(
    base_audio: Path,
    scene_events: list[tuple[float, str]],
    out_wav: Path,
    sfx_gain: float = 0.40,
) -> Path:
    """Layer procedural cinematic SFX (hook_boom, danger_drop, warm_chime, whoosh) at exact timestamps."""
    if not scene_events:
        return base_audio

    sfx_files = ensure_sfx_pack()
    inputs: list[str] = ["-i", str(base_audio)]
    filter_parts: list[str] = ["[0:a]volume=1.0[base]"]
    mix_labels: list[str] = ["[base]"]

    idx = 1
    for ts_sec, sfx_key in scene_events:
        sfx_path = sfx_files.get(sfx_key)
        if not sfx_path or not sfx_path.exists():
            continue
        delay_ms = max(0, int(round(ts_sec * 1000)))
        vol = sfx_gain * (0.65 if sfx_key == "whoosh" else 1.0)
        inputs.extend(["-i", str(sfx_path)])
        filter_parts.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms},volume={vol:.3f}[sfx{idx}]"
        )
        mix_labels.append(f"[sfx{idx}]")
        idx += 1

    if idx == 1:
        return base_audio

    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={idx}:duration=first:normalize=0,alimiter=limit=0.95[outa]"
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[outa]",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
    )
    return out_wav


def assemble_short(
    slug_or_path: str | Path,
    bgm: str | None = None,
    bgm_volume: float = 0.22,
    no_bgm: bool = False,
    dynamic_bgm: bool = True,
    sfx_volume: float = 0.0,
    no_sfx: bool = False,
    burn_captions: bool = True,
    speed: float = 1.0,
    keep_temp: bool = False,
    workers: int = 4,
    meme_volume: float = 0.06,
) -> Path:
    """Assemble voice-synced clips/images (8-way zoom/pan, parallel FFmpeg + smart cache), BGM, SFX, -14 LUFS mastering, and captions."""
    project, project_dir = load_project(slug_or_path)
    ensure_project_folders(project_dir)

    spd = max(0.5, min(2.0, float(speed)))
    pause_sec = 0.20 if spd >= 1.2 else SCENE_TAIL_PAUSE_SEC
    max_workers = max(1, min(8, int(workers)))
    safe_meme_vol = max(0.0, min(0.25, float(meme_volume)))

    output_dir = project_dir / "output"
    temp_dir = output_dir / "_tmp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    # Clean only final merged intermediates, preserve per-scene cache files (v_XX.mp4 / a_XX.wav + .hash)
    for stale in ("merged_video.mp4", "merged_voice.wav", "mastered_voice.wav", "bgm_layer.mp3", "sfx_layer.wav", "final_audio.aac"):
        (temp_dir / stale).unlink(missing_ok=True)

    # Validate all scenes have voice + clip
    missing_audio: list[int] = []
    missing_clips: list[int] = []
    for scene in project.scenes:
        a_path = project_dir / (scene.audio_path or f"audio/scene_{scene.scene_id:02d}.mp3")
        if not a_path.exists():
            wav_alt = project_dir / f"audio/scene_{scene.scene_id:02d}.wav"
            a_path = wav_alt if wav_alt.exists() else a_path
        if not a_path.exists():
            missing_audio.append(scene.scene_id)

        c_path = project_dir / (scene.video_path or f"clips/scene_{scene.scene_id:02d}.mp4")
        if not c_path.exists():
            i_path = project_dir / (scene.image_path or f"images/scene_{scene.scene_id:02d}.png")
            if not i_path.exists():
                i_jpg = project_dir / f"images/scene_{scene.scene_id:02d}.jpg"
                i_path = i_jpg if i_jpg.exists() else i_path
            c_path = i_path
        if not c_path.exists():
            missing_clips.append(scene.scene_id)

    if missing_audio:
        raise FileNotFoundError(
            f"Missing voiceover files for scenes {missing_audio}. Run `python -m ytb_flow prep {project.slug}` first."
        )
    if missing_clips:
        raise FileNotFoundError(
            f"Missing video clips for scenes {missing_clips} in {project_dir / 'clips'}. "
            f"Generate them on Google Flow (see flow_checklist.md) or run `python -m ytb_flow import-flow {project.slug}`."
        )

    print(f"Assembling {len(project.scenes)} voice-synced scenes for '{project.slug}' (workers={max_workers}, smart cache ON)...")

    available_sfx = ensure_sfx_pack()
    vid_w, vid_h = get_video_dimensions(project.aspect_ratio)

    # Phase 1: Prepare per-scene metadata & exact timeline events deterministically
    scene_jobs: list[dict] = []
    cursor_s = 0.0
    suspense_start_s: float | None = None
    emotional_start_s: float | None = None
    sfx_events: list[tuple[float, str]] = [(0.0, "hook_boom")]

    for idx, scene in enumerate(project.scenes):
        is_last = idx == len(project.scenes) - 1
        pad_tail = 0.0 if is_last else pause_sec

        audio_src = project_dir / (scene.audio_path or f"audio/scene_{scene.scene_id:02d}.mp3")
        if not audio_src.exists():
            audio_src = project_dir / f"audio/scene_{scene.scene_id:02d}.wav"
        clip_src = project_dir / (scene.video_path or f"clips/scene_{scene.scene_id:02d}.mp4")
        if not clip_src.exists():
            img_png = project_dir / (scene.image_path or f"images/scene_{scene.scene_id:02d}.png")
            img_jpg = project_dir / f"images/scene_{scene.scene_id:02d}.jpg"
            clip_src = img_png if img_png.exists() else img_jpg

        voice_dur = (scene.audio_duration or probe_duration(audio_src)) / spd
        target_dur = voice_dur + pad_tail

        custom_cue = (getattr(scene, "sound_cue", "") or "").strip().lower()
        if scene.phase in ("conflict", "twist") and suspense_start_s is None:
            suspense_start_s = cursor_s
            sfx_events.append((max(0.0, cursor_s - 0.05), custom_cue if custom_cue in available_sfx else "danger_drop"))
        elif scene.phase in ("payoff", "cta") and emotional_start_s is None:
            emotional_start_s = cursor_s
            sfx_events.append((max(0.0, cursor_s - 0.05), custom_cue if custom_cue in available_sfx else "warm_chime"))
        elif idx > 0:
            sfx_key = custom_cue if custom_cue in available_sfx else VARIED_TRANSITION_SFX[(idx - 1) % len(VARIED_TRANSITION_SFX)]
            sfx_events.append((max(0.0, cursor_s - 0.12), sfx_key))

        xf_pad = 0.28 if (len(project.scenes) > 1 and not is_last) else 0.0
        meme_name = (getattr(scene, "meme_overlay", "") or "").strip()
        meme_pos = (getattr(scene, "meme_position", "bottom_right") or "bottom_right").strip()

        c_stat = clip_src.stat()
        a_stat = audio_src.stat()
        sig_raw = (
            f"{idx}|{clip_src.name}|{c_stat.st_size}|{c_stat.st_mtime_ns}|"
            f"{audio_src.name}|{a_stat.st_size}|{a_stat.st_mtime_ns}|"
            f"{target_dur:.4f}|{xf_pad:.3f}|{spd:.4f}|{sfx_volume:.3f}|"
            f"{meme_name}|{meme_pos}|{safe_meme_vol:.3f}|{vid_w}x{vid_h}"
        )
        sig = hashlib.sha1(sig_raw.encode("utf-8")).hexdigest()[:16]

        scene_jobs.append(
            {
                "idx": idx,
                "scene": scene,
                "audio_src": audio_src,
                "clip_src": clip_src,
                "pad_tail": pad_tail,
                "target_dur": target_dur,
                "xf_pad": xf_pad,
                "meme_name": meme_name,
                "meme_pos": meme_pos,
                "norm_v": temp_dir / f"v_{scene.scene_id:02d}.mp4",
                "norm_a": temp_dir / f"a_{scene.scene_id:02d}.wav",
                "hash_file": temp_dir / f"s_{scene.scene_id:02d}.hash",
                "sig": sig,
            }
        )
        cursor_s += target_dur

    # Phase 2: Parallel per-scene FFmpeg rendering with smart hash cache
    def _render_job(job: dict) -> tuple[int, float, bool]:
        norm_v: Path = job["norm_v"]
        norm_a: Path = job["norm_a"]
        hash_file: Path = job["hash_file"]
        sig: str = job["sig"]

        if (
            norm_v.exists()
            and norm_a.exists()
            and hash_file.exists()
            and hash_file.read_text(encoding="utf-8").strip() == sig
        ):
            return job["idx"], probe_duration(norm_a), True

        _prepare_synced_scene_clip(
            job["clip_src"],
            job["target_dur"] + job["xf_pad"],
            norm_v,
            width=vid_w,
            height=vid_h,
            scene_index=job["idx"],
        )
        if job["meme_name"]:
            _apply_greenscreen_meme_overlay(
                norm_v,
                job["meme_name"],
                position=job["meme_pos"],
                width=vid_w,
                height=vid_h,
            )
        _prepare_synced_scene_audio(
            job["audio_src"],
            job["pad_tail"],
            norm_a,
            clip_src=job["clip_src"],
            sfx_volume=sfx_volume,
            speed=spd,
        )
        if job["meme_name"]:
            _mix_meme_audio_into_scene(norm_a, job["meme_name"], meme_volume=safe_meme_vol, delay_ms=250)

        hash_file.write_text(sig, encoding="utf-8")
        return job["idx"], probe_duration(norm_a), False

    actual_durs: dict[int, float] = {}
    cached_count = 0
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = [pool.submit(_render_job, job) for job in scene_jobs]
        for fut in as_completed(futs):
            idx, dur_a, was_cached = fut.result()
            actual_durs[idx] = dur_a
            if was_cached:
                cached_count += 1
            sc = scene_jobs[idx]["scene"]
            tag = "Cache" if was_cached else "Sync"
            print(f"  [{tag}] Scene {sc.scene_id:02d} ({sc.phase}): {scene_jobs[idx]['target_dur']:.2f}s ready")

    if cached_count:
        print(f"  [Smart Cache] Reused {cached_count}/{len(scene_jobs)} unchanged scene(s)!")

    v_concat_lines: list[str] = []
    a_concat_lines: list[str] = []
    scene_audio_spans: list[tuple[float, float]] = []
    audio_cursor_s = 0.0
    for job in scene_jobs:
        actual_a_dur = actual_durs[job["idx"]]
        active_speech_dur = max(0.15, actual_a_dur - job["pad_tail"])
        scene_audio_spans.append((audio_cursor_s, active_speech_dur))
        audio_cursor_s += actual_a_dur
        v_concat_lines.append(f"file '{job['norm_v'].name}'")
        a_concat_lines.append(f"file '{job['norm_a'].name}'")

    v_list = temp_dir / "v_concat.txt"
    a_list = temp_dir / "a_concat.txt"
    v_list.write_text("\n".join(v_concat_lines) + "\n", encoding="utf-8")
    a_list.write_text("\n".join(a_concat_lines) + "\n", encoding="utf-8")

    merged_video = temp_dir / "merged_video.mp4"
    merged_voice = temp_dir / "merged_voice.wav"
    mastered_voice = temp_dir / "mastered_voice.wav"

    # Concatenate video segments with varied 0.28s xfade transitions (fade, wipe, slide, circleopen, smooth)
    XFADE_STYLES = ["wipeleft", "fade", "slideup", "wiperight", "circleopen", "slidedown", "smoothleft", "smoothright"]
    xf_dur = 0.28
    seg_paths = [temp_dir / f"v_{s.scene_id:02d}.mp4" for s in project.scenes]
    if len(seg_paths) == 1:
        shutil.copy2(seg_paths[0], merged_video)
    else:
        # Build pairwise/chained xfade cleanly in batches so FFmpeg filtergraph stays fast & accurate
        v_inputs: list[str] = []
        for sp in seg_paths:
            v_inputs.extend(["-i", sp.name])
        xf_parts: list[str] = []
        cum_dur = probe_duration(seg_paths[0])
        prev_lbl = "[0:v]"
        for i in range(1, len(seg_paths)):
            next_dur = probe_duration(seg_paths[i])
            offset = max(0.0, cum_dur - xf_dur)
            tr = XFADE_STYLES[(i - 1) % len(XFADE_STYLES)]
            out_lbl = "[vout]" if i == len(seg_paths) - 1 else f"[vx{i}]"
            xf_parts.append(f"{prev_lbl}[{i}:v]xfade=transition={tr}:duration={xf_dur:.2f}:offset={offset:.3f}{out_lbl}")
            prev_lbl = out_lbl
            cum_dur = offset + next_dur
        _run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                *v_inputs,
                "-filter_complex",
                ";".join(xf_parts),
                "-map",
                "[vout]",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                merged_video.name,
            ],
            cwd=temp_dir,
        )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            a_list.name,
            "-c:a",
            "pcm_s16le",
            merged_voice.name,
        ],
        cwd=temp_dir,
    )

    _master_voice_track(merged_voice, mastered_voice)
    print("  [Audio] Mastered voiceover to -14 LUFS broadcast loudness")

    total_dur = probe_duration(mastered_voice)
    ass_path, srt_path = generate_captions(
        project,
        output_dir,
        speed=spd,
        pause_sec=pause_sec,
        scene_audio_spans=scene_audio_spans,
    )
    print(f"  [Captions] Generated {ass_path.name} and {srt_path.name} (speed={spd:.2f}x)")

    # Dynamic 3-act BGM synced to exact scene phases OR user-specified BGM
    bgm_path: Path | None = None
    if not no_bgm:
        if bgm:
            bgm_path = _resolve_bgm(bgm, disable_bgm=False)
        elif dynamic_bgm:
            dyn_bgm = temp_dir / "dynamic_bgm.mp3"
            bgm_path = compose_dynamic_bgm_for_project(
                total_dur=total_dur,
                suspense_start_s=suspense_start_s,
                emotional_start_s=emotional_start_s,
                out_mp3=dyn_bgm,
            )
            print(
                f"  [Audio] Composed exclusive dynamic 3-act BGM "
                f"(suspense@{suspense_start_s or 0:.1f}s, payoff@{emotional_start_s or 0:.1f}s)"
            )
        else:
            bgm_path = _resolve_bgm(None, disable_bgm=False)

    final_audio = mastered_voice
    if bgm_path:
        mixed_audio = temp_dir / "mixed_audio.wav"
        fade_start = max(0.0, total_dur - 1.5)
        filter_complex = (
            f"[0:a]volume=1.0[v];"
            f"[1:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"loudnorm=I=-14:TP=-1.5:LRA=9,"
            f"aloop=loop=-1:size=2e+09,atrim=0:{total_dur:.3f},"
            f"volume={bgm_volume:.3f},afade=t=out:st={fade_start:.3f}:d=1.5[b];"
            f"[v][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[outa]"
        )
        _run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(mastered_voice),
                "-i",
                str(bgm_path),
                "-filter_complex",
                filter_complex,
                "-map",
                "[outa]",
                "-c:a",
                "pcm_s16le",
                str(mixed_audio),
            ]
        )
        final_audio = mixed_audio
        print(f"  [Audio] Mixed BGM '{bgm_path.name}' at volume {bgm_volume}")

    # Layer procedural cinematic SFX on every scene cut
    if not no_sfx:
        sfx_mixed = temp_dir / "sfx_mixed.wav"
        final_audio = _mix_cinematic_sfx(final_audio, sfx_events, sfx_mixed, sfx_gain=0.40)
        print(f"  [SFX] Layered {len(sfx_events)} procedural cinematic sound cues")

    final_mp4 = output_dir / "final_short.mp4"
    logo_path = ASSETS_DIR / "branding" / "channel_logo.png"
    has_logo = logo_path.exists()

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(merged_video),
        "-i",
        str(final_audio),
    ]
    if has_logo:
        cmd.extend(["-i", str(logo_path)])
        v_chain = "[0:v]ass=captions.ass[vsub];[vsub][2:v]overlay=W-w-16:H-h-16[vfinal]" if burn_captions else "[0:v][2:v]overlay=W-w-16:H-h-16[vfinal]"
        cmd.extend(["-filter_complex", v_chain, "-map", "[vfinal]", "-map", "1:a:0"])
    else:
        if burn_captions:
            cmd.extend(["-vf", "ass=captions.ass"])
        cmd.extend(["-map", "0:v:0", "-map", "1:a:0"])

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-shortest",
            final_mp4.name,
        ]
    )
    _run_ffmpeg(cmd, cwd=output_dir)

    # Extract crisp vertical Shorts cover frame from 0.5s
    cover_jpg = output_dir / "cover_frame.jpg"
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-ss",
            "0.5",
            "-i",
            str(final_mp4),
            "-vframes",
            "1",
            "-q:v",
            "2",
            str(cover_jpg),
        ]
    )

    pack_path = _write_upload_pack(project, output_dir, final_mp4, total_dur)

    if not keep_temp and temp_dir.exists():
        shutil.rmtree(temp_dir)

    print("\nDONE! Final YouTube Short exported:")
    print(f"  - Video:       {final_mp4}")
    print(f"  - Cover Frame: {cover_jpg}")
    print(f"  - Captions:    {srt_path}")
    print(f"  - Upload Pack: {pack_path}")
    return final_mp4
