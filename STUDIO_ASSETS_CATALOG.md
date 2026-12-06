# US ANIMATED SHORTS STUDIO — KHO TÀI NGUYÊN & NÂNG CẤP (`d:\YTB_SHORT`)

## 1. 10 Bài Nhạc Nền US Storytime (0% Bản Quyền, -16 LUFS, 65s/bài) — `d:\YTB_SHORT\assets\bgm\`
| File | BPM / Mood | Hợp với loại truyện |
| :--- | :--- | :--- |
| `us_mystery_pizzicato.mp3` | 106 BPM (Dm) | Kể chuyện bí ẩn, rình rập kiểu `@RicksClips3000` |
| `us_dark_twist_thriller.mp3` | 96 BPM (Cm) | Kinh dị nhẹ, cánh cửa bí ẩn, Plot Twist rợn gáy |
| `us_clever_heist_groove.mp3` | 116 BPM (Am) | Lách luật thông minh, kiếm tiền, karma hài hước |
| `us_lofi_midnight_story.mp3` | 88 BPM (Fm) | Tâm sự đêm khuya, bí mật gia đình, twist trầm |
| `us_epic_escalation_pulse.mp3` | 122 BPM (Em) | "What If" cao trào, nhịp cắt siêu nhanh 34+ cảnh |
| `us_detective_noir_jazz.mp3` | 92 BPM (Gm) | Điều tra, phá án, lần theo manh mối |
| `us_funny_chaos_bounce.mp3` | 128 BPM (C) | Hài lầy lội, tình huống oái oăm bất ngờ |
| `us_sci_fi_glitch_mystery.mp3` | 112 BPM (F#m) | Vòng lặp thời gian, máy bán hàng kỳ lạ, glitch thực tại |
| `us_heartbeat_countdown.mp3` | 132 BPM (Dm) | Chạy đua với thời gian (11:59 PM), đếm ngược căng thẳng |
| `us_emotional_piano_reveal.mp3` | 78 BPM (Bb) | Plot Twist cảm động, nhân văn cuối video |

## 2. Engine Đồ Họa Đã Nâng Cấp (`d:\YTB_SHORT\animated-shorts\src\engine\`)
- **`draw.ts`**: Mascot độc quyền **Midnight Hoodie Kid** (áo hoodie tay dày, quần jean dày, giày sneaker đế trắng, tai nghe vàng đeo cổ, tóc mái rối highlight, bóng tiếp xúc, `talk: true` nhép miệng).
- **`gltf.tsx`**: `<GltfProp />` nạp thẳng model 3D thật (`.glb`/`.gltf`) vào Three.js + Remotion (tự `delayRender`/`continueRender`, đổ bóng thật).
- **`detail_kit.tsx`**: `<VolumetricLightShaft />` (tia sáng xuyên cửa sổ), `<StreetPuddle />` (vũng nước mưa phản chiếu), `<USMailbox />`, `<ParkedCar />`, `<Bookshelf />` (kệ sách nhiều màu), `<ComicBadge />` (`!`/`?` pop-in trên đầu nhân vật).
- **`fx.tsx`**: `<RainStreaks />`, `<DustMotes />`, `<StylizedTree />`, `<MacroCashAndKey />`, `<MacroClockTick />`, `<MacroDeadboltLock />`.

## 3. Kho Tài Nguyên & Skill Đã Tải Về Máy (`d:\YTB_SHORT\assets\`)
- **8.120+ Model 3D CC0 (Kenney + Quaternius) + Poly Haven 2K HDRI/PBR/GLTF:** `assets/blender/library/`
- **5 Bộ Skill & Open-Source Reference Repos:**
  1. `assets/reference_skills/henrysstudiox/` (`animated-shorts-skill.zip` — Three.js + Remotion + Kokoro)
  2. `assets/reference_skills/thewealthyai/` (`animated-story-video.skill.zip` + 13-page Master Prompts PDF)
  3. `assets/reference_skills/github_repos/mromidev_claude-animated-shorts/` (`STYLE_BIBLE.md` + QA frame sheets)
  4. `assets/reference_skills/github_repos/thuann-vn_claude-3d-animated-shorts/` (3D Three.js post-processing + props + stickrig)
  5. `assets/reference_skills/github_repos/uxfreak_walking-characters-remotion/` (walk-cycle & multi-environment Remotion kit)


## 6. Bộ 18 Model 3D `.glb` Self-Contained (Poly Haven CC0 — Đã Nén Sẵn Texture Cho Three.js)
Thư mục: `d:\YTB_SHORT\animated-shorts\public\models\glb\` (nạp trực tiếp 1 dòng bằng `<GltfProp src="models/glb/<name>.glb" />`):
- **Nội thất & Phòng ở**: `Sofa_01.glb`, `ArmChair_01.glb`, `WoodenChair_01.glb`, `Rockingchair_01_1k.glb`, `WoodenTable_01_1k.glb`, `SchoolDesk_01.glb`, `Shelf_01.glb`, `book_encyclopedia_set_01.glb`
- **Đạo cụ Storytime / Plot-Twist**: `alarm_clock_01.glb`, `Television_01.glb`, `Camera_01.glb`, `WetFloorSign_01.glb`, `Lantern_01_1k.glb`, `metal_tool_chest_1k.glb`, `Barrel_01_1k.glb`, `CheeseBox_01_1k.glb`, `boulder_01_1k.glb`, `cannon_01_1k.glb`

## 7. Bộ 12 Hiệu Ứng Âm Thanh SFX Chuyên Dụng Cho Shorts (Không Bản Quyền)
Thư mục: `d:\YTB_SHORT\assets\sfx\` & `d:\YTB_SHORT\animated-shorts\public\sfx\` (nạp 1 dòng bằng `<Sfx cue="..." volume={0.7} />` từ `src/engine/sfx.tsx`):
- `whoosh_fast.mp3` (chuyển cảnh Whip-Slide), `boom_twist.mp3` (bass drop cú twist), `pop_badge.mp3` (sticker `?`/`!` bật nảy), `cash_chime.mp3` (tiền/xu), `lock_click.mp3` (khóa cửa), `door_creak.mp3` (cửa kẽo kẹt), `heartbeat.mp3` (nhịp tim hồi hộp), `alarm_beep.mp3` (báo động đỏ), `glitch_zap.mp3` (nhiễu điện), `thunder_boom.mp3` (sấm sét), `clock_tick.mp3` (đồng hồ tích tắc), `ding_reveal.mp3` (phát hiện manh mối).

## 8. Nâng Cấp Engine Đồ Họa & Thumbnail (`animated-shorts/src/`)
- `src/engine/cinema_fx.tsx`: `<ShakeWrap />` (rung máy theo xung lực khi có cú sốc/twist) & `<CinemaOverlay mode="alarm"|"glitch"|"vignette"|"flash" />` (chớp sáng, báo động đỏ, nhiễu CRT, tối viền điện ảnh).
- `src/engine/sfx.tsx`: Helper đồng bộ SFX theo đúng khung hình cắt cảnh.
- `src/branding/ThumbKit.tsx`: Template `<ViralThumbOverlay />` xuất Thumbnail `cover_frame.jpg` có tiêu đề lớn + khung badge đỏ hút click cho mọi tập mới.


## 9. Bản Nâng Cấp Studio v3.0 (Nhân Vật Biểu Cảm + Phụ Đề Power-Word + Bối Cảnh Động + 38 GLB)
- **Kho 38 Model `.glb` Self-Contained** (`public/models/glb/`): Đã bổ sung thêm 20 model Poly Haven CC0 (`Chandelier_01/02/03`, `GothicBed_01`, `GothicCabinet_01`, `GothicCommode_01`, `ClassicConsole_01`, `ClassicNightstand_01`, `CoffeeCart_01`, `CoffeeTable_01`, `BarberShopChair_01`, `GreenChair_01`, `SchoolChair_01`, `Ottoman_01`, `Megaphone_01`, `WoodenTable_02/03`, `adjustable_wrench`, `all_purpose_cleaner`, `ammo_box`).
- **Biểu cảm & Đạo cụ cầm tay nhân vật (`src/engine/draw.ts`)**:
  - Thêm 4 đạo cụ cầm tay: `phone` (điện thoại phát sáng), `flashlight` (đèn pin chiếu tia sáng), `cash` (xấp tiền `$` xanh), `key` (chìa khóa đồng).
  - Thêm 2 hiệu ứng cảm xúc anime/cartoon động: `sweat: true` (giọt mồ hôi xanh trượt xuống trán khi lo lắng) và `shock: true` (tia sốc vàng bung quanh đầu lúc ăn plot-twist).
- **Phụ đề Viral Tự Động Đổi Màu (`src/engine/Captions.tsx`)**:
  - Tự động bật **Đỏ rực (`#ff3b3b`) + IN HOA** cho các từ nguy hiểm/cấm kỵ (`NEVER`, `DON'T`, `RULE`, `MIDNIGHT`, `VANISHES`, `BLOOD`, `LOCKED`, `WARNING`, `TRAP`...) và **Vàng rực (`#ffe033`)** cho con số/tiền bạc (`$10,000`, `JACKPOT`, `TOMORROW`, `FLOOR 13`...).
- **Bộ Bối Cảnh 3D Động (`src/engine/env_kit.tsx`)**:
  - `<NeonSign />` (biển đèn neon chớp nháy điện tử: `OPEN 24/7`, `GAS`, `FLOOR 13`...), `<GroundMist />` (sương mù mặt đất trôi lững lờ), `<FlashlightCone />` (chùm đèn pin quét ngang hành lang tối), `<SirenLight />` (đèn còi cảnh sát xanh-đỏ chớp luân phiên).


## 10. Bản Nâng Cấp Sâu Studio v5.0 (Core Shader HDR Bloom + 231 GLB Auto-Fit + Multi-Voice TTS + Modular Room Kit)
- **Tổng kho 231 Model `.glb` Tự Căn Sàn & Chiều Cao (`<KitProp />` & `<GltfProp />`)**:
  - `public/models/kenney/` (**140 model nội thất/kiến trúc Kenney CC0**): `bedDouble`, `bedSingle`, `desk`, `computerScreen`, `laptop`, `kitchenFridge`, `kitchenMicrowave`, `loungeSofa`, `televisionModern`, `televisionVintage`, `stairs`, `wallDoorway`, `wallWindow`, `pottedPlant`, `trashcan`, `speaker`, `washer`, `toilet`, `rugRectangle`, `bookcaseClosedWide`, `ceilingFan`...
  - `public/models/kaykit/` (**53 model hoạt hình stylized KayKit CC0**): `armchair`, `bed_double_A`, `cabinet_medium_decorated`, `couch_pillows`, `lamp_standing`, `lamp_table`, `pictureframe_large_A`, `cactus_medium_A`, `book_set`...
  - `public/models/glb/` (**38 model Poly Haven CC0**): `WetFloorSign_01`, `Television_01`, `alarm_clock_01`, `Chandelier_01/02/03`, `GothicBed_01`, `CoffeeCart_01`, `Megaphone_01`, `ammo_box`...
  - Đã sửa triệt để lỗi race-condition React/R3F trong `src/engine/gltf.tsx` + thêm tự động đo `Box3` đặt sát mặt sàn (`y = 0`) và chuẩn hóa chiều cao thực tế qua `fitHeight`.
- **Nâng cấp Shader Gốc `src/engine/Stage.tsx`**:
  - Thêm **HDR Highlight Bloom (`look.bloom`)** tỏa quầng sáng mềm quanh đèn neon, màn hình, cửa sổ ấm.
  - Đổi viền mực sang **Nâu Espresso Ấm (`#221514`)** chuẩn `@RicksClips3000`.
  - Bổ sung `ease: "burst"` (vọt nhanh đầu cú lia, hãm mượt cuối cú), `fov -> fovTo` (Dolly-Zoom Vertigo), `rollFrom -> rollTo` (nghiêng máy 3D thật), và bầu trời vẽ tay sao/mây `look.skyPreset: "night" | "storm" | "dusk" | "day"`.
- **Đổ bóng 2.5D Cel-Crescent cho Nhân vật (`src/engine/draw.ts`)**: Đầu trắng có bóng khuyết tím-xám mềm dưới cằm + viền rim-light vàng ấm góc trên trái giúp nhân vật nổi khối rõ rệt.
- **Engine Lồng Tiếng Đa Nhân Vật Tốc Độ Cao (`scripts/voice.mjs`)**: Hỗ trợ đổi giọng theo từng câu thoại (`am_michael` người dẫn, `am_adam` ông chủ trầm, `am_fenrir` cảnh sát/người lạ, `af_heart` giọng nữ) + bộ nhớ đệm từ vựng giúp tốc độ tổng hợp nhanh gấp 3–5 lần + cắt sát đuôi (`0.02s`) cho vòng lặp vô cực.
- **Bộ Dựng Phòng Kiến Trúc (`src/engine/room_kit.tsx`)**: `<InteriorRoom />` tự dựng sàn gỗ, phào chân tường, phào trần, xà gỗ, đèn thả trần, giấy dán tường sọc cổ điển và cửa sổ tia nắng chỉ trong 1 dòng lệnh.
