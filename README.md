# Studio v8.4 — `@RicksClips3000`-Style 3D YouTube Shorts Pipeline (`Blender 5.3` + `Kokoro TTS` + `Lilita One`)

End-to-end automated 9:16 animated YouTube Shorts pipeline featuring **20 `@RicksClips3000`-style 3D-toon characters**, **Blender 5.3 EEVEE Raytracing PBR worlds**, **First-Person POV & 3D Cutaway cinematography**, **Kokoro `am_michael` voiceover**, **Twist Music Drop `-14 LUFS` audio mastering**, **Pop-Scale `Lilita One` captions**, and **automated QA (`qa_video.mjs` + `qa_motion`)**.

![20-Cast Studio v8.4 Character Roster](assets/blender/characters/roster_v84_20cast.jpg)

---

## What's Included in This Repo
- **`AGENTS.md`** — Complete hard workspace rules (**Studio v8.4**, audited directly from Top 10 Popular `@RicksClips3000` Shorts: 36M → 12M views) + `.agents/skills/` + `RULEBOOK.md`.
- **`assets/blender/character_roster_v80.py` + `roster_v80.blend`** — 20 ready-to-spawn `@RicksClips3000`-silhouette characters (8 Modern + 12 Medieval/Historical) with 13 signature expressions (`smug_half`, `clenched_grin`, `wink_smug`, `wide_grin`, `shock`, `shout`, `peaceful`...) and C2-smooth 1-frame Quadratic-Bezier animation (zero moonwalking!).
- **`assets/blender/studio_v65_ultra.py`, `studio_v80_fx.py`, `shared_vault.py`** — EEVEE Raytracing setup, 2K HDRI loader, 4–6 map Poly Haven PBR material loader, dynamic camera (`animate_cam_dynamic`), volumetric sunbeams, 3D dust motes, 3D inked `!`/`?` marks, and shared vault helpers.
- **`ytb_flow/` & `animated-shorts/scripts/`** — Kokoro TTS (`voice.mjs`), guarded `-58 dB` silence tightener (`tighten_voice.py`), `Lilita One` pop-scale caption burner (`captions_v80.py`), and dual automated QA (`qa_video.mjs` + `qa_motion.py`).
- **`assets/fonts/LilitaOne.ttf`, `assets/bgm/`, `assets/sfx/`** — Font, rotated BGM library, and physical foley SFX pack.
- **`projects/demo_v84_medieval_10s/`** — Complete working 10-second reference demo (`render_demo_v84.py`, `assemble_demo_v84.py`, `make_textures_demo_v84.py`, and final `output/demo_v84_10s.mp4`).

---

## Quick Setup (3 Steps)

### 1. Prerequisites
Install on Windows:
- **Blender 5.x** (5.0–5.3, default path `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`)
- **Python 3.11+** (`pip install -r requirements.txt`)
- **Node.js 18+** (`cd animated-shorts && npm install`)
- **FFmpeg** on system `PATH`

### 2. Clone & Auto-Download Free CC0 3D Library (Poly Haven)
Clone into `d:\YTB_SHORT` (recommended so all default paths match out of the box, or ask your AI agent to update paths to your folder):

```powershell
git clone https://github.com/hoaianh1505-dev/ytb_short.git d:\YTB_SHORT
cd d:\YTB_SHORT
pip install -r requirements.txt
cd animated-shorts; npm install; cd ..

# Auto-download free CC0 Poly Haven 3D models, 4-6 map PBR textures & 2K HDRIs (~6 GB):
python assets\blender\harvest_mega_library.py
python assets\blender\expand_shared_vault_v84.py
```

### 3. Prompt Your AI Agent
Open `d:\YTB_SHORT` in your AI coding agent and send:
> *"Đọc kỹ `AGENTS.md`, `assets/reference_skills/caesar_ricksclips_kit/ricksclips-style/RULEBOOK.md`, và xem mẫu `projects/demo_v84_medieval_10s/render_demo_v84.py`. Từ giờ mọi video Short làm theo đúng chuẩn Studio v8.4 trong `AGENTS.md` (luôn thống nhất ngữ cảnh trước khi dựng và render)."*
