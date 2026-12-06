---
name: vn-stickman3d-shorts
description: End-to-end Vietnamese 9:16 "Stickman 2D in 3D World" YouTube Shorts workflow in d:\YTB_SHORT combining @RicksClips3000 visual DNA (2D round-head stickmen inside cinematic 3D environments + 3D cutaway diagrams) with @HeyHistorically comedic gags and red-pop fast captions. Use whenever the user asks to ideate, script, generate visuals, or assemble a YouTube Short in d:\YTB_SHORT.
---

# Vietnamese Stickman-2D-in-3D-World Shorts Workflow (`vn-stickman3d-shorts`)

Produce high-retention **9:16 Vietnamese 2D-Stickman-in-3D-World Shorts (50–65s, 14–18 fast scenes)** in `d:\YTB_SHORT`.

Always reference:
- Channel Blueprint & Lessons Log: `d:\YTB_SHORT\STICKMAN3D_SUPER_PROMPT.md`
- Workspace Rules: `d:\YTB_SHORT\AGENTS.md`

## Production Formula
- **Length**: **50–65 seconds** across **14–18 snappy scenes** (~2.5–4.0s/scene, ~145–190 Vietnamese words).
- **Visuals**: 100% full-bleed `9:16` hybrid 2D-stickman-in-3D-world images (auto-compiled via `compile_stickman_3d_prompt`, NO text inside images) + automatic 8-way camera motion in `assemble.py`.
- **Voice**: `vi-VN-NamMinhNeural` (`--rate +14%`), mastered to `-14 LUFS`.
- **Captions**: `storytime` preset (`Segoe UI Bold`, 1–2 words pop-in, bold white + `#FF2828` active word highlight). Leave `on_screen_text` empty on normal story scenes for clean `@RicksClips3000` framing (only use sparingly for dramatic year/stat callouts if needed).

## End-to-End Procedure
1. Write `projects/<slug>/script.json` (14–18 scenes, `aspect_ratio: "9:16"`, `language: "vi-VN"`, `voice: "vi-VN-NamMinhNeural"`, `voice_rate: "+14%"`).
2. Prep voiceover & Flow prompts:
   ```powershell
   python -m ytb_flow prep <slug> --engine edge --voice namminh --rate +14%
   ```
3. Generate 9:16 images (parallel `image-generator` subagents, Gemini API `--mode images-only`, or Google Flow `9:16`) into `projects/<slug>/images/scene_01..XX.png`.
4. Assemble + Export CapCut PC draft:
   ```powershell
   python -m ytb_flow assemble <slug> --bgm <track.mp3> --bgm-volume 0.18
   python -m ytb_flow export-capcut <slug> --bgm <track.mp3> --bgm-volume 0.18
   ```
5. Deliver clickable links to `final_short.mp4`, `cover_frame.jpg`, `youtube_upload_pack.md`, and `captions.srt`.
