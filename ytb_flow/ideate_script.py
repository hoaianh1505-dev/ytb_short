"""Ideation and high-retention US YouTube Shorts script generator."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .config import (
    DEFAULT_EDGE_VOICE,
    DEFAULT_GEMINI_VOICE,
    DEFAULT_TTS_ENGINE,
    DEFAULT_VOICE_RATE,
    GEMINI_TEXT_MODEL,
    PROJECTS_DIR,
    get_gemini_api_key,
    resolve_edge_voice,
)
from .schemas import IdeaBatch, ShortProject


def slugify(text: str, max_len: int = 48) -> str:
    """Convert topic or title to a clean filesystem slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return (cleaned[:max_len].strip("_")) or "ytb_short"


def get_project_dir(slug_or_path: str | Path) -> Path:
    """Resolve either a project slug under projects/ or a direct directory path."""
    p = Path(slug_or_path)
    if p.exists() and p.is_dir():
        return p.resolve()
    candidate = PROJECTS_DIR / str(slug_or_path)
    return candidate.resolve()


def ensure_project_folders(project_dir: Path) -> None:
    """Create standard subfolders inside a project directory."""
    for sub in ("audio", "refs", "images", "clips", "output"):
        (project_dir / sub).mkdir(parents=True, exist_ok=True)


def save_project(project: ShortProject, project_dir: Path | None = None) -> Path:
    """Persist ShortProject to script.json inside its project directory."""
    target_dir = project_dir or (PROJECTS_DIR / project.slug)
    ensure_project_folders(target_dir)
    script_path = target_dir / "script.json"
    script_path.write_text(project.model_dump_json(indent=2), encoding="utf-8")
    return target_dir


def load_project(slug_or_path: str | Path) -> tuple[ShortProject, Path]:
    """Load script.json from a project folder or slug."""
    project_dir = get_project_dir(slug_or_path)
    script_path = project_dir / "script.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Could not find script.json at {script_path}")
    raw = json.loads(script_path.read_text(encoding="utf-8"))
    return ShortProject.model_validate(raw), project_dir


def _require_gemini_client():
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to d:\\YTB\\.env to use Gemini API generation, "
            "or use Agent + Google Flow mode (no API key needed)."
        )
    from google import genai

    return genai.Client(api_key=api_key)


def ideate_us_shorts(niche: str, count: int = 5) -> IdeaBatch:
    """Generate high-retention US YouTube Shorts ideas using Gemini 4 Hydrogen."""
    client = _require_gemini_client()

    system_instruction = (
        "You are a viral YouTube Shorts strategist specializing in the US English market (18-35 audience). "
        "Every idea must have an irresistible 2-second scroll-stopping hook, strong curiosity gap, "
        "high visual drama suited for 9:16 AI video generation (Google Flow / Veo / Gemini Omni), "
        "and natural US American phrasing."
    )

    prompt = (
        f"Generate {count} viral YouTube Shorts ideas for the US market in the niche: '{niche}'. "
        "Focus on topics with high swipe-away prevention, strong replay value, and vivid cinematic visuals. "
        "Return strict JSON matching the requested schema."
    )

    interaction = client.interactions.create(
        model=GEMINI_TEXT_MODEL,
        input=prompt,
        system_instruction=system_instruction,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": IdeaBatch.model_json_schema(),
        },
    )

    data = json.loads(interaction.output_text)
    return IdeaBatch.model_validate(data)


def generate_us_script(
    topic: str,
    niche: str = "facts-mystery",
    target_seconds: int = 45,
    scene_count: int = 7,
    visual_style: str | None = None,
    tts_engine: str = DEFAULT_TTS_ENGINE,
    voice: str | None = None,
    voice_rate: str = DEFAULT_VOICE_RATE,
) -> tuple[ShortProject, Path]:
    """Generate a complete US YouTube Shorts script + prompts + metadata via Gemini API."""
    client = _require_gemini_client()

    style_desc = (
        visual_style
        or "Ultra-cinematic 9:16 vertical film still, moody dramatic lighting, photorealistic 8k, shallow depth of field, rich color grading"
    )
    resolved_voice = (
        resolve_edge_voice(voice or DEFAULT_EDGE_VOICE)
        if tts_engine == "edge"
        else (voice or DEFAULT_GEMINI_VOICE)
    )

    system_instruction = (
        "You are an elite US YouTube Shorts scriptwriter and AI film director.\n"
        "Rules for viral US Shorts:\n"
        "1. Scene 1 (phase='hook') MUST hook the viewer in under 2.5 seconds (8-14 spoken words). No 'Hey guys' or 'Welcome back'.\n"
        "2. Use crisp, punchy American English spoken narration. Total word count should match ~2.6 words/second.\n"
        "3. Keep every scene visually distinct and cinematic (9:16 vertical framing, no on-screen gibberish text in image_prompt).\n"
        "4. image_prompt: describes the exact starting keyframe in 9:16 vertical composition, lighting, lens, subject, and style.\n"
        "5. video_prompt: describes smooth, realistic camera movement and subject action for Google Flow Veo / Gemini Omni 1.2 Flash, "
        "explicitly ending with 'No dialogue. No on-screen text. Single continuous cinematic shot.'\n"
        "6. Final scene should deliver a memorable payoff or seamless loop back to Scene 1 + subtle engagement trigger.\n"
        "7. Metadata must be optimized for US YouTube Shorts discovery (punchy title <55 chars, 3-5 hashtags including #shorts)."
    )

    word_target = int(target_seconds * 2.6)
    prompt = (
        f"Create a complete US YouTube Short production plan.\n"
        f"- Topic: {topic}\n"
        f"- Niche: {niche}\n"
        f"- Target duration: ~{target_seconds} seconds (~{word_target} total spoken words)\n"
        f"- Number of scenes: {scene_count} (each scene roughly 4-7 seconds of narration)\n"
        f"- Visual style across all scenes: {style_desc}\n"
        f"- Slug: {slugify(topic)}\n"
        f"- TTS engine: {tts_engine}, voice: {resolved_voice}, voice_rate: {voice_rate}\n"
        "Return strict JSON matching the schema."
    )

    interaction = client.interactions.create(
        model=GEMINI_TEXT_MODEL,
        input=prompt,
        system_instruction=system_instruction,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ShortProject.model_json_schema(),
        },
    )

    raw: dict[str, Any] = json.loads(interaction.output_text)
    raw["slug"] = slugify(raw.get("slug") or topic)
    raw["tts_engine"] = tts_engine
    raw["voice"] = resolved_voice
    raw["voice_rate"] = voice_rate
    raw["aspect_ratio"] = "9:16"
    raw["language"] = "en-US"

    project = ShortProject.model_validate(raw)
    project_dir = save_project(project)
    return project, project_dir
