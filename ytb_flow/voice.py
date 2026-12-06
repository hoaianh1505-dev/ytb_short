"""Voiceover generator for US YouTube Shorts (Edge TTS free + Gemini 3.8 Flash TTS)."""

from __future__ import annotations

import asyncio
import base64
import math
import subprocess
from pathlib import Path

from .config import (
    CHARACTER_VOICE_MAP,
    DEFAULT_EDGE_VOICE,
    DEFAULT_GEMINI_VOICE,
    GEMINI_TTS_MODEL,
    SCENE_TAIL_PAUSE_SEC,
    get_gemini_api_key,
    resolve_edge_voice,
)
from .ideate_script import ensure_project_folders, load_project, save_project
from .schemas import Scene, ShortProject, WordTiming


def probe_duration(media_path: Path) -> float:
    """Measure exact media duration in seconds using ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(proc.stdout.strip())


def compute_recommended_clip_seconds(audio_duration: float) -> int:
    """Compute integer clip duration (3..15s) suitable for Flow Veo / Gemini Omni."""
    return max(3, min(15, math.ceil(audio_duration + SCENE_TAIL_PAUSE_SEC + 0.35)))


def _estimate_word_timings(text: str, duration: float) -> list[WordTiming]:
    """Fallback proportional word timing when TTS engine doesn't emit word boundaries."""
    words = [w for w in text.strip().split() if w]
    if not words or duration <= 0:
        return []
    weights = [max(len(w), 2) for w in words]
    total_weight = sum(weights)
    cursor = 0.0
    timings: list[WordTiming] = []
    for w, wt in zip(words, weights):
        seg = (wt / total_weight) * duration
        timings.append(WordTiming(text=w, start=round(cursor, 3), end=round(cursor + seg, 3)))
        cursor += seg
    return timings


def _normalize_vi_tts_text(text: str) -> str:
    """Normalize years and foreign proper nouns for natural, error-free vi-VN Edge TTS pronunciation."""
    import re

    replacements = {
        "Seoul": "Xơ un",
        "Park Chung-hee": "Pác Chung Hi",
        "Lee Byung-chul": "Li Bi ưng Chơn",
        "Chung Ju-yung": "Chung Chu Dưng",
        "Samsung": "Sam sung",
        "Hyundai": "Hi un đai",
        "Chaebol": "Chê bôn",
        "chaebol": "chê bôn",
        "Olympic": "Ô lim píc",
        "IMF": "ai em ép",
        "K-Pop": "Kây póp",
        "K-Drama": "Kây đờ ra ma",
        "GPS": "gi pi ét",
        "USD": "đô la Mỹ",
        "1953": "một nghìn chín trăm năm mươi ba",
        "1960": "một nghìn chín trăm sáu mươi",
        "1961": "một nghìn chín trăm sáu mươi mốt",
        "1983": "một nghìn chín trăm tám mươi ba",
        "1988": "một nghìn chín trăm tám mươi tám",
        "1997": "một nghìn chín trăm chín mươi bảy",
        "16": "mười sáu",
    }
    out = text
    for k, v in replacements.items():
        out = out.replace(k, v)
    # Normalize em-dash, colons, ellipses cleanly so vi-VN Edge TTS reads smoothly without awkward stutters
    out = re.sub(r"\s*[—–:]\s*", ", ", out)
    out = re.sub(r"\s*\.\.\.\s*", ", ", out)
    out = re.sub(r"\s*,\s*", ", ", out)
    out = re.sub(r"(,\s*){2,}", ", ", out)
    out = re.sub(r"\s+([.!?])", r"\1", out)
    # Lowercase Vietnamese ALL-CAPS emphasis words (e.g. KHÔNG, BẮT BUỘC, NHƯNG) that can trip Edge TTS
    out = re.sub(
        r"\b([A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼẾỀỂỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴÝỶỸ]{2,})\b",
        lambda m: m.group(1) if m.group(1) in {"AI", "DNA", "GPS", "IMF", "USD", "NASA", "ARPA", "USPTO", "LED", "CPU"} else m.group(1).lower(),
        out,
    )
    return out.strip()


def _trim_tts_silence(mp3_path: Path) -> None:
    """Trim inconsistent leading/trailing Edge TTS silence so every scene has uniform, stutter-free rhythm."""
    tmp = mp3_path.with_name(f"{mp3_path.stem}_trim.mp3")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(mp3_path),
        "-af", (
            "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,"
            "areverse,"
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
            "areverse"
        ),
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(tmp),
    ]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode == 0 and tmp.exists() and tmp.stat().st_size > 1000:
        tmp.replace(mp3_path)
    elif tmp.exists():
        tmp.unlink()


async def _synthesize_edge_scene(
    text: str,
    out_path: Path,
    voice: str,
    rate: str,
) -> list[WordTiming]:
    """Generate MP3 audio + word timings using edge-tts (sentence-chunked for rock-solid vi-VN)."""
    import re
    import edge_tts

    is_vi = voice.lower().startswith("vi-")
    if is_vi:
        spoken_text = _normalize_vi_tts_text(text)
        # Always synthesize the whole scene in ONE continuous breath (up to 6 retries, SAME rate)
        # so Edge TTS NEVER chops a sentence in half or changes speaking speed mid-scene.
        for whole_attempt in range(6):
            try:
                buf = bytearray()
                comm = edge_tts.Communicate(text=spoken_text, voice=voice, rate=rate)
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        buf.extend(chunk["data"])
                if len(buf) > 500:
                    out_path.write_bytes(bytes(buf))
                    _trim_tts_silence(out_path)
                    return []
            except Exception:
                await asyncio.sleep(1.2 + whole_attempt * 1.5)

        # Fallback ONLY splits on real sentence boundaries (. ! ?) — NEVER mid-sentence!
        raw_parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", spoken_text) if s.strip()]
        if not raw_parts:
            raw_parts = [spoken_text]
        parts: list[str] = []
        for p in raw_parts:
            if parts and len(p.split()) < 8:
                parts[-1] = f"{parts[-1]} {p}"
            else:
                parts.append(p)

        async def _tts_sentence_clean(sent_text: str) -> bytes:
            s = sent_text.rstrip(",;: ").strip()
            if not s:
                return b""
            s = s[0].upper() + s[1:]
            if s[-1] not in ".!?":
                s += "."
            last_err: Exception | None = None
            for attempt in range(5):
                try:
                    buf = bytearray()
                    try_s = s if attempt < 3 else s.replace(",", "")
                    comm = edge_tts.Communicate(text=try_s, voice=voice, rate=rate)
                    async for chunk in comm.stream():
                        if chunk["type"] == "audio":
                            buf.extend(chunk["data"])
                    if len(buf) > 100:
                        return bytes(buf)
                except Exception as exc:
                    last_err = exc
                    await asyncio.sleep(0.8 + attempt * 0.8)
            raise RuntimeError(f"Edge TTS failed for vi-VN sentence '{s}': {last_err}")

        # Synthesize each complete sentence, trim its silence, and concat smoothly via FFmpeg
        tmp_files: list[Path] = []
        try:
            for idx_p, raw_sent in enumerate(parts):
                b = await _tts_sentence_clean(raw_sent)
                if b:
                    tf = out_path.with_name(f"{out_path.stem}_part{idx_p}.mp3")
                    tf.write_bytes(b)
                    _trim_tts_silence(tf)
                    tmp_files.append(tf)
            if len(tmp_files) == 1:
                tmp_files[0].replace(out_path)
            elif len(tmp_files) > 1:
                concat_list = out_path.with_name(f"{out_path.stem}_concat.txt")
                concat_list.write_text(
                    "\n".join(f"file '{f.as_posix()}'" for f in tmp_files),
                    encoding="utf-8",
                )
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "concat", "-safe", "0", "-i", str(concat_list),
                        "-c:a", "libmp3lame", "-b:a", "192k", str(out_path),
                    ],
                    check=True,
                )
                concat_list.unlink(missing_ok=True)
                _trim_tts_silence(out_path)
        finally:
            for tf in tmp_files:
                if tf.exists():
                    tf.unlink(missing_ok=True)
        return []

    last_err = None
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate,
                boundary="WordBoundary",
            )
            timings: list[WordTiming] = []
            with out_path.open("wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        start_s = chunk["offset"] / 10_000_000.0
                        dur_s = chunk["duration"] / 10_000_000.0
                        word_txt = (chunk.get("text") or "").strip()
                        if word_txt:
                            timings.append(
                                WordTiming(
                                    text=word_txt,
                                    start=round(start_s, 3),
                                    end=round(start_s + dur_s, 3),
                                )
                            )
            if out_path.exists() and out_path.stat().st_size > 100:
                await asyncio.sleep(0.2)
                return timings
        except Exception as exc:
            last_err = exc
            await asyncio.sleep(1.0 + attempt)
    raise RuntimeError(f"Edge TTS failed for voice '{voice}': {last_err}")


def _synthesize_gemini_scene(
    text: str,
    out_path: Path,
    voice: str,
    language: str = "en-US",
) -> None:
    """Generate WAV audio using Gemini 3.8 Flash TTS via Interactions API."""
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Set it in .env or switch --engine edge (100% free US voices)."
        )
    from google import genai

    client = genai.Client(api_key=api_key)
    interaction = client.interactions.create(
        model=GEMINI_TTS_MODEL,
        input=text,
        response_modalities=["audio"],
        generation_config={
            "speech_config": [
                {
                    "voice": voice or DEFAULT_GEMINI_VOICE,
                    "language": language,
                }
            ],
        },
    )

    audio = interaction.output_audio
    if not audio or not audio.data:
        raise RuntimeError("Gemini TTS returned no audio data.")

    raw_bytes = (
        base64.b64decode(audio.data)
        if isinstance(audio.data, str)
        else bytes(audio.data)
    )
    out_path.write_bytes(raw_bytes)


async def _run_edge_batch(
    scenes: list[Scene],
    audio_dir: Path,
    voice: str,
    rate: str,
) -> None:
    sem = asyncio.Semaphore(2)

    async def _proc(scene: Scene) -> None:
        out_path = audio_dir / f"scene_{scene.scene_id:02d}.mp3"
        spk = (getattr(scene, "speaker", "narrator") or "narrator").strip().lower()
        if spk != "narrator" and spk in CHARACTER_VOICE_MAP:
            scene_voice, scene_rate = CHARACTER_VOICE_MAP[spk]
        elif spk != "narrator":
            scene_voice, scene_rate = resolve_edge_voice(spk), rate
        else:
            scene_voice, scene_rate = voice, rate

        async with sem:
            if out_path.exists() and out_path.stat().st_size > 1000:
                timings = scene.word_timings
            else:
                timings = await _synthesize_edge_scene(
                    scene.narration, out_path, voice=scene_voice, rate=scene_rate
                )
        duration = probe_duration(out_path)
        if not timings:
            timings = _estimate_word_timings(scene.narration, duration)
        scene.audio_path = f"audio/{out_path.name}"
        scene.audio_duration = round(duration, 3)
        scene.recommended_clip_seconds = compute_recommended_clip_seconds(duration)
        scene.word_timings = timings
        spk_tag = f" [{spk}]" if spk != "narrator" else ""
        print(
            f"  [Voice] Scene {scene.scene_id:02d} ({scene.phase}){spk_tag}: "
            f"{scene.audio_duration:.2f}s -> target clip {scene.recommended_clip_seconds}s "
            f"({len(timings)} words)",
            flush=True,
        )

    await asyncio.gather(*[_proc(s) for s in scenes])


def generate_voiceovers(
    slug_or_path: str | Path,
    engine: str | None = None,
    voice: str | None = None,
    rate: str | None = None,
) -> tuple[ShortProject, Path]:
    """Generate per-scene US voiceovers, measure exact durations, and save updated script.json."""
    project, project_dir = load_project(slug_or_path)
    ensure_project_folders(project_dir)
    audio_dir = project_dir / "audio"

    selected_engine = (engine or project.tts_engine or "edge").lower()
    default_rate = "+4%" if (project.language or "").lower().startswith("vi") else "+6%"
    selected_rate = rate or project.voice_rate or default_rate

    if selected_engine == "edge":
        selected_voice = resolve_edge_voice(voice or project.voice or DEFAULT_EDGE_VOICE)
        project.tts_engine = "edge"
        project.voice = selected_voice
        project.voice_rate = selected_rate
        print(f"Generating US voiceovers via Edge TTS ({selected_voice}, rate={selected_rate})...")
        asyncio.run(_run_edge_batch(project.scenes, audio_dir, selected_voice, selected_rate))
    elif selected_engine == "gemini":
        selected_voice = voice or (
            project.voice if project.tts_engine == "gemini" else DEFAULT_GEMINI_VOICE
        )
        project.tts_engine = "gemini"
        project.voice = selected_voice
        print(f"Generating US voiceovers via Gemini TTS ({GEMINI_TTS_MODEL}, voice={selected_voice})...")
        for scene in project.scenes:
            out_path = audio_dir / f"scene_{scene.scene_id:02d}.wav"
            _synthesize_gemini_scene(
                scene.narration,
                out_path,
                voice=selected_voice,
                language=project.language,
            )
            duration = probe_duration(out_path)
            scene.audio_path = f"audio/{out_path.name}"
            scene.audio_duration = round(duration, 3)
            scene.recommended_clip_seconds = compute_recommended_clip_seconds(duration)
            scene.word_timings = _estimate_word_timings(scene.narration, duration)
            print(
                f"  [Voice] Scene {scene.scene_id:02d} ({scene.phase}): "
                f"{scene.audio_duration:.2f}s -> target clip {scene.recommended_clip_seconds}s"
            )
    else:
        raise ValueError(f"Unsupported TTS engine '{selected_engine}'. Choose 'edge' or 'gemini'.")

    total_voice = sum(s.audio_duration or 0.0 for s in project.scenes)
    total_with_pauses = total_voice + max(0, len(project.scenes) - 1) * SCENE_TAIL_PAUSE_SEC
    print(f"Voiceover complete! Total duration: {total_with_pauses:.2f}s across {len(project.scenes)} scenes.")

    save_project(project, project_dir)
    return project, project_dir
