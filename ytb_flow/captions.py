"""Viral US YouTube Shorts subtitle generator (Storytime Red-Pop & Viral Yellow-Pop ASS + SRT)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .config import SCENE_TAIL_PAUSE_SEC, get_video_dimensions
from .schemas import ShortProject, WordTiming


@dataclass
class CaptionChunk:
    start: float
    end: float
    words: list[WordTiming]


def _fmt_srt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def _fmt_ass_time(seconds: float) -> str:
    cs = max(0, int(round(seconds * 100)))
    hrs, rem = divmod(cs, 360_000)
    mins, rem = divmod(rem, 6_000)
    secs, centis = divmod(rem, 100)
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def _escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def _clean_pop_word(word: str) -> str:
    """Strip trailing commas/periods for clean viral US Shorts look, keeping ! ? $ % ' -."""
    cleaned = re.sub(r"^[,.;:\"]+|[.,;:\"]+$", "", word.strip())
    return cleaned or word.strip()


def _chunk_words(words: list[WordTiming], max_words: int = 3, max_chars: int = 18) -> list[CaptionChunk]:
    """Group spoken words into punchy 1-3 word US Shorts caption chunks."""
    chunks: list[CaptionChunk] = []
    buf: list[WordTiming] = []
    char_len = 0

    for wt in words:
        w = wt.text.strip()
        if not w:
            continue
        projected = char_len + (1 if buf else 0) + len(w)
        if buf and (len(buf) >= max_words or projected > max_chars):
            chunks.append(CaptionChunk(start=buf[0].start, end=buf[-1].end, words=buf))
            buf = [wt]
            char_len = len(w)
        else:
            buf.append(wt)
            char_len = projected
        # Break early on strong sentence punctuation
        if w[-1] in ".!?":
            chunks.append(CaptionChunk(start=buf[0].start, end=buf[-1].end, words=buf))
            buf = []
            char_len = 0

    if buf:
        chunks.append(CaptionChunk(start=buf[0].start, end=buf[-1].end, words=buf))
    return chunks


def _detect_speech_window(audio_path: Path | None, total_dur: float) -> tuple[float, float]:
    """Detect exact active speech start & end (trimming Edge TTS leading/trailing silence) via ffmpeg silencedetect."""
    if not audio_path or not audio_path.exists() or total_dur <= 0.4:
        return 0.0, max(0.1, total_dur)
    import subprocess

    try:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-i",
                str(audio_path),
                "-af",
                "silencedetect=noise=-38dB:d=0.06",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=8,
        )
        stderr = proc.stderr or ""
        starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", stderr)]
        ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", stderr)]

        speech_start = 0.0
        if starts and starts[0] <= 0.05 and ends:
            speech_start = min(ends[0], total_dur * 0.25)

        speech_end = total_dur
        if starts:
            # If the last silence runs to the end of the clip (no silence_end after it, or ends near total_dur)
            last_start = starts[-1]
            if (len(starts) > len(ends) or (ends and abs(ends[-1] - total_dur) < 0.08)) and last_start > speech_start + 0.25:
                speech_end = min(total_dur, last_start + 0.04)

        if speech_end - speech_start < 0.2:
            return 0.0, total_dur
        return speech_start, speech_end
    except Exception:
        return 0.0, total_dur


def _rebalance_scene_words_with_pauses(
    words: list[WordTiming],
    total_dur: float,
    audio_path: Path | None = None,
) -> list[WordTiming]:
    """Tightly sync Vietnamese monosyllabic words to the actual active speech window (zero trailing-silence lag)."""
    if not words or total_dur <= 0:
        return words

    speech_start, speech_end = _detect_speech_window(audio_path, total_dur)
    active_dur = max(0.15, speech_end - speech_start)

    weights: list[float] = []
    last_idx = len(words) - 1
    for i, wt in enumerate(words):
        w = wt.text.strip()
        clean = re.sub(r"[^\w]", "", w)
        # Vietnamese syllables have nearly equal spoken duration regardless of letter count
        base = 1.0 + 0.09 * min(len(clean), 7)
        if i < last_idx:
            if w.endswith((".", "!", "?")):
                base += 2.3
            elif w.endswith((",", ";", ":")):
                base += 1.05
        weights.append(base)

    total_w = sum(weights) or 1.0
    # Slight 0.06s visual lead so highlighted pop-word hits dead-on with perceived speech
    cursor = max(0.0, speech_start - 0.06)
    rebalanced: list[WordTiming] = []
    for wt, weight in zip(words, weights):
        seg = (weight / total_w) * active_dur
        rebalanced.append(WordTiming(text=wt.text, start=round(cursor, 3), end=round(cursor + seg, 3)))
        cursor += seg
    return rebalanced


def build_global_word_timeline(
    project: ShortProject,
    speed: float = 1.0,
    pause_sec: float = SCENE_TAIL_PAUSE_SEC,
    project_dir: Path | None = None,
    scene_audio_spans: list[tuple[float, float]] | None = None,
) -> list[WordTiming]:
    """Offset per-scene word timings onto the concatenated video timeline, anchored to exact measured WAV spans."""
    global_words: list[WordTiming] = []
    cursor = 0.0
    spd = max(0.5, float(speed))
    is_vi = str(getattr(project, "language", "")).lower().startswith("vi")

    for idx, scene in enumerate(project.scenes):
        raw_dur = scene.audio_duration or 0.0
        dur = raw_dur / spd
        audio_p: Path | None = None
        if getattr(scene, "audio_path", None):
            cand = Path(scene.audio_path)
            if not cand.is_absolute() and project_dir is not None:
                cand = project_dir / cand
            audio_p = cand

        if scene_audio_spans and idx < len(scene_audio_spans):
            scene_start, exact_voice_dur = scene_audio_spans[idx]
            # Anchor directly to exact measured WAV start & active speech duration (zero drift across 100+ scenes!)
            scene_words = (
                _rebalance_scene_words_with_pauses(scene.word_timings, exact_voice_dur, audio_path=None)
                if is_vi and scene.word_timings
                else scene.word_timings
            )
            for wt in scene_words:
                s_s = wt.start if is_vi else (wt.start / spd)
                e_s = max(wt.end if is_vi else (wt.end / spd), s_s + 0.05)
                global_words.append(
                    WordTiming(
                        text=wt.text,
                        start=round(scene_start + s_s, 3),
                        end=round(scene_start + e_s, 3),
                    )
                )
        else:
            scene_words = (
                _rebalance_scene_words_with_pauses(scene.word_timings, raw_dur, audio_path=audio_p)
                if is_vi and scene.word_timings
                else scene.word_timings
            )
            for wt in scene_words:
                s_scaled = wt.start / spd
                e_scaled = max(wt.end / spd, s_scaled + 0.05)
                global_words.append(
                    WordTiming(
                        text=wt.text,
                        start=round(cursor + s_scaled, 3),
                        end=round(cursor + e_scaled, 3),
                    )
                )
            cursor += dur
            if idx < len(project.scenes) - 1:
                cursor += pause_sec

    return global_words


def generate_captions(
    project: ShortProject,
    output_dir: Path,
    speed: float = 1.0,
    pause_sec: float = SCENE_TAIL_PAUSE_SEC,
    scene_audio_spans: list[tuple[float, float]] | None = None,
) -> tuple[Path, Path]:
    """Write modern, crisp burned-in ASS captions (16:9 Segoe UI Bold or 9:16 Shorts) and standard captions.srt."""
    output_dir.mkdir(parents=True, exist_ok=True)
    words = build_global_word_timeline(
        project,
        speed=speed,
        pause_sec=pause_sec,
        project_dir=output_dir.parent,
        scene_audio_spans=scene_audio_spans,
    )

    is_widescreen = project.aspect_ratio == "16:9"
    style_mode = getattr(project, "caption_style", "storytime") or "storytime"
    if is_widescreen:
        max_words = 5
        max_chars = 30
    else:
        max_words = 2 if style_mode == "storytime" else 3
        max_chars = 15 if style_mode == "storytime" else 18
    chunks = _chunk_words(words, max_words=max_words, max_chars=max_chars)

    # 1. Standard SRT (keeps natural punctuation for YouTube accessibility/SEO)
    srt_lines: list[str] = []
    for idx, ch in enumerate(chunks, start=1):
        text = " ".join(w.text for w in ch.words)
        srt_lines.append(f"{idx}\n{_fmt_srt_time(ch.start)} --> {_fmt_srt_time(ch.end)}\n{text}\n")
    srt_path = output_dir / "captions.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    play_w, play_h = get_video_dimensions(project.aspect_ratio)
    if is_widescreen:
        # Modern crisp YouTube 16:9 style: Segoe UI Bold (perfect Vietnamese diacritics!), clean 1-line, warm gold pop
        font_name = "Segoe UI"
        font_size = 56
        active_bgr = "&H003DD9FF&"  # Warm bright gold (#FFD93D)
        margin_v = 52
        outline_w = 5
        shadow_d = 3
        force_upper = False
    elif style_mode == "storytime":
        # Segoe UI Bold renders 100% crisp Vietnamese diacritics on Windows libass!
        font_name = "Segoe UI"
        font_size = 86
        active_bgr = "&H002828FF&"  # Bright red-orange pop (#FF2828)
        margin_v = 400
        outline_w = 10
        shadow_d = 4
        force_upper = False
    else:
        font_name = "Segoe UI"
        font_size = 84
        active_bgr = "&H0000D4FF&"  # Bright gold-yellow pop (#FFD400)
        margin_v = 435
        outline_w = 10
        shadow_d = 4
        force_upper = True

    rank_font_size = 64 if is_widescreen else 78
    rank_margin_v = 48 if is_widescreen else 235

    ass_header = f"""[Script Info]
Title: {project.metadata.title}
ScriptType: v4.00+
PlayResX: {play_w}
PlayResY: {play_h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ViralUS,{font_name},{font_size},&H00FFFFFF,{active_bgr},&H00121212,&H88000000,-1,0,0,0,100,100,0.5,0,1,{outline_w},{shadow_d},2,100,100,{margin_v},1
Style: RankBadge,Segoe UI,{rank_font_size},&H003DD9FF,&H00FFFFFF,&H00101010,&H99000000,-1,0,0,0,100,100,1.0,0,1,9,4,8,70,70,{rank_margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_events: list[str] = []

    # Optional per-scene Top Rank / Hook Badge (auto-rendered from Scene.on_screen_text)
    spd = max(0.5, float(speed))
    badge_cursor = 0.0
    for idx, scene in enumerate(project.scenes):
        if scene_audio_spans and idx < len(scene_audio_spans):
            s_start, s_dur = scene_audio_spans[idx]
            s_end = s_start + max(0.25, s_dur)
        else:
            s_start = badge_cursor
            s_dur = (scene.audio_duration or 3.0) / spd
            s_end = s_start + max(0.25, s_dur)
            badge_cursor = s_end + (pause_sec if idx < len(project.scenes) - 1 else 0.0)

        badge_raw = (getattr(scene, "on_screen_text", "") or "").strip()
        if badge_raw:
            badge_disp = _escape_ass(badge_raw.upper())
            # Highlight #1 / TOP / WINNER in fiery red-orange, other ranks in bright gold
            if badge_raw.strip().startswith("#1") or "TOP 1" in badge_raw.upper():
                color_tag = r"\c&H00303BFF&"  # Vibrant red-orange (#FF3B30)
            else:
                color_tag = r"\c&H003DD9FF&"  # Bright gold (#FFD93D)
            anim_tag = rf"{{{color_tag}\fscx85\fscy85\t(0,110,\fscx108\fscy108)\t(110,220,\fscx100\fscy100)}}"
            ass_events.append(
                f"Dialogue: 1,{_fmt_ass_time(s_start)},{_fmt_ass_time(s_end)},RankBadge,,0,0,0,,{anim_tag}{badge_disp}"
            )
    for ch in chunks:
        for active_idx, active_word in enumerate(ch.words):
            seg_start = active_word.start
            seg_end = (
                ch.words[active_idx + 1].start
                if active_idx + 1 < len(ch.words)
                else max(active_word.end, seg_start + 0.12)
            )
            if seg_end <= seg_start:
                seg_end = seg_start + 0.08

            styled_parts: list[str] = []
            for j, w in enumerate(ch.words):
                cleaned = _clean_pop_word(w.text)
                disp = _escape_ass(cleaned.upper() if force_upper else cleaned)
                if j == active_idx:
                    styled_parts.append(
                        rf"{{\c{active_bgr}\fscx98\fscy98\t(0,70,\fscx110\fscy110)}}"
                        + disp
                        + r"{\c&H00FFFFFF&\fscx100\fscy100}"
                    )
                else:
                    styled_parts.append(disp)

            line_text = " ".join(styled_parts)
            ass_events.append(
                f"Dialogue: 0,{_fmt_ass_time(seg_start)},{_fmt_ass_time(seg_end)},ViralUS,,0,0,0,,{line_text}"
            )

    ass_path = output_dir / "captions.ass"
    ass_path.write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")
    return ass_path, srt_path
