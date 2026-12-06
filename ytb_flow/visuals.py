"""Visual asset generator: Google Flow prompt pack, Gemini Omni 1.2 Flash video, Nano Banana Ken Burns, and Dry-run."""

from __future__ import annotations

import base64
import json
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .config import (
    GEMINI_IMAGE_MODEL,
    GEMINI_VIDEO_MODEL,
    VIDEO_FPS,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
    get_gemini_api_key,
)
from .ideate_script import ensure_project_folders, load_project, save_project
from .schemas import Scene, ShortProject

# Locked @don_gian1505 visual DNA (compiled automatically so scripts stay short & save ~15k tokens!)
DON_GIAN_PREFIX = (
    "Hand-drawn 2D doodle cartoon animation, flat solid colors, bold black hand-drawn outlines, "
    "slightly wobbly imperfect marker lines,"
)
DON_GIAN_MASCOT = (
    "a MALE round white-headed stick figure with short neat boyish sky-blue hair (#4AA3DF), "
    "short cropped men's haircut (NO bob cut, NO long hair, NO bangs, NO feminine hairstyle), "
    "two simple black dot eyes, expressive thin eyebrows, simple line mouth, thin black stick body "
    "with EXACTLY TWO thin black stick arms and small black mitten hands"
)
DON_GIAN_SUFFIX = (
    "full-bleed edge-to-edge 16:9 artwork (NO white border, NO frame margin, NO letterboxing), "
    "clean balanced composition with key faces and text clear of the bottom-right corner, "
    "no gradients, no drop shadows, no photographic textures, no photorealism, no 3D render, "
    "no realistic faces, no anime, 16:9 widescreen, simple educational YouTube explainer doodle style."
)

# Pre-flight safety sanitizer to prevent repeated Google Flow / Gemini safety rejections
_SAFETY_REPLACEMENTS: list[tuple[str, str]] = [
    (r"\bnuclear\s+bomb\b", "stylized cartoon glowing energy cloud diagram"),
    (r"\batomic\s+bomb\b", "stylized cartoon glowing energy cloud diagram"),
    (r"\bexplosion\b", "cartoon comic burst star impact"),
    (r"\bexploding\b", "bursting with bright cartoon sparks"),
    (r"\bbloody?\b", "dramatic red warning icon"),
    (r"\bkill(ed|ing|s)?\b", "defeat"),
    (r"\bmurder(ed|ing|s)?\b", "historic conflict"),
    (r"\bcorpse(s)?\b", "fallen cartoon silhouette"),
    (r"\bdead\s+bod(y|ies)\b", "cartoon X-eyed stick figure"),
    (r"\bweapon(s)?\b", "historical military icon"),
    (r"\bgun(s)?\b", "stylized cartoon prop"),
    (r"\bshoot(ing)?\b", "aiming"),
    (r"\bterrorist(s)?\b", "shadowy rival figure"),
    (r"\bsuicide\b", "despair"),
    (r"\bnaked\b", "plain cartoon figure"),
]


def sanitize_prompt_for_safety(prompt: str) -> str:
    """Replace harsh/violent keywords with safe educational 2D doodle metaphors to avoid safety blocks."""
    cleaned = prompt
    for pattern, repl in _SAFETY_REPLACEMENTS:
        cleaned = re.sub(pattern, repl, cleaned, flags=re.IGNORECASE)
    return cleaned


# Locked 9:16 Stickman-2D-in-3D-World DNA (@RicksClips3000 visual style x @HeyHistorically comedic energy!)
STICKMAN_3D_PREFIX = (
    "Hybrid 2D-character-in-3D-world YouTube Shorts illustration inspired by RicksClips3000 and Henry Stickmin: "
    "stylized 2D hand-drawn stick-figure character(s) with a pure-white round circular head, bold clean black outline, "
    "minimalist expressive dot/oval eyes, expressive eyebrows and mouth, thin black stick arms and legs, wearing fitting 2D hats/outfits, "
    "seamlessly composited with realistic grounded floor shadows inside a rich, detailed, cinematic 3D rendered environment (Blender/Unreal Engine 5 lighting, volumetric light, reflective surfaces),"
)
STICKMAN_3D_SUFFIX = (
    "full-bleed edge-to-edge 9:16 vertical portrait frame (NO white border, NO letterboxing, NO split screen), "
    "hero action centered in upper-to-mid frame with clean lower-third space for captions, "
    "shallow 35mm cinematic depth of field, vibrant high-contrast colors, NO realistic human faces, NO Roblox, NO watermark, NO random garbled text, 9:16 vertical YouTube Shorts."
)


def compile_stickman_3d_prompt(raw_prompt: str, sanitize: bool = True) -> str:
    """Expand shorthand 9:16 prompts into locked 2D-Stickman-in-3D-World channel DNA."""
    text = raw_prompt.strip()
    lower = text.lower()
    if not lower.startswith("hybrid 2d-character-in-3d-world"):
        text = f"{STICKMAN_3D_PREFIX} {text}"
    if "9:16 vertical youtube shorts" not in lower:
        text = f"{text.rstrip('. ')}, {STICKMAN_3D_SUFFIX}"
    return sanitize_prompt_for_safety(text) if sanitize else text


def compile_don_gian_prompt(raw_prompt: str, sanitize: bool = True) -> str:
    """Expand compact [MASCOT] / shorthand doodle prompts into full locked @don_gian1505 prompts."""
    text = raw_prompt.strip()
    if "[MASCOT]" in text:
        text = text.replace("[MASCOT]", DON_GIAN_MASCOT)
    lower = text.lower()
    if not lower.startswith("hand-drawn 2d doodle"):
        text = f"{DON_GIAN_PREFIX} {text}"
    if "simple educational youtube explainer doodle style" not in lower:
        text = f"{text.rstrip('. ')}, {DON_GIAN_SUFFIX}"
    return sanitize_prompt_for_safety(text) if sanitize else text


def build_contact_sheets(
    slug_or_path: str | Path,
    cols: int = 3,
    rows: int = 3,
    only_text_scenes: bool = False,
    thumb_width: int = 640,
) -> list[Path]:
    """Stitch scene PNGs into labeled 3x3 contact sheets so visual/diacritic QC uses ~85% fewer vision tokens."""
    from PIL import Image, ImageDraw, ImageFont

    project, project_dir = load_project(slug_or_path)
    images_dir = project_dir / "images"
    out_dir = project_dir / "output" / "_qc_sheets"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("sheet_*.jpg"):
        old.unlink(missing_ok=True)

    items: list[tuple[int, Path]] = []
    for scene in project.scenes:
        img_p = project_dir / (scene.image_path or f"images/scene_{scene.scene_id:02d}.png")
        if not img_p.exists():
            alt = images_dir / f"scene_{scene.scene_id:02d}.png"
            img_p = alt if alt.exists() else img_p
        if not img_p.exists():
            continue
        if only_text_scenes:
            # Heuristic: check if prompt mentions text/label/banner/quote/number
            p_low = (scene.image_prompt or "").lower()
            if not any(k in p_low for k in ("text", "label", "banner", "title", "sign", "word", "vietnamese", "'", '"')):
                continue
        items.append((scene.scene_id, img_p))

    if not items:
        print("No scene images found to build contact sheets.")
        return []

    thumb_h = int(round(thumb_width * 9 / 16))
    per_sheet = max(1, cols * rows)
    pad = 10
    sheet_w = cols * thumb_width + (cols + 1) * pad
    sheet_h = rows * thumb_h + (rows + 1) * pad

    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 28)
    except Exception:
        font = ImageFont.load_default()

    sheets: list[Path] = []
    for s_idx in range(0, len(items), per_sheet):
        batch = items[s_idx : s_idx + per_sheet]
        canvas = Image.new("RGB", (sheet_w, sheet_h), (24, 24, 28))
        draw = ImageDraw.Draw(canvas)
        for idx, (scene_id, img_p) in enumerate(batch):
            r, c = divmod(idx, cols)
            x0 = pad + c * (thumb_width + pad)
            y0 = pad + r * (thumb_h + pad)
            try:
                with Image.open(img_p) as im:
                    im_rgb = im.convert("RGB").resize((thumb_width, thumb_h), Image.Resampling.LANCZOS)
                    canvas.paste(im_rgb, (x0, y0))
            except Exception:
                continue
            badge = f"S{scene_id:02d}"
            draw.rectangle([x0 + 6, y0 + 6, x0 + 96, y0 + 44], fill=(224, 48, 43))
            draw.text((x0 + 16, y0 + 10), badge, fill=(255, 255, 255), font=font)

        sheet_num = (s_idx // per_sheet) + 1
        out_path = out_dir / f"sheet_{sheet_num:02d}.jpg"
        canvas.save(out_path, "JPEG", quality=88)
        sheets.append(out_path)

    print(f"Built {len(sheets)} QC contact sheet(s) for {len(items)} scene(s) in {out_dir}")
    return sheets


def export_flow_pack(project: ShortProject, project_dir: Path) -> tuple[Path, Path]:
    """Export ready-to-use Google Flow prompts (character refs + scene JSON + Markdown checklist)."""
    ensure_project_folders(project_dir)

    char_items = []
    md_lines = [
        f"# Google Flow Production Sheet — {project.metadata.title}",
        "",
        f"- **Project Folder**: `{project_dir}`",
        f"- **Aspect Ratio**: `{project.aspect_ratio}` (Vertical 9:16 for US YouTube Shorts)",
        f"- **Global Visual Style**: {project.visual_style}",
        "- **Google Flow URL**: https://labs.google/fx/tools/flow",
        "",
        "## How to Use in Google Flow (Maximum Character Consistency)",
        "1. Open Google Flow -> Create a new project -> Set aspect ratio to **9:16 (Portrait)**.",
        "2. **First, generate the Character Reference images below** (`refs/`) so you can attach them as **Ingredients / Subject References** in every scene.",
        "3. For each scene, attach the listed character reference(s) and generate the 9:16 video clip using `Video Prompt` (or generate `Image Prompt` first -> Frames-to-Video).",
        "4. Download clips in order, then run:",
        f"   - `python -m ytb_flow import-flow {project.slug}`",
        f"   - `python -m ytb_flow assemble {project.slug}`",
        "",
    ]

    if project.characters:
        md_lines.extend(["---", "", "## Step 0: Character Reference Sheets (`refs/`)", ""])
        for idx, ch in enumerate(project.characters, start=1):
            ref_file = f"refs/{ch.char_id}.png"
            char_items.append(
                {
                    "char_id": ch.char_id,
                    "name": ch.name,
                    "role": ch.role,
                    "ref_prompt": ch.ref_prompt,
                    "target_ref_path": str(project_dir / ref_file),
                }
            )
            md_lines.extend(
                [
                    f"### Character {idx}: **{ch.name}** (`{ch.char_id}` — {ch.role})",
                    f"- **Target File**: `{ref_file}`",
                    "```text",
                    ch.ref_prompt,
                    "```",
                    "",
                ]
            )

    md_lines.extend(["---", "", "## Scenes", ""])

    flow_items = []
    for scene in project.scenes:
        target_sec = scene.recommended_clip_seconds or 5
        voice_sec = scene.audio_duration or 0.0
        target_img = f"images/scene_{scene.scene_id:02d}.png"
        target_clip = f"clips/scene_{scene.scene_id:02d}.mp4"

        compiled_img_prompt = (
            compile_don_gian_prompt(scene.image_prompt)
            if project.aspect_ratio == "16:9"
            else compile_stickman_3d_prompt(scene.image_prompt)
        )
        flow_items.append(
            {
                "scene_id": scene.scene_id,
                "phase": scene.phase,
                "characters_in_scene": scene.characters_in_scene,
                "voice_duration_sec": voice_sec,
                "recommended_clip_sec": target_sec,
                "narration": scene.narration,
                "image_prompt": compiled_img_prompt,
                "video_prompt": sanitize_prompt_for_safety(scene.video_prompt),
                "camera_motion": scene.camera_motion,
                "target_image_path": str(project_dir / target_img),
                "target_video_path": str(project_dir / target_clip),
            }
        )

        chars_str = ", ".join(scene.characters_in_scene) if scene.characters_in_scene else "none"
        md_lines.extend(
            [
                f"### Scene {scene.scene_id:02d} — `{scene.phase.upper()}` (Voice: {voice_sec:.2f}s | Target Clip: {target_sec}s | Refs: `{chars_str}`)",
                f"> **Narration**: \"{scene.narration}\"",
                "",
                f"- **Target Image**: `{target_img}`",
                f"- **Target Video**: `{target_clip}`",
                "- **Image Prompt (Compiled & Safety-Checked)**:",
                "```text",
                compiled_img_prompt,
                "```",
                "- **Video Prompt (Motion / Veo)**:",
                "```text",
                sanitize_prompt_for_safety(scene.video_prompt),
                "```",
                "",
            ]
        )

    json_payload = {
        "slug": project.slug,
        "title": project.metadata.title,
        "aspect_ratio": project.aspect_ratio,
        "visual_style": project.visual_style,
        "characters": char_items,
        "scenes": flow_items,
    }
    json_path = project_dir / "flow_prompts.json"
    md_path = project_dir / "flow_checklist.md"
    json_path.write_text(json.dumps(json_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return json_path, md_path


def _generate_omni_scene_video(
    client,
    scene: Scene,
    out_path: Path,
    aspect_ratio: str = "9:16",
    resolution: str = "720p",
) -> None:
    """Generate a single AI video clip via Gemini Omni 1.2 Flash."""
    dur_sec = max(3, min(15, scene.recommended_clip_seconds or 5))
    prompt = f"{scene.video_prompt} Aspect ratio {aspect_ratio}. No dialogue. No on-screen text."

    interaction = client.interactions.create(
        model=GEMINI_VIDEO_MODEL,
        input=[{"type": "text", "text": prompt}],
        response_format={
            "type": "video",
            "delivery": "uri",
            "aspect_ratio": aspect_ratio,
            "duration": f"{dur_sec}s",
            "resolution": resolution,
        },
    )

    out_vid = interaction.output_video
    if not out_vid or not out_vid.uri:
        raise RuntimeError(f"Gemini Omni returned no video for scene {scene.scene_id}")

    video_bytes = client.files.download(file=out_vid.uri)
    out_path.write_bytes(video_bytes)


def _generate_image_kenburns_scene(
    client,
    scene: Scene,
    img_path: Path,
    clip_path: Path,
    aspect_ratio: str = "9:16",
) -> None:
    """Generate a 9:16 keyframe with Nano Banana 2.1 and animate it smoothly with FFmpeg Ken Burns."""
    interaction = client.interactions.create(
        model=GEMINI_IMAGE_MODEL,
        input=scene.image_prompt,
        response_modalities=["image"],
        generation_config={
            "image_config": {
                "aspect_ratio": aspect_ratio,
            }
        },
    )
    out_img = interaction.output_image
    if not out_img or not out_img.data:
        raise RuntimeError(f"Gemini image model returned no image for scene {scene.scene_id}")

    raw_bytes = (
        base64.b64decode(out_img.data)
        if isinstance(out_img.data, str)
        else bytes(out_img.data)
    )
    img_path.write_bytes(raw_bytes)

    dur = max(3.0, float(scene.recommended_clip_seconds or 5))
    frames = int(dur * VIDEO_FPS)
    # Smooth slow zoom-in Ken Burns effect at 1080x1920 30fps
    vf = (
        f"scale=2160:3840:force_original_aspect_ratio=increase,"
        f"crop=2160:3840,"
        f"zoompan=z='min(zoom+0.0008,1.15)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={VIDEO_WIDTH}x{VIDEO_HEIGHT}:fps={VIDEO_FPS},"
        f"format=yuv420p"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-i",
        str(img_path),
        "-t",
        f"{dur:.3f}",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-pix_fmt",
        "yuv420p",
        "-an",
        str(clip_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def _generate_dry_run_scene(scene: Scene, clip_path: Path) -> None:
    """Create a stylized 9:16 placeholder video clip via FFmpeg for instant offline pipeline testing."""
    palette = ["#101828", "#1E1B4B", "#1F2937", "#0F172A", "#2E1065", "#172554", "#3B0764"]
    bg = palette[(scene.scene_id - 1) % len(palette)]
    dur = max(2.0, float(scene.recommended_clip_seconds or 4))

    label = f"SCENE {scene.scene_id:02d} [{scene.phase.upper()}]"
    motion = scene.camera_motion.replace(":", " ").replace("'", "")
    win_font = Path("C:/Windows/Fonts/arialbd.ttf")
    if win_font.exists():
        font_opt = "fontfile='C\\:/Windows/Fonts/arialbd.ttf':"
        vf = (
            f"drawbox=x=60:y=160:w={VIDEO_WIDTH - 120}:h=180:color=black@0.45:t=fill,"
            f"drawtext={font_opt}text='{label}':fontcolor=white:fontsize=56:x=(w-text_w)/2:y=200,"
            f"drawtext={font_opt}text='Motion - {motion}':fontcolor=#FFD400:fontsize=34:x=(w-text_w)/2:y=275"
        )
    else:
        vf = f"drawbox=x=60:y=160:w={VIDEO_WIDTH - 120}:h=180:color=black@0.45:t=fill"

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c={bg}:s={VIDEO_WIDTH}x{VIDEO_HEIGHT}:r={VIDEO_FPS}:d={dur:.3f}",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        "-an",
        str(clip_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def sync_existing_clips(project: ShortProject, project_dir: Path, source_dir: Path | None = None) -> int:
    """Import/register existing scene_XX.mp4 clips (e.g. downloaded from Google Flow)."""
    clips_dir = project_dir / "clips"
    images_dir = project_dir / "images"
    ensure_project_folders(project_dir)

    if source_dir and source_dir.exists():
        # Copy any matching scene_XX.mp4 or chronologically sorted .mp4 files
        mp4s = sorted(source_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        for idx, mp4 in enumerate(mp4s[: len(project.scenes)], start=1):
            dest = clips_dir / f"scene_{idx:02d}.mp4"
            shutil.copy2(mp4, dest)

    found = 0
    for scene in project.scenes:
        clip_path = clips_dir / f"scene_{scene.scene_id:02d}.mp4"
        img_path = images_dir / f"scene_{scene.scene_id:02d}.png"
        if img_path.exists():
            scene.image_path = f"images/{img_path.name}"
        if clip_path.exists():
            scene.video_path = f"clips/{clip_path.name}"
            found += 1
    save_project(project, project_dir)
    return found


def import_flow_downloads(
    slug_or_path: str | Path,
    source_dir: str | Path | None = None,
    since_minutes: int = 60,
) -> tuple[int, int]:
    """Auto-collect recent MP4 clips downloaded from Google Flow, validate with ffprobe, and name them scene_01..XX.mp4."""
    import time
    from .voice import probe_duration

    project, project_dir = load_project(slug_or_path)
    ensure_project_folders(project_dir)
    clips_dir = project_dir / "clips"

    src = Path(source_dir).expanduser().resolve() if source_dir else (Path.home() / "Downloads")
    if not src.exists():
        raise FileNotFoundError(f"Download folder not found: {src}")

    cutoff = time.time() - (since_minutes * 60)
    candidates = [
        p
        for p in src.glob("*.mp4")
        if p.is_file() and p.stat().st_size > 10_000 and p.stat().st_mtime >= cutoff
    ]
    candidates.sort(key=lambda p: p.stat().st_mtime)

    if not candidates:
        print(f"No MP4 files found in {src} within the last {since_minutes} minutes.")
        return 0, len(project.scenes)

    imported = 0
    # Take the most recent N clips if more than scene count were downloaded
    selected = candidates[-len(project.scenes) :]
    for idx, mp4 in enumerate(selected, start=1):
        try:
            dur = probe_duration(mp4)
        except Exception:
            print(f"  [Skip] Unreadable MP4: {mp4.name}")
            continue
        dest = clips_dir / f"scene_{idx:02d}.mp4"
        shutil.copy2(mp4, dest)
        project.scenes[idx - 1].video_path = f"clips/{dest.name}"
        imported += 1
        print(f"  [Import] {mp4.name} ({dur:.2f}s) -> clips/{dest.name}")

    save_project(project, project_dir)
    print(f"Imported {imported}/{len(project.scenes)} clips into {clips_dir}")
    return imported, len(project.scenes)


def generate_visuals(
    slug_or_path: str | Path,
    mode: str = "flow",
    resolution: str = "720p",
    import_dir: str | None = None,
) -> tuple[ShortProject, Path]:
    """Generate or prepare per-scene visuals.

    Modes:
      - flow: Export Google Flow prompts (flow_prompts.json + flow_checklist.md) and scan clips/
      - omni: Generate 9:16 AI video clips via Gemini Omni 1.2 Flash
      - image: Generate 9:16 AI images via Nano Banana 2.1 + FFmpeg Ken Burns motion
      - dry-run: Generate fast 9:16 FFmpeg placeholder clips to test full sync & caption assembly
    """
    project, project_dir = load_project(slug_or_path)
    ensure_project_folders(project_dir)
    clips_dir = project_dir / "clips"
    images_dir = project_dir / "images"

    selected_mode = mode.lower().strip()

    if selected_mode == "flow":
        json_path, md_path = export_flow_pack(project, project_dir)
        found = sync_existing_clips(
            project,
            project_dir,
            source_dir=Path(import_dir) if import_dir else None,
        )
        print(f"Exported Google Flow pack:\n  - {md_path}\n  - {json_path}")
        print(f"Clips currently ready in clips/: {found}/{len(project.scenes)}")
        return project, project_dir

    if selected_mode == "dry-run":
        print("Generating 9:16 dry-run placeholder clips via FFmpeg...")
        for scene in project.scenes:
            clip_path = clips_dir / f"scene_{scene.scene_id:02d}.mp4"
            _generate_dry_run_scene(scene, clip_path)
            scene.video_path = f"clips/{clip_path.name}"
            print(f"  [Dry-Run] Scene {scene.scene_id:02d} -> {clip_path.name}")
        save_project(project, project_dir)
        return project, project_dir

    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            f"GEMINI_API_KEY is required for --mode {selected_mode}. "
            "Add it to d:\\YTB\\.env, or use --mode flow / --mode dry-run."
        )

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=600_000))

    if selected_mode == "omni":
        print(f"Generating 9:16 AI video clips via {GEMINI_VIDEO_MODEL} ({resolution})...")
        for scene in project.scenes:
            clip_path = clips_dir / f"scene_{scene.scene_id:02d}.mp4"
            if clip_path.exists():
                print(f"  [Skip] {clip_path.name} already exists.")
                scene.video_path = f"clips/{clip_path.name}"
                continue
            print(
                f"  [Omni] Generating Scene {scene.scene_id:02d} "
                f"({scene.recommended_clip_seconds or 5}s)..."
            )
            _generate_omni_scene_video(
                client,
                scene,
                clip_path,
                aspect_ratio=project.aspect_ratio,
                resolution=resolution,
            )
            scene.video_path = f"clips/{clip_path.name}"
            save_project(project, project_dir)
    elif selected_mode in ("image", "images-only"):
        make_kb = selected_mode == "image"
        print(
            f"Generating {project.aspect_ratio} AI images via {GEMINI_IMAGE_MODEL} "
            f"({'+ Ken Burns' if make_kb else 'PNG-only fast parallel batch'})..."
        )

        def _gen_one(scene: Scene) -> tuple[int, str, str]:
            img_path = images_dir / f"scene_{scene.scene_id:02d}.png"
            clip_path = clips_dir / f"scene_{scene.scene_id:02d}.mp4"
            if img_path.exists() and (not make_kb or clip_path.exists()):
                return scene.scene_id, "skip", f"images/{img_path.name}"

            compiled_prompt = (
                compile_don_gian_prompt(scene.image_prompt)
                if project.aspect_ratio == "16:9"
                else compile_stickman_3d_prompt(scene.image_prompt)
            )
            last_err: Exception | None = None
            for attempt in range(4):
                try:
                    interaction = client.interactions.create(
                        model=GEMINI_IMAGE_MODEL,
                        input=compiled_prompt,
                        response_modalities=["image"],
                        generation_config={"image_config": {"aspect_ratio": project.aspect_ratio}},
                    )
                    out_img = interaction.output_image
                    if not out_img or not out_img.data:
                        raise RuntimeError(f"Empty image response for scene {scene.scene_id}")
                    raw_bytes = (
                        base64.b64decode(out_img.data)
                        if isinstance(out_img.data, str)
                        else bytes(out_img.data)
                    )
                    img_path.write_bytes(raw_bytes)
                    if make_kb:
                        _generate_image_kenburns_scene(
                            client,
                            scene,
                            img_path,
                            clip_path,
                            aspect_ratio=project.aspect_ratio,
                        )
                    # Gentle pacing to stay well within API rate limits
                    time.sleep(1.2)
                    return scene.scene_id, "ok", f"images/{img_path.name}"
                except Exception as exc:
                    last_err = exc
                    backoff = min(20.0, 2.5 * (2 ** attempt))
                    print(f"  [Retry {attempt + 1}/4] Scene {scene.scene_id:02d}: {exc} (wait {backoff:.1f}s)")
                    time.sleep(backoff)
            raise RuntimeError(f"Failed to generate scene {scene.scene_id:02d}: {last_err}")

        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = {pool.submit(_gen_one, s): s for s in project.scenes}
            for fut in as_completed(futures):
                scene = futures[fut]
                sid, status, rel_img = fut.result()
                scene.image_path = rel_img
                if make_kb:
                    scene.video_path = f"clips/scene_{sid:02d}.mp4"
                print(f"  [{'Skip' if status == 'skip' else 'OK'}] Scene {sid:02d} -> {rel_img}")
        save_project(project, project_dir)
    else:
        raise ValueError(
            f"Unsupported visual mode '{selected_mode}'. Choose flow, omni, image, images-only, or dry-run."
        )

    save_project(project, project_dir)
    return project, project_dir
