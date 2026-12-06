"""CLI for the YouTube US Shorts end-to-end production workflow."""

from __future__ import annotations

import argparse
import sys

from .assemble import assemble_short
from .capcut_export import export_capcut_draft
from .config import (
    DEFAULT_EDGE_VOICE,
    DEFAULT_TTS_ENGINE,
    DEFAULT_VOICE_RATE,
    US_EDGE_VOICES,
    US_GEMINI_VOICES,
)
from .ideate_script import (
    generate_us_script,
    ideate_us_shorts,
    load_project,
)
from .visuals import build_contact_sheets, generate_visuals, import_flow_downloads
from .voice import generate_voiceovers


def _cmd_voices(_args: argparse.Namespace) -> None:
    print("US Edge TTS Voices (100% Free, word-level timestamps):")
    for alias, voice_id in US_EDGE_VOICES.items():
        print(f"  - {alias:<12} -> {voice_id}")
    print("\nUS Gemini 3.8 Flash TTS Voices (requires GEMINI_API_KEY):")
    for v in US_GEMINI_VOICES:
        print(f"  - {v}")


def _cmd_ideate(args: argparse.Namespace) -> None:
    batch = ideate_us_shorts(niche=args.niche, count=args.count)
    print(f"\nTop {len(batch.ideas)} Viral US Shorts Ideas for '{batch.niche}':\n")
    for idx, idea in enumerate(batch.ideas, start=1):
        print(f"{idx}. {idea.title} (~{idea.estimated_seconds}s)")
        print(f"   Hook:   {idea.hook}")
        print(f"   Angle:  {idea.angle}")
        print(f"   Why US: {idea.why_it_works_us}")
        print(f"   Style:  {idea.visual_style}\n")


def _cmd_script(args: argparse.Namespace) -> None:
    project, project_dir = generate_us_script(
        topic=args.topic,
        niche=args.niche,
        target_seconds=args.seconds,
        scene_count=args.scenes,
        visual_style=args.style,
        tts_engine=args.engine,
        voice=args.voice,
        voice_rate=args.rate,
    )
    print(f"\nCreated US Shorts script: {project_dir / 'script.json'}")
    print(f"Title:  {project.metadata.title}")
    print(f"Scenes: {len(project.scenes)}")
    print(f"Next:   python -m ytb_flow prep {project.slug}")


def _cmd_prep(args: argparse.Namespace) -> None:
    """One-command prep: generate US voiceover, export Google Flow prompts, and check scene pacing."""
    project, _ = generate_voiceovers(
        slug_or_path=args.project,
        engine=args.engine,
        voice=args.voice,
        rate=args.rate,
    )
    generate_visuals(slug_or_path=project.slug, mode="flow")

    slow_scenes = [s for s in project.scenes if (s.audio_duration or 0.0) > 7.5]
    if slow_scenes:
        print("\n[Pacing Tip] Scenes longer than 7.5s (may exceed a single 8s Google Flow clip):")
        for s in slow_scenes:
            print(f"  - Scene {s.scene_id:02d}: {s.audio_duration:.2f}s (consider splitting or tightening narration)")
    else:
        print("\n[Pacing OK] All scenes <= 7.5s — ideal fit for single 8s Google Flow Veo clips!")

    print(f"Next: Generate clips on Google Flow -> `python -m ytb_flow import-flow {project.slug}` -> `python -m ytb_flow assemble {project.slug}`")


def _cmd_voice(args: argparse.Namespace) -> None:
    project, _ = generate_voiceovers(
        slug_or_path=args.project,
        engine=args.engine,
        voice=args.voice,
        rate=args.rate,
    )
    print(f"Next: python -m ytb_flow visuals {project.slug} --mode flow")


def _cmd_visuals(args: argparse.Namespace) -> None:
    project, _ = generate_visuals(
        slug_or_path=args.project,
        mode=args.mode,
        resolution=args.resolution,
        import_dir=args.import_dir,
    )
    print(f"Next: python -m ytb_flow assemble {project.slug}")


def _cmd_import_flow(args: argparse.Namespace) -> None:
    import_flow_downloads(
        slug_or_path=args.project,
        source_dir=args.source_dir,
        since_minutes=args.since_minutes,
    )
    print(f"Next: python -m ytb_flow assemble {args.project}")


def _cmd_assemble(args: argparse.Namespace) -> None:
    assemble_short(
        slug_or_path=args.project,
        bgm=args.bgm,
        bgm_volume=args.bgm_volume,
        no_bgm=args.no_bgm,
        dynamic_bgm=not args.static_bgm,
        sfx_volume=args.sfx_volume,
        no_sfx=args.no_sfx,
        burn_captions=not args.no_captions,
        speed=args.speed,
        keep_temp=args.keep_temp,
        workers=args.workers,
        meme_volume=args.meme_volume,
    )


def _cmd_contact_sheet(args: argparse.Namespace) -> None:
    build_contact_sheets(
        slug_or_path=args.project,
        cols=args.cols,
        rows=args.rows,
        only_text_scenes=args.only_text,
    )


def _cmd_export_capcut(args: argparse.Namespace) -> None:
    export_capcut_draft(
        slug_or_path=args.project,
        draft_name=args.name,
        bgm=args.bgm,
        bgm_volume=args.bgm_volume,
    )


def _cmd_qc(args: argparse.Namespace) -> None:
    """Retention & production readiness quality audit (0-100 score)."""
    project, project_dir = load_project(args.project)
    score = 100
    notes: list[str] = []

    if not project.scenes:
        print("QC Score: 0/100 — No scenes found.")
        return

    # 1. Hook check
    hook = project.scenes[0]
    hook_words = len(hook.narration.split())
    if hook_words > 18:
        score -= 10
        notes.append(f"[Hook] Scene 01 has {hook_words} words (target <= 16 words for <3.5s punchy US hook).")

    # 2. Scene pacing check (Google Flow 8s fit)
    long_scenes = [s for s in project.scenes if (s.audio_duration or 0.0) > 7.5]
    if long_scenes:
        score -= min(20, 6 * len(long_scenes))
        ids = ", ".join(f"S{s.scene_id:02d}({s.audio_duration:.1f}s)" for s in long_scenes)
        notes.append(f"[Pacing] Scenes > 7.5s may stretch an 8s Flow clip: {ids}")

    # 3. Title & Metadata check
    if len(project.metadata.title) > 60:
        score -= 5
        notes.append(f"[SEO] Title is {len(project.metadata.title)} chars (keep <60 chars for US Shorts).")
    if not project.metadata.pinned_comment:
        score -= 5
        notes.append("[Engagement] Missing pinned_comment to drive US comments.")

    # 4. Asset completeness
    missing_v = [s.scene_id for s in project.scenes if not (s.audio_path and (project_dir / s.audio_path).exists())]
    missing_c = [s.scene_id for s in project.scenes if not (s.video_path and (project_dir / s.video_path).exists())]
    if missing_v:
        score -= 25
        notes.append(f"[Audio] Missing voiceovers for scenes: {missing_v}")
    if missing_c:
        score -= 25
        notes.append(f"[Video] Missing clips for scenes: {missing_c}")

    total_dur = sum(s.audio_duration or 0.0 for s in project.scenes)
    score = max(0, score)
    print(f"=== QC Audit: {project.slug} ===")
    print(f"Retention & Production Score: {score}/100")
    print(f"Scenes: {len(project.scenes)} | Spoken Duration: {total_dur:.1f}s | Caption Style: {project.caption_style}")
    if notes:
        print("Recommendations:")
        for n in notes:
            print(f"  - {n}")
    else:
        print("All checks passed! Ready for US YouTube Shorts upload.")


def _cmd_status(args: argparse.Namespace) -> None:
    project, project_dir = load_project(args.project)
    print(f"Project: {project.slug} ({project_dir})")
    print(f"Title:   {project.metadata.title}")
    print(f"Voice:   {project.voice} ({project.tts_engine})")
    print("-" * 72)
    for s in project.scenes:
        a_ok = bool(s.audio_path and (project_dir / s.audio_path).exists())
        i_ok = bool(s.image_path and (project_dir / s.image_path).exists())
        v_ok = bool(s.video_path and (project_dir / s.video_path).exists())
        dur = f"{s.audio_duration:.2f}s" if s.audio_duration else "--"
        rec = f"{s.recommended_clip_seconds}s" if s.recommended_clip_seconds else "--"
        print(
            f"Scene {s.scene_id:02d} [{s.phase:<7}] | "
            f"Voice: {'OK' if a_ok else 'NO'} ({dur:>5} -> {rec:>3}) | "
            f"Img: {'OK' if i_ok else '--'} | Clip: {'OK' if v_ok else 'MISSING'}"
        )
    final_ok = (project_dir / "output" / "final_short.mp4").exists()
    print("-" * 72)
    print(f"Final Short: {'READY -> output/final_short.mp4' if final_ok else 'Not assembled yet'}")


def _cmd_run(args: argparse.Namespace) -> None:
    project, _ = generate_us_script(
        topic=args.topic,
        niche=args.niche,
        target_seconds=args.seconds,
        scene_count=args.scenes,
        visual_style=args.style,
        tts_engine=args.engine,
        voice=args.voice,
        voice_rate=args.rate,
    )
    generate_voiceovers(
        slug_or_path=project.slug,
        engine=args.engine,
        voice=args.voice,
        rate=args.rate,
    )
    generate_visuals(
        slug_or_path=project.slug,
        mode=args.mode,
        resolution=args.resolution,
    )
    if args.mode == "flow":
        print(
            f"\nGoogle Flow checklist ready! Generate clips in Google Flow, then run:\n"
            f"  python -m ytb_flow import-flow {project.slug}\n"
            f"  python -m ytb_flow assemble {project.slug}"
        )
        return

    assemble_short(
        slug_or_path=project.slug,
        bgm=args.bgm,
        bgm_volume=args.bgm_volume,
        no_bgm=args.no_bgm,
        sfx_volume=args.sfx_volume,
        burn_captions=not args.no_captions,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m ytb_flow",
        description="YouTube US Shorts end-to-end workflow (Idea -> Script -> Voice -> Flow/API Visuals -> Final Short)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_voices = sub.add_parser("voices", help="List available US English voice presets")
    p_voices.set_defaults(func=_cmd_voices)

    p_ideate = sub.add_parser("ideate", help="Brainstorm viral US YouTube Shorts ideas (Gemini API)")
    p_ideate.add_argument("niche", help="Topic or niche")
    p_ideate.add_argument("--count", type=int, default=5, help="Number of ideas (default: 5)")
    p_ideate.set_defaults(func=_cmd_ideate)

    p_script = sub.add_parser("script", help="Generate a US Shorts script + visual prompts (Gemini API)")
    p_script.add_argument("topic", help="Video topic or title")
    p_script.add_argument("--niche", default="facts-mystery", help="Channel niche")
    p_script.add_argument("--seconds", type=int, default=45, help="Target duration in seconds (default: 45)")
    p_script.add_argument("--scenes", type=int, default=7, help="Number of scenes (default: 7)")
    p_script.add_argument("--style", default=None, help="Global visual style prompt")
    p_script.add_argument("--engine", default=DEFAULT_TTS_ENGINE, choices=["edge", "gemini"])
    p_script.add_argument("--voice", default=None, help=f"Voice name/alias (default: {DEFAULT_EDGE_VOICE})")
    p_script.add_argument("--rate", default=DEFAULT_VOICE_RATE, help="Edge TTS speed (default: +6%%)")
    p_script.set_defaults(func=_cmd_script)

    p_prep = sub.add_parser("prep", help="One-command prep: generate US voiceover + export Google Flow prompts + pacing check")
    p_prep.add_argument("project", help="Project slug or folder path")
    p_prep.add_argument("--engine", default=None, choices=["edge", "gemini"])
    p_prep.add_argument("--voice", default=None, help="Voice name/alias")
    p_prep.add_argument("--rate", default=None, help="Edge TTS speed (e.g. +6%%)")
    p_prep.set_defaults(func=_cmd_prep)

    p_voice = sub.add_parser("voice", help="Generate per-scene US voiceovers & measure exact timings")
    p_voice.add_argument("project", help="Project slug or folder path")
    p_voice.add_argument("--engine", default=None, choices=["edge", "gemini"])
    p_voice.add_argument("--voice", default=None, help="Voice name/alias")
    p_voice.add_argument("--rate", default=None, help="Edge TTS speed (e.g. +6%%)")
    p_voice.set_defaults(func=_cmd_voice)

    p_visuals = sub.add_parser("visuals", help="Export Google Flow prompts OR generate visuals via API / dry-run")
    p_visuals.add_argument("project", help="Project slug or folder path")
    p_visuals.add_argument(
        "--mode",
        default="flow",
        choices=["flow", "omni", "image", "images-only", "dry-run"],
    )
    p_visuals.add_argument("--resolution", default="720p", choices=["360p", "720p", "1080p", "4k"])
    p_visuals.add_argument("--import-dir", default=None, help="Optional folder of downloaded Flow MP4s to import")
    p_visuals.set_defaults(func=_cmd_visuals)

    p_cs = sub.add_parser("contact-sheet", help="Build 3x3 labeled QC contact sheets for fast low-token Vietnamese diacritic checks")
    p_cs.add_argument("project", help="Project slug or folder path")
    p_cs.add_argument("--cols", type=int, default=3, help="Columns per sheet (default: 3)")
    p_cs.add_argument("--rows", type=int, default=3, help="Rows per sheet (default: 3)")
    p_cs.add_argument("--only-text", action="store_true", help="Include only scenes whose prompt contains text/labels")
    p_cs.set_defaults(func=_cmd_contact_sheet)

    p_import = sub.add_parser("import-flow", help="Auto-import recent Google Flow MP4 downloads into clips/scene_01..XX.mp4")
    p_import.add_argument("project", help="Project slug or folder path")
    p_import.add_argument("--from", dest="source_dir", default=None, help="Source folder (default: ~/Downloads)")
    p_import.add_argument("--since-minutes", type=int, default=60, help="Only include files modified within N minutes (default: 60)")
    p_import.set_defaults(func=_cmd_import_flow)

    p_assemble = sub.add_parser("assemble", help="Sync clips to voiceover, dynamic 3-act BGM, SFX, viral US captions, export final_short.mp4")
    p_assemble.add_argument("project", help="Project slug or folder path")
    p_assemble.add_argument("--bgm", default=None, help="Optional custom BGM track (e.g. don_gian_pentatonic_remix.mp3 or lynhansauremix.mp3)")
    p_assemble.add_argument("--bgm-volume", type=float, default=0.22, help="BGM volume 0.0-1.0 (default: 0.22)")
    p_assemble.add_argument("--no-bgm", action="store_true", help="Disable BGM completely")
    p_assemble.add_argument("--static-bgm", action="store_true", help="Use static BGM file from assets/bgm/ instead of dynamic 3-act score")
    p_assemble.add_argument("--sfx-volume", type=float, default=0.0, help="Volume for original clip ambient SFX (default: 0.0)")
    p_assemble.add_argument("--no-sfx", action="store_true", help="Disable procedural cinematic SFX cues")
    p_assemble.add_argument("--no-captions", action="store_true", help="Skip burning captions into video")
    p_assemble.add_argument("--speed", type=float, default=1.0, help="Overall video/voice pacing multiplier (e.g. 1.32)")
    p_assemble.add_argument("--workers", type=int, default=4, help="Parallel FFmpeg workers for scene rendering (default: 4)")
    p_assemble.add_argument("--meme-volume", type=float, default=0.06, help="Subtle green-screen meme audio level (default: 0.06)")
    p_assemble.add_argument("--keep-temp", action="store_true", help="Keep intermediate FFmpeg files (auto-enables smart cache)")
    p_assemble.set_defaults(func=_cmd_assemble)

    p_qc = sub.add_parser("qc", help="Run US Shorts retention & production readiness audit (0-100 score)")
    p_qc.add_argument("project", help="Project slug or folder path")
    p_qc.set_defaults(func=_cmd_qc)

    p_cc = sub.add_parser("export-capcut", help="Export a voice-synced CapCut PC draft directly into D:\\CapcutDraft\\CapCut Drafts")
    p_cc.add_argument("project", help="Project slug or folder path")
    p_cc.add_argument("--name", default=None, help="Optional custom draft name inside CapCut")
    p_cc.add_argument("--bgm", default=None, help="Optional BGM file path/name")
    p_cc.add_argument("--bgm-volume", type=float, default=0.22, help="BGM volume (default: 0.22)")
    p_cc.set_defaults(func=_cmd_export_capcut)

    p_status = sub.add_parser("status", help="Inspect project readiness (voice, images, clips, final video)")
    p_status.add_argument("project", help="Project slug or folder path")
    p_status.set_defaults(func=_cmd_status)

    p_run = sub.add_parser("run", help="Run full pipeline end-to-end")
    p_run.add_argument("topic", help="Video topic")
    p_run.add_argument("--niche", default="facts-mystery")
    p_run.add_argument("--seconds", type=int, default=45)
    p_run.add_argument("--scenes", type=int, default=7)
    p_run.add_argument("--style", default=None)
    p_run.add_argument("--engine", default=DEFAULT_TTS_ENGINE, choices=["edge", "gemini"])
    p_run.add_argument("--voice", default=None)
    p_run.add_argument("--rate", default=DEFAULT_VOICE_RATE)
    p_run.add_argument("--mode", default="flow", choices=["flow", "omni", "image", "dry-run"])
    p_run.add_argument("--resolution", default="720p", choices=["360p", "720p", "1080p", "4k"])
    p_run.add_argument("--bgm", default=None)
    p_run.add_argument("--bgm-volume", type=float, default=0.22)
    p_run.add_argument("--no-bgm", action="store_true")
    p_run.add_argument("--sfx-volume", type=float, default=0.15)
    p_run.add_argument("--no-captions", action="store_true")
    p_run.set_defaults(func=_cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
