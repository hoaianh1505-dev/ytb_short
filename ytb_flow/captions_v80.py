"""
Studio v8.0 Pop-Scale `Lilita One` Captions Engine (`Midnight Hoodie` × @caesarscales Upgrade)
Features:
  - Uses bold rounded `Lilita One` font (`d:/YTB_SHORT/assets/fonts/LilitaOne.ttf`) via FFmpeg `fontsdir`
  - 70ms elastic pop-in scale (`88% -> 100%`) on every 1-2 word chunk
  - Bridges micro-gaps `< 0.40s` so captions NEVER flicker black between words!
  - Automatic `#FF3B3B` Red (danger/horror) & `#FFE033` Gold (numbers/clues) power-word highlights!
  - Clean lower-third placement (`y = 1480` on `1080x1920`) so captions NEVER block faces!
"""

from __future__ import annotations

import re
from pathlib import Path

FONTS_DIR = Path(r"d:\YTB_SHORT\assets\fonts")

DEFAULT_RED = {
    "NEVER", "DON'T", "EXIT", "ZERO", "SHADOW", "EYES", "BACK", "BLACK", "TERROR",
    "EMPTY", "FROZE", "BLOOD", "LOCKED", "TRAP", "WARNING", "HIDE", "FREEZE", "DEAD",
    "CHASING", "CHASED", "VANISHED", "SCREAMED", "SMILING", "BEHIND", "WRONG",
}
DEFAULT_GOLD = {
    "0", "3", "4", "5", "9", "13", "47", "12:00", "12:04", "2:00", "2:14", "3:00",
    "GOLD", "HEADPHONES", "MILES", "LANE", "MILE", "MIDNIGHT", "CCTV", "LIVE", "RULE",
}


def fmt_ass(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = min(99, int(round((sec - int(sec)) * 100)))
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def fmt_srt(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = min(999, int(round((sec - int(sec)) * 1000)))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _style_word(w: str, red_words: set[str], gold_words: set[str]) -> str:
    clean = re.sub(r"[^A-Z0-9:$.,]", "", w.upper()).strip(".,")
    if clean in red_words or w.startswith("$") and False:
        return r"{\c&H3B3BFF&}" + w.upper() + r"{\c&HFFFFFF&}"
    if clean in gold_words or w.startswith("$"):
        return r"{\c&H33E0FF&}" + w.upper() + r"{\c&HFFFFFF&}"
    return w


def build_v80_captions(
    timing: dict,
    ass_path: Path,
    srt_path: Path,
    words_per_chunk: int = 2,
    y_pos: int = 1480,
    extra_red: set[str] | None = None,
    extra_gold: set[str] | None = None,
) -> str:
    """Write Pop-Scale `Lilita One` `.ass` + `.srt` and return ready-to-use FFmpeg `-vf` filter string."""
    red = DEFAULT_RED | (extra_red or set())
    gold = DEFAULT_GOLD | (extra_gold or set())

    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Pop,Lilita One,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,9,4,5,50,50,0,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    words = [w for sh in timing["shots"] for w in sh.get("words", [])]
    chunks = []
    for i in range(0, len(words), words_per_chunk):
        ch = words[i : i + words_per_chunk]
        if ch:
            chunks.append({"s": float(ch[0]["start"]), "e": float(ch[-1]["end"]), "ws": [x["w"] for x in ch]})

    srt_lines = []
    for k, ch in enumerate(chunks):
        s0 = ch["s"]
        # Bridge gaps < 0.40s so captions NEVER flicker black between words!
        if k + 1 < len(chunks) and (chunks[k + 1]["s"] - ch["e"]) < 0.40:
            e0 = max(s0 + 0.08, chunks[k + 1]["s"])
        else:
            e0 = ch["e"] + 0.10
        raw_txt = " ".join(ch["ws"])
        styled_txt = " ".join(_style_word(w, red, gold) for w in ch["ws"])
        pop_tag = rf"{{\pos(540,{y_pos})\fscx88\fscy88\t(0,70,\fscx100\fscy100)}}"
        ass_lines.append(f"Dialogue: 0,{fmt_ass(s0)},{fmt_ass(e0)},Pop,,0,0,0,,{pop_tag}{styled_txt}")
        srt_lines.append(f"{k + 1}\n{fmt_srt(s0)} --> {fmt_srt(e0)}\n{raw_txt}\n")

    ass_path.write_text("\n".join(ass_lines) + "\n", encoding="utf-8")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    ass_esc = ass_path.as_posix().replace(":", r"\:")
    fdir_esc = FONTS_DIR.as_posix().replace(":", r"\:")
    return f"ass='{ass_esc}':fontsdir='{fdir_esc}'"
