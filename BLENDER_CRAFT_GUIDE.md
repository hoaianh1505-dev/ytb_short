# BLENDER 3D CRAFT GUIDE — NÂNG CẤP CHI TIẾT CHUẨN `@RicksClips3000` (RTX 3050)

Tài liệu tổng hợp từ workflow thực tế của các kênh Blender 2D-Stickman-in-3D triệu view để mọi video trong `d:\YTB_SHORT` đều đạt độ chi tiết điện ảnh thay vì khối nhựa đơn giản.

---

## 1. 6 BÍ QUYẾT LÀM CẢNH 3D CHI TIẾT NHƯ STUDIO (KHÔNG BỊ "NHỰA") — ĐÃ ĐỐI CHIẾU `@RicksClips3000` (32M VIEWS)

1. **Ánh sáng HDRI thật + Bóng đổ Tím/Xanh (KHÔNG đen kịt)**:
   - Không dùng nền màu trơn (`Background` đơn sắc). Luôn nạp **HDRI thật** (miễn phí CC0 từ Poly Haven API) + 1 Key Light nắng ấm (`#FFF0D8`) + bóng đổ pha xanh-tím (`#3A3A78` / `#4A55A8`, `pure_black < 0.2%`) + sương mù chiều sâu (`Mist` / `Volumetric`).
2. **Viền mực ĐÚNG CHỖ (Quy tắc 16/18 video `@RicksClips3000`)**:
   - **KHÔNG** vẽ viền đen (Freestyle) lên toàn bộ tường/mặt đất/bầu trời 3D (gây rối mắt).
   - **CHỈ** vẽ viền mực đậm (`#0A0D14` / `#3A2418`) lên **Nhân vật 2D** và **Đạo cụ Hero** để chủ thể bật nổi sắc nét trên nền 3D điện ảnh.
3. **Texture PBR thật + Shader VFX động**:
   - Mặt đường, gỗ, kim loại, đá dùng **PBR texture map** (Diffuse + Roughness + Normal).
   - Dùng **Shader & VFX 3D thật ăn khớp từng giây với lời thoại**: hiệu ứng phát sáng nhiệt (thermal glow), biến dạng vật thể (Curve/Shape Key), khói/hơi nước phụt tai khi tức giận, tia lửa, nổ, camera shake.
4. **Bố cục 3 lớp chiều sâu (Foreground – Midground – Background) + Micro-Details**:
   - **Tiền cảnh**: đạo cụ mờ nhẹ (`Depth of Field` f-stop `2.8–4.0`). **Trung cảnh**: Nhân vật 2D + đạo cụ chính. **Hậu cảnh**: kiến trúc/cột đèn/cảnh quan có parallax.
   - Mọi khối cứng đều có **Bevel** (không để cạnh vuông 90° thô), thêm ốc vít, vạch sơn, sỏi đá, vũng nước phản chiếu.
5. **Nhịp cắt nhanh 1–2 giây/cảnh + Camera "Không Bao Giờ Ngủ" (Chốt theo yêu cầu User)**:
   - **Độ dài video**: Linh hoạt **dưới 3 phút** (không ép cứng thời lượng, kể trọn vẹn & hấp dẫn là được).
   - **Nhịp cảnh**: **1–2 giây/cảnh** (hoặc chuyển động camera đổi góc liên tục mỗi 1–2 giây), kết hợp **Whip-pan/Whip-zoom có Motion Blur**, **Cross-dissolve 5–6 frame**, không bao giờ có cảnh tĩnh chết.
6. **Nhân vật Midnight Hoodie Kid v4 (3D-Toon Khớp 2 Đoạn — KHÔNG BAO GIỜ DÙNG KHỐI DẸT BÌA CÁT-TÔNG!)**:
   - File chuẩn: `d:\YTB_SHORT\assets\blender\midnight_hoodie_rig.py`.
   - **Khối 3D bo tròn thật + Viền mực Inverted-Hull (`SOLIDIFY` flip-normals)**: Đầu cầu 3D, tóc mái nhọn ôm đầu, áo hoodie có mũ trùm sau cổ + logo cyan, tai nghe over-ear vàng-đen có đèn LED cyan, giày high-top đỏ-trắng → xoay góc 360° vẫn tròn trịa, ngầu, sắc nét như hoạt hình 2D.
   - **Khớp tay/chân 2 đoạn thật (Đùi–Gối–Cẳng chân–Cổ chân & Bắp tay–Khuỷu–Cẳng tay)**: Đi bộ/chạy có co gối thật, vung tay gập khuỷu, lắc hông, nghiêng người & squash-and-stretch.
7. **Mix SFX Dày Đặc Khớp Từng Frame Hành Động + Tự Kiểm Tra (Self-QA) Bắt Buộc**:
   - **SFX Foley từng động tác**: tiếng *whoosh* mỗi lần whip-pan/chuyển cảnh, *pop* khi đổi biểu cảm/bốc khói, tiếng vật lý thật (cưa, kim loại, đồng xu, còi, bước chân, *boom* cú twist) + BGM đổi mood theo cao trào + giọng đọc chuẩn `-14 LUFS`.
   - **Self-QA Bắt Buộc**: Render ảnh keyframe kiểm tra từng cảnh → render bản full → **tự xem lại toàn bộ video thành phẩm (hình ảnh + SFX + phụ đề)**, sửa sạch 100% lỗi trước khi gửi bản full cho người dùng!

---

## 2. KHO TÀI NGUYÊN MIỄN PHÍ TỰ ĐỘNG (POLY HAVEN API)

- Endpoint: `https://api.polyhaven.com/assets` (CC0, miễn phí thương mại, không cần API key, chỉ cần `User-Agent`).
- Lưu cache tại `d:\YTB_SHORT\assets\blender\cache\` gồm:
  - `hdri/` (bầu trời ban ngày, chiều tà, phòng studio, đường phố đêm)
  - `textures/` (nhựa đường `asphalt`, bê tông `concrete`, tường gạch `brick`, kim loại `metal`)
  - `models/` (model `.gltf/.glb` miễn phí để trang trí hậu cảnh nhanh)

---

## 3. CẤU HÌNH RENDER TỐI ƯU CHO RTX 3050

- Engine: **Blender 5.3 `BLENDER_EEVEE`**
- Độ phân giải: **`1080 × 1920` (9:16), `30 fps`**
- Samples: **`16–24`** (tốc độ ~0.5–0.8s/frame → cả 1 Short 55 giây ~1650 frame render chỉ mất ~15–20 phút hoàn toàn tự động!)
- Color Management: **`AgX` — `Medium High Contrast`**
- Output từng cảnh `.mp4` (H.264 High) → ghép trực tiếp vào `ytb_flow/assemble.py` để trộn **Voice `vi-VN-NamMinhNeural` (-14 LUFS) + BGM + 50 SFX + Phụ đề đỏ-trắng `storytime` + xuất CapCut**.
