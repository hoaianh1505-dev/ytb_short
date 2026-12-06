"""Generate crisp `@RicksClips3000`-style comedic medieval signage & cutaway textures for the 10s v8.4 Demo."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"d:\YTB_SHORT\projects\demo_v84_medieval_10s\tex")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    cands = [
        r"d:\YTB_SHORT\assets\fonts\LilitaOne.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, text: str, y: int, w: int, font, fill, stroke_w: int = 0, stroke_fill="#1C1412"):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    draw.text(((w - tw) // 2, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def make_turnip_sign():
    w, h = 1024, 384
    img = Image.new("RGB", (w, h), "#5C3A21")
    d = ImageDraw.Draw(img)
    # Wood plank seams & weathered grain bands
    for y in range(0, h, 96):
        d.rectangle([0, y, w, y + 6], fill="#382112")
    d.rectangle([16, 16, w - 16, h - 16], outline="#D4A359", width=12)
    d.rectangle([30, 30, w - 30, h - 30], outline="#24150B", width=6)
    draw_centered(d, "YE OLDE TURNIP SHOP", 64, w, get_font(84), "#FFF4D6", stroke_w=8, stroke_fill="#1C1412")
    draw_centered(d, "FRESH MUD  •  NO WITCHES", 215, w, get_font(54), "#F5C242", stroke_w=6, stroke_fill="#1C1412")
    img.save(OUT / "sign_turnip_shop.png")


def make_tax_notice():
    w, h = 640, 800
    img = Image.new("RGB", (w, h), "#E8D5A7")
    d = ImageDraw.Draw(img)
    d.rectangle([18, 18, w - 18, h - 18], outline="#4A321C", width=10)
    d.rectangle([36, 36, w - 36, h - 36], outline="#8B2222", width=5)
    draw_centered(d, "ROYAL DECREE", 72, w, get_font(68), "#8B1A1A", stroke_w=3, stroke_fill="#24150B")
    draw_centered(d, "1348 A.D.", 162, w, get_font(48), "#3D2614")
    d.line([90, 240, w - 90, 240], fill="#4A321C", width=6)
    draw_centered(d, "GLOWING", 290, w, get_font(78), "#1C1412")
    draw_centered(d, "STICKS", 385, w, get_font(78), "#1C1412")
    draw_centered(d, "TAXED 500%", 525, w, get_font(76), "#C92020", stroke_w=4, stroke_fill="#1C1412")
    draw_centered(d, "- BY ORDER OF KING", 660, w, get_font(38), "#4A321C")
    img.save(OUT / "sign_tax_notice.png")


def make_royal_banner():
    w, h = 1024, 420
    img = Image.new("RGB", (w, h), "#7A1220")
    d = ImageDraw.Draw(img)
    d.rectangle([18, 18, w - 18, h - 18], outline="#F2C12E", width=16)
    d.rectangle([42, 42, w - 42, h - 42], outline="#24150B", width=6)
    draw_centered(d, "ROYAL THRONE HALL", 78, w, get_font(86), "#FFE373", stroke_w=8, stroke_fill="#1C1412")
    draw_centered(d, "YEAR 1348  •  STRICTLY NO MAGIC", 232, w, get_font(52), "#FFF9EB", stroke_w=6, stroke_fill="#1C1412")
    img.save(OUT / "sign_royal_court.png")


def make_battery_1pct():
    w, h = 800, 420
    img = Image.new("RGB", (w, h), "#0E1016")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([55, 65, 690, 355], radius=28, outline="#E6EBF5", width=16)
    d.rounded_rectangle([692, 145, 748, 275], radius=12, fill="#E6EBF5")
    # Single critical red 1% bar!
    d.rounded_rectangle([85, 95, 165, 325], radius=12, fill="#FF2424")
    draw_centered(d, "1%", 125, w + 40, get_font(165), "#FF3333", stroke_w=8, stroke_fill="#220505")
    img.save(OUT / "battery_1pct_hud.png")


if __name__ == "__main__":
    make_turnip_sign()
    make_tax_notice()
    make_royal_banner()
    make_battery_1pct()
    print("[TEX] Generated 4 crisp medieval demo textures in", OUT)
