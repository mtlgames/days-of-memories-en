"""Pilot redraw (main thread): DoM1 location banner 01 (通学路). Template for group scripts tools/gfx_<group>.py.

    python -X utf8 tools/gfx.py render work/gfx/orig/eplace1_01.png infodom1/eplace_01_bg_eplace_01c.bin \
        --screen infodom1/eplace_01_bg_eplace_01s.bin --w 10 --pal infodom1/map_ue_p_map_ue.bin
    python -X utf8 tools/gfx_pilot.py      -> gfx/out/pilot/eplace1_01.png (manifest row group "pilot")
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402


def banner(orig_png, text, out_png):
    img = Image.open(orig_png).convert("RGB")
    W, H = img.size
    # paper = the commonest colour in the left/right 3 px margins; ink/outline = the two commonest inside the text box
    edge = Counter(img.getpixel((x, y)) for y in range(H) for x in list(range(3)) + list(range(W - 3, W)))
    paper = edge.most_common(1)[0][0]
    inner = Counter(img.getpixel((x, y)) for y in range(3, H - 3) for x in range(3, W - 3))
    ink_cols = [c for c, _ in inner.most_common() if c != paper]
    outline, ink = ink_cols[0], ink_cols[1]  # heavy JP lettering: the outline ring outnumbers the fill
    if sum(ink) < sum(outline):
        ink, outline = outline, ink
    for y in range(H):
        for x in range(W):
            if img.getpixel((x, y)) != paper:
                img.putpixel((x, y), paper)
    w = measure(text)
    draw(img, (W - w) // 2, (H - 10) // 2, text, ink, outline=outline, bold=False)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return w


if __name__ == "__main__":
    print(banner(ROOT / "work/gfx/orig/eplace1_11.png", "Apartment", ROOT / "gfx/out/pilot/eplace1_11.png"))
