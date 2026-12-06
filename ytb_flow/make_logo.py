"""Generate crisp transparent bottom-right channel logo badge for @don_gian1505 ('ĐƠN GIẢN')."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from .config import ASSETS_DIR

LOGO_PATH = ASSETS_DIR / "branding" / "don_gian_logo.png"


def create_don_gian_logo(out_path: Path = LOGO_PATH) -> Path:
    """Render a crisp 2x-supersampled transparent PNG badge (250x88) for bottom-right corner branding."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Draw at 2x resolution (500x176) and downscale with LANCZOS for ultra-clean edges
    W, H = 500, 176
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Rounded cream-white badge pill with bold black marker border (covers AI watermark cleanly)
    pad = 8
    draw.rounded_rectangle(
        [pad, pad, W - pad, H - pad],
        radius=34,
        fill=(248, 244, 232, 245),  # Warm cream #F8F4E8
        outline=(20, 20, 20, 255),
        width=10,
    )

    # 2. Mini @don_gian1505 round white-headed stickman with neat sky-blue hair (#4AA3DF) on the left
    cx, cy, r = 92, 92, 52
    # White round head
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=8)
    # Neat sky-blue hair cap (#4AA3DF)
    draw.pieslice([cx - r - 2, cy - r - 8, cx + r + 2, cy + 16], start=185, end=355, fill=(74, 163, 223, 255), outline=(20, 20, 20, 255), width=7)
    # Cute tuft wave on hair
    draw.ellipse([cx - 20, cy - r - 10, cx + 26, cy - 22], fill=(74, 163, 223, 255))
    draw.arc([cx - r - 2, cy - r - 8, cx + r + 2, cy + 16], start=185, end=355, fill=(20, 20, 20, 255), width=7)
    # Two simple black dot eyes + cheerful little smile
    draw.ellipse([cx - 22, cy - 4, cx - 10, cy + 10], fill=(20, 20, 20, 255))
    draw.ellipse([cx + 10, cy - 4, cx + 22, cy + 10], fill=(20, 20, 20, 255))
    draw.arc([cx - 16, cy + 12, cx + 16, cy + 32], start=15, end=165, fill=(20, 20, 20, 255), width=6)

    # 3. Bold red 'ĐƠN GIẢN' text + subtle subtitle on the right
    font_paths = [
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
    ]
    font_main = None
    font_sub = None
    for fp in font_paths:
        if fp.exists():
            font_main = ImageFont.truetype(str(fp), 58)
            font_sub = ImageFont.truetype(str(fp), 24)
            break
    if font_main is None:
        font_main = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Crisp black outline + vibrant red fill (#E0302B)
    tx, ty = 166, 36
    draw.text(
        (tx, ty),
        "ĐƠN GIẢN",
        font=font_main,
        fill=(224, 48, 43, 255),
        stroke_width=4,
        stroke_fill=(20, 20, 20, 255),
    )
    draw.text(
        (tx + 4, ty + 74),
        "@don_gian1505",
        font=font_sub,
        fill=(45, 55, 72, 255),
    )

    final_img = img.resize((250, 88), Image.Resampling.LANCZOS)
    final_img.save(str(out_path), "PNG")
    print(f"Created channel logo badge: {out_path} (250x88)")
    return out_path


if __name__ == "__main__":
    create_don_gian_logo()
