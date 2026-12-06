"""Configuration defaults and US YouTube Shorts presets."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(WORKSPACE_ROOT / ".env")

PROJECTS_DIR = WORKSPACE_ROOT / "projects"
ASSETS_DIR = WORKSPACE_ROOT / "assets"
BGM_DIR = ASSETS_DIR / "bgm"

# Gemini API models (current generation)
GEMINI_TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-4-hydrogen")
GEMINI_TTS_MODEL = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
GEMINI_IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-nano-banana-2.1")
GEMINI_VIDEO_MODEL = os.getenv("GEMINI_VIDEO_MODEL", "gemini-omni-1.2-flash")

# Default TTS settings (Vietnamese YouTube Shorts POV Channel)
DEFAULT_TTS_ENGINE = os.getenv("DEFAULT_TTS_ENGINE", "edge")
DEFAULT_EDGE_VOICE = os.getenv("DEFAULT_EDGE_VOICE", "vi-VN-NamMinhNeural")
DEFAULT_GEMINI_VOICE = os.getenv("DEFAULT_GEMINI_VOICE", "Charon")
DEFAULT_VOICE_RATE = os.getenv("DEFAULT_VOICE_RATE", "+12%")

# High-retention US English Edge TTS voices (100% free, word-level timestamps)
US_EDGE_VOICES: dict[str, str] = {
    "christopher": "en-US-ChristopherNeural",  # Deep, authoritative documentary/grandpa voice
    "andrew": "en-US-AndrewNeural",            # Warm, conversational, modern YouTube narrator
    "brian": "en-US-BrianNeural",              # Energetic, crisp storytelling voice (default narrator)
    "eric": "en-US-EricNeural",                # Smooth, engaging male narrator
    "guy": "en-US-GuyNeural",                  # Classic American male / rival Chad
    "jenny": "en-US-JennyNeural",              # Friendly, clear female narrator
    "aria": "en-US-AriaNeural",                # Expressive, dynamic female storyteller
    "ava": "en-US-AvaNeural",                  # Natural, warm young American female
    "ana": "en-US-AnaNeural",                  # Cute young child voice (ideal for little sister Mia!)
    "namminh": "vi-VN-NamMinhNeural",          # Calm, clear Vietnamese male documentary narrator (@don_gian1505)
    "hoaimy": "vi-VN-HoaiMyNeural",            # Warm, clear Vietnamese female narrator
}

# Multi-voice character dialogue map (for Scene.speaker)
CHARACTER_VOICE_MAP: dict[str, tuple[str, str]] = {
    "narrator": ("vi-VN-NamMinhNeural", "+12%"),
    "narrator_vi": ("vi-VN-NamMinhNeural", "+12%"),
    "narrator_female": ("vi-VN-HoaiMyNeural", "+10%"),
    "narrator_en": ("en-US-BrianNeural", "+8%"),
    "milo": ("en-US-AndrewNeural", "+6%"),
    "mia": ("en-US-AnaNeural", "+4%"),
}

# Gemini 3.8 Flash TTS voices
US_GEMINI_VOICES: list[str] = [
    "Charon",   # Informative, deep
    "Fenrir",   # Excitable, bold
    "Puck",     # Upbeat, playful
    "Kore",     # Firm, crisp
    "Aoede",    # Breezy, engaging
    "Orus",     # Firm, dramatic
]

# Output spec helpers (supports both 9:16 Shorts and 16:9 Long-form @don_gian1505)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
SCENE_TAIL_PAUSE_SEC = 0.12  # Tiny natural breath between scenes


def get_video_dimensions(aspect_ratio: str = "9:16") -> tuple[int, int]:
    """Return (width, height) for 16:9 Full HD or 9:16 Vertical Shorts."""
    if str(aspect_ratio).strip() == "16:9":
        return 1920, 1080
    return 1080, 1920


def resolve_edge_voice(voice_name: str | None) -> str:
    """Resolve short voice alias (e.g. 'christopher') or full Edge voice ID."""
    if not voice_name:
        return DEFAULT_EDGE_VOICE
    key = voice_name.strip().lower()
    return US_EDGE_VOICES.get(key, voice_name.strip())


def get_gemini_api_key() -> str | None:
    """Return GEMINI_API_KEY from environment if set."""
    val = os.getenv("GEMINI_API_KEY", "").strip()
    return val or None
