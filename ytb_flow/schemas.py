"""Pydantic data models for US YouTube Shorts projects."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class WordTiming(BaseModel):
    """Single spoken word timing in seconds (relative to scene or full video)."""

    text: str
    start: float
    end: float


class CharacterRef(BaseModel):
    """Recurring character reference sheet for visual consistency in Google Flow."""

    char_id: str = Field(..., description="Short ID, e.g. 'protagonist' or 'sister'")
    name: str = Field(..., description="Character display name, e.g. 'Leo' or 'Lily'")
    role: str = Field(..., description="Role in story, e.g. 'prankster older brother'")
    ref_prompt: str = Field(
        ...,
        description="Full-body character sheet prompt (clean studio background, consistent outfit & 2D cartoon face) for Google Flow Ingredients/References",
    )
    image_path: str | None = None


class Scene(BaseModel):
    """One visual + narration beat in a YouTube Short."""

    scene_id: int = Field(..., ge=1, description="1-based scene index")
    visual_type: Literal["video", "image"] = Field(
        default="video",
        description="Smart alternation: 'video' for hero animated Veo clips, 'image' for crisp 2D Nano Banana Pro illustrations with smooth zoom",
    )
    phase: Literal[
        "hook",
        "world_rule",
        "setup",
        "loophole",
        "buildup",
        "bond",
        "conflict",
        "twist",
        "reveal",
        "payoff",
        "cta",
    ] = "buildup"
    narration: str = Field(..., description="Spoken US English voiceover text for this scene")
    speaker: str = Field(
        default="narrator",
        description="Voice speaker ID ('narrator', 'milo', 'mia', 'grandpa_arthur', 'chad', or any Edge voice alias)",
    )
    characters_in_scene: list[str] = Field(
        default_factory=list,
        description="List of char_id values appearing in this scene (for Google Flow Ingredients)",
    )
    image_prompt: str = Field(
        ...,
        description="Detailed 9:16 vertical keyframe prompt (for Google Flow Imagen / Nano Banana)",
    )
    video_prompt: str = Field(
        ...,
        description="Motion & camera direction prompt (for Google Flow Veo / Gemini Omni 1.2 Flash)",
    )
    camera_motion: str = Field(
        default="smooth dynamic pan",
        description="Camera movement hint (e.g. smooth push-in, quick pan, over-the-shoulder, close-up reaction)",
    )
    sound_cue: str = Field(
        default="subtle comedic whoosh",
        description="Ambient SFX / sound design cue",
    )
    on_screen_text: str = Field(
        default="",
        description="Optional in-world prop text (e.g. 'KARMA CALENDAR' or 'LEO'S ROOM')",
    )
    meme_overlay: str = Field(
        default="",
        description="Optional green-screen meme clip name in assets/memes/ (e.g. 'mind_blown', 'confused_math', 'stonks_up')",
    )
    meme_position: str = Field(
        default="bottom_right",
        description="Placement for green-screen meme overlay: 'bottom_right', 'bottom_left', 'top_right', 'center'",
    )

    # Populated automatically after voice generation
    audio_path: str | None = None
    audio_duration: float | None = None
    recommended_clip_seconds: int | None = None
    word_timings: list[WordTiming] = Field(default_factory=list)

    # Populated after visual generation / Google Flow download
    image_path: str | None = None
    video_path: str | None = None


class YouTubeMetadata(BaseModel):
    """US YouTube Shorts SEO & publishing package."""

    title: str = Field(..., description="High-CTR US Shorts title (<60 chars)")
    alt_titles: list[str] = Field(default_factory=list, description="2-3 A/B test title alternatives")
    description: str = Field(..., description="SEO-friendly US description with hook + hashtags")
    tags: list[str] = Field(default_factory=list, description="YouTube tags targeting US search/discovery")
    hashtags: list[str] = Field(default_factory=list, description="3-5 focused Shorts hashtags")
    pinned_comment: str = Field(default="", description="Engagement-bait pinned comment to boost comments")
    thumbnail_prompt: str = Field(default="", description="Optional cover frame prompt")


class ShortProject(BaseModel):
    """Complete state of a single YouTube Short project."""

    slug: str
    topic: str
    niche: str = "vn-stickman3d-explainer-shorts"
    target_audience: str = "Vietnam (13-40, mass YouTube Shorts viewers who love funny fast-paced history, science, engineering & bizarre true stories)"
    language: str = "vi-VN"
    aspect_ratio: Literal["9:16", "16:9"] = "9:16"
    caption_style: Literal["storytime", "viral_yellow"] = "storytime"
    visual_style: str = (
        "Hybrid 2D stick-figure characters (pure-white round head, bold black outline, expressive minimalist face, thin black stick limbs, fitting outfits) "
        "composited with grounded floor shadows inside rich cinematic 3D rendered environments (RicksClips3000 x HeyHistorically style), "
        "full-bleed edge-to-edge 9:16 vertical frame (NO white border, NO letterboxing, NO random AI text)"
    )
    tts_engine: Literal["edge", "gemini"] = "edge"
    voice: str = "vi-VN-NamMinhNeural"
    voice_rate: str = "+14%"
    bgm_mood: str = "quirky fast-paced curiosity beat shifting to dramatic reveal"
    hook_strategy: str = "In-media-res 0:00 bizarre visual action hook (no fluff intro) + modern comedic gag + satisfying real-world payoff"
    characters: list[CharacterRef] = Field(default_factory=list)
    metadata: YouTubeMetadata
    scenes: list[Scene]


class IdeaPitch(BaseModel):
    """Single viral US YouTube Short idea pitch."""

    title: str
    hook: str
    angle: str
    why_it_works_us: str
    estimated_seconds: int = 75
    visual_style: str


class IdeaBatch(BaseModel):
    """Batch of viral US Short ideas."""

    niche: str
    ideas: list[IdeaPitch]
