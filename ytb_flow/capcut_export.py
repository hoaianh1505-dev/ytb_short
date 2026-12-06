r"""Automatic CapCut PC (v187+ multi-timeline) draft exporter.

Creates a ready-to-edit CapCut PC project directly inside `D:\CapcutDraft\CapCut Drafts\<slug>`
with all scene video clips, voiceover tracks, and exclusive BGM aligned to exact microsecond
timestamps so the user can open CapCut PC, add effects/transitions if desired, and export!
"""

from __future__ import annotations

import copy
import json
import shutil
import time
import uuid
from pathlib import Path

from .config import BGM_DIR, SCENE_TAIL_PAUSE_SEC, get_video_dimensions
from .ideate_script import load_project
from .voice import probe_duration

DEFAULT_CAPCUT_DRAFTS_ROOT = Path(r"D:\CapcutDraft\CapCut Drafts")
US_PER_SEC = 1_000_000


def _uid() -> str:
    return str(uuid.uuid4()).upper()


def _to_capcut_path(p: Path) -> str:
    return str(p.resolve()).replace("\\", "/")


def _find_template_draft(drafts_root: Path) -> Path | None:
    """Locate an existing CapCut draft folder to clone version-compatible skeleton metadata."""
    if not drafts_root.exists():
        return None
    for child in sorted(drafts_root.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if (child / "Timelines" / "project.json").exists():
            return child
    return None


def _make_video_material(mat_id: str, path: Path, dur_us: int, width: int, height: int) -> dict:
    is_img = path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    return {
        "id": mat_id,
        "unique_id": "",
        "type": "photo" if is_img else "video",
        "duration": dur_us,
        "path": _to_capcut_path(path),
        "media_path": "",
        "local_id": "",
        "has_audio": False,
        "reverse_path": "",
        "intensifies_path": "",
        "reverse_intensifies_path": "",
        "intensifies_audio_path": "",
        "cartoon_path": "",
        "width": width,
        "height": height,
        "category_id": "",
        "category_name": "local",
        "material_id": "",
        "material_name": path.name,
        "material_url": "",
        "crop": {
            "upper_left_x": 0.0,
            "upper_left_y": 0.0,
            "upper_right_x": 1.0,
            "upper_right_y": 0.0,
            "lower_left_x": 0.0,
            "lower_left_y": 1.0,
            "lower_right_x": 1.0,
            "lower_right_y": 1.0,
        },
        "crop_ratio": "free",
        "crop_scale": 1.0,
        "check_flag": 63487,
        "source_platform": 0,
        "formula_id": "",
        "freeze": None,
        "matting": {"flag": 0, "has_use_quick_brush": False, "has_use_quick_eraser": False, "interactiveTime": [], "path": "", "strokes": []},
        "stable": {"matrix_path": "", "stable_level": 0, "time_range": {"duration": 0, "start": 0}},
        "video_algorithm": {"algorithms": [], "deflicker": None, "motion_blur_config": None, "noise_reduction": None, "path": "", "quality_enhance": None, "time_range": None},
    }


def _make_audio_material(mat_id: str, path: Path, dur_us: int, category: str = "local") -> dict:
    return {
        "id": mat_id,
        "unique_id": "",
        "type": "extract_music",
        "name": path.name,
        "duration": dur_us,
        "path": _to_capcut_path(path),
        "category_name": category,
        "wave_points": [],
        "music_id": "",
        "app_id": 0,
        "text_id": "",
        "tone_type": "",
        "source_platform": 0,
        "video_id": "",
        "effect_id": "",
        "resource_id": "",
        "local_material_id": "",
        "check_flag": 1,
        "formula_id": "",
    }


def _make_segment(
    material_id: str,
    target_start_us: int,
    target_dur_us: int,
    source_dur_us: int,
    volume: float = 1.0,
    is_audio: bool = False,
) -> dict:
    speed_id = _uid()
    seg = {
        "id": _uid(),
        "material_id": material_id,
        "source_timerange": {"start": 0, "duration": min(source_dur_us, target_dur_us) if source_dur_us > 0 else target_dur_us},
        "target_timerange": {"start": target_start_us, "duration": target_dur_us},
        "render_timerange": {"start": 0, "duration": 0},
        "desc": "",
        "state": 0,
        "speed": 1.0,
        "is_loop": False,
        "is_tone_modify": False,
        "reverse": False,
        "intensifies_audio": False,
        "cartoon": False,
        "volume": volume,
        "last_nonzero_volume": volume if volume > 0 else 1.0,
        "extra_material_refs": [speed_id],
        "enable_adjust": True,
        "enable_color_correct_adjust": False,
        "enable_color_curves": True,
        "enable_color_match_adjust": False,
        "enable_color_wheels": True,
        "enable_lut": True,
        "enable_smart_color_adjust": False,
        "visible": True,
        "track_attribute": 0,
        "track_render_index": 0,
        "render_index": 0,
        "clip": {
            "scale": {"x": 1.0, "y": 1.0},
            "rotation": 0.0,
            "transform": {"x": 0.0, "y": 0.0},
            "flip": {"vertical": False, "horizontal": False},
            "alpha": 1.0,
        }
        if not is_audio
        else None,
    }
    return seg, {"id": speed_id, "type": "speed", "mode": 0, "speed": 1.0, "curve_speed": None}


def export_capcut_draft(
    slug_or_path: str | Path,
    drafts_root: Path | None = None,
    draft_name: str | None = None,
    bgm: str | None = None,
    bgm_volume: float = 0.22,
) -> Path:
    """Export a voice-synced CapCut PC project into `D:\\CapcutDraft\\CapCut Drafts\\<draft_name>`."""
    project, project_dir = load_project(slug_or_path)
    root = drafts_root or DEFAULT_CAPCUT_DRAFTS_ROOT
    root.mkdir(parents=True, exist_ok=True)

    target_name = draft_name or project.slug
    target_dir = root / target_name
    if target_dir.exists():
        shutil.rmtree(target_dir)

    width, height = get_video_dimensions(project.aspect_ratio)
    now_us = int(time.time() * US_PER_SEC)
    project_id = _uid()
    timeline_id = _uid()

    # Clone structure from an existing CapCut 187+ draft if available so CapCut opens it cleanly
    template_dir = _find_template_draft(root)
    if template_dir:
        src_tl_dirs = [p for p in (template_dir / "Timelines").iterdir() if p.is_dir()]
        template_dc_path = (src_tl_dirs[0] / "draft_content.json") if src_tl_dirs else None
        base_dc = (
            json.loads(template_dc_path.read_text(encoding="utf-8"))
            if template_dc_path and template_dc_path.exists()
            else {}
        )
    else:
        base_dc = {}

    # Build clean draft_content.json based on installed CapCut schema
    dc = copy.deepcopy(base_dc) if base_dc else {"version": 360000, "new_version": "187.0.0"}
    dc["id"] = timeline_id
    dc["name"] = target_name
    dc["fps"] = 30.0
    dc["create_time"] = now_us
    dc["update_time"] = now_us
    dc["canvas_config"] = {
        "width": width,
        "height": height,
        "ratio": project.aspect_ratio,
        "background": None,
    }

    # Reset materials & tracks cleanly
    materials = dc.get("materials") if isinstance(dc.get("materials"), dict) else {}
    for k in list(materials.keys()):
        if isinstance(materials[k], list):
            materials[k] = []
    materials.setdefault("videos", [])
    materials.setdefault("audios", [])
    materials.setdefault("speeds", [])
    dc["materials"] = materials

    video_segments: list[dict] = []
    voice_segments: list[dict] = []
    bgm_segments: list[dict] = []
    cursor_us = 0

    for idx, scene in enumerate(project.scenes):
        is_last = idx == len(project.scenes) - 1
        pad_tail = 0.0 if is_last else SCENE_TAIL_PAUSE_SEC

        audio_src = project_dir / (scene.audio_path or f"audio/scene_{scene.scene_id:02d}.mp3")
        if not audio_src.exists():
            alt_wav = project_dir / f"audio/scene_{scene.scene_id:02d}.wav"
            if alt_wav.exists():
                audio_src = alt_wav
        if not audio_src.exists():
            raise FileNotFoundError(f"Missing voiceover for scene {scene.scene_id}: {audio_src}")

        voice_dur_s = scene.audio_duration or probe_duration(audio_src)
        voice_dur_us = int(round(voice_dur_s * US_PER_SEC))
        slot_dur_us = int(round((voice_dur_s + pad_tail) * US_PER_SEC))

        # Prefer video clip; fall back to generated keyframe image if clip not yet generated
        visual_src = project_dir / (scene.video_path or f"clips/scene_{scene.scene_id:02d}.mp4")
        if not visual_src.exists():
            img_alt = project_dir / (scene.image_path or f"images/scene_{scene.scene_id:02d}.png")
            if img_alt.exists():
                visual_src = img_alt
        if not visual_src.exists():
            raise FileNotFoundError(f"Missing clip or image for scene {scene.scene_id}")

        is_img = visual_src.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
        vis_src_dur_us = slot_dur_us if is_img else int(round(probe_duration(visual_src) * US_PER_SEC))

        v_mat_id = _uid()
        materials["videos"].append(_make_video_material(v_mat_id, visual_src, vis_src_dur_us, width, height))
        v_seg, v_spd = _make_segment(v_mat_id, cursor_us, slot_dur_us, vis_src_dur_us, volume=0.0, is_audio=False)
        video_segments.append(v_seg)
        materials["speeds"].append(v_spd)

        a_mat_id = _uid()
        materials["audios"].append(_make_audio_material(a_mat_id, audio_src, voice_dur_us))
        a_seg, a_spd = _make_segment(a_mat_id, cursor_us, voice_dur_us, voice_dur_us, volume=1.0, is_audio=True)
        voice_segments.append(a_seg)
        materials["speeds"].append(a_spd)

        cursor_us += slot_dur_us

    # Optional BGM track
    bgm_path: Path | None = None
    if bgm:
        p = Path(bgm)
        bgm_path = p if p.exists() else (BGM_DIR / bgm)
    elif (BGM_DIR / "storytime_full_arc_90s.mp3").exists():
        bgm_path = BGM_DIR / "storytime_full_arc_90s.mp3"

    if bgm_path and bgm_path.exists():
        bgm_dur_us = int(round(probe_duration(bgm_path) * US_PER_SEC))
        b_mat_id = _uid()
        materials["audios"].append(_make_audio_material(b_mat_id, bgm_path, bgm_dur_us, category="music"))
        b_seg, b_spd = _make_segment(
            b_mat_id, 0, min(cursor_us, bgm_dur_us), bgm_dur_us, volume=bgm_volume, is_audio=True
        )
        bgm_segments.append(b_seg)
        materials["speeds"].append(b_spd)

    dc["duration"] = cursor_us
    dc["tracks"] = [
        {"id": _uid(), "type": "video", "attribute": 0, "flag": 0, "is_default_name": True, "name": "", "segments": video_segments},
        {"id": _uid(), "type": "audio", "attribute": 0, "flag": 0, "is_default_name": True, "name": "Voiceover", "segments": voice_segments},
    ]
    if bgm_segments:
        dc["tracks"].append(
            {"id": _uid(), "type": "audio", "attribute": 0, "flag": 0, "is_default_name": True, "name": "BGM", "segments": bgm_segments}
        )

    # Write CapCut 187+ multi-timeline folder structure
    tl_dir = target_dir / "Timelines" / timeline_id
    tl_dir.mkdir(parents=True, exist_ok=True)

    project_json = {
        "config": {
            "color_space": -1,
            "hdr_vivid": False,
            "mixed_track_mode_on": False,
            "render_index_track_mode_on": False,
            "use_float_render": False,
        },
        "create_time": now_us,
        "id": project_id,
        "main_timeline_id": timeline_id,
        "timelines": [
            {
                "create_time": now_us,
                "id": timeline_id,
                "is_marked_delete": False,
                "name": target_name,
                "update_time": now_us,
            }
        ],
        "update_time": now_us,
    }

    pj_text = json.dumps(project_json, ensure_ascii=False)
    (target_dir / "Timelines" / "project.json").write_text(pj_text, encoding="utf-8")
    (target_dir / "Timelines" / "project.json.bak").write_text(pj_text, encoding="utf-8")

    dc_text = json.dumps(dc, ensure_ascii=False)
    (tl_dir / "draft_content.json").write_text(dc_text, encoding="utf-8")
    (tl_dir / "draft_content.json.bak").write_text(dc_text, encoding="utf-8")
    # Also place root draft_content.json for backward compatibility with older CapCut builds
    (target_dir / "draft_content.json").write_text(dc_text, encoding="utf-8")

    # Copy cover frame if available
    cover_src = project_dir / "output" / "cover_frame.jpg"
    if cover_src.exists():
        shutil.copy2(cover_src, tl_dir / "draft_cover.jpg")

    print(f"\nExported CapCut PC Draft successfully!")
    print(f"  - Draft Folder: {target_dir}")
    print(f"  - Canvas:       {width}x{height} ({project.aspect_ratio}) @ 30fps")
    print(f"  - Scenes:       {len(video_segments)} clips + {len(voice_segments)} voice tracks" + (" + BGM" if bgm_segments else ""))
    print(f"  - Next:         Open CapCut PC -> you will see '{target_name}' ready on the timeline!")
    return target_dir
