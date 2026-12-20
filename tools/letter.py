"""Lettering for redrawn graphics text, from the project's own MIT VWF font (tools/font_en.py, docs/fonts.md).

    python -X utf8 tools/letter.py measure "Text" [--bold] [--scale N] [--track N]
    python -X utf8 tools/letter.py --selftest

In a group script:  from letter import draw, measure
    draw(img, x, y, "Text", ink=(r,g,b), outline=(r,g,b) or None, shadow=(r,g,b) or None, bold=True, scale=1, track=0)
x, y is the top-left of the ink box (cap top; descenders hang 2*scale px below the 10*scale px cap height).
bold widens every stroke 1 px to the right (+1 px per glyph); outline is a 1*scale px ring (8-neighbour);
shadow is the ink shape offset (+1,+1)*scale under the outline. Only exact palette colours: no antialiasing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import font_en  # noqa: E402

CAP_TOP = 2  # font rows above the cap height


def _glyphs():
    return {c: (adv, rows) for c, adv, rows in font_en._RAW_GLYPHS}


GLYPHS = _glyphs()


def mask(text, bold=False, scale=1, track=0):
    """(set of (x, y) ink pixels at scale 1 with the cap top at y=0, width, height)."""
    pts, x = set(), 0
    for ch in text:
        adv, rows = GLYPHS.get(ch, GLYPHS["?"])
        for y, row in enumerate(rows):
            for cx, c in enumerate(row[:8]):
                if c == "#":
                    pts.add((x + cx, y - CAP_TOP))
                    if bold:
                        pts.add((x + cx + 1, y - CAP_TOP))
        x += adv + (1 if bold else 0) + track
    width = x - 1 - track if text else 0  # drop the last glyph's side bearing
    if scale > 1:
        pts = {(px * scale + i, py * scale + j) for px, py in pts for i in range(scale) for j in range(scale)}
    return pts, width * scale, 12 * scale


def measure(text, bold=False, scale=1, track=0):
    return mask(text, bold, scale, track)[1]


def draw(img, x, y, text, ink, outline=None, shadow=None, bold=True, scale=1, track=0):
    pts, w, h = mask(text, bold, scale, track)
    put = img.putpixel
    W, H = img.size
    ring = set()
    if outline is not None:
        r = scale
        ring = {(px + dx, py + dy) for px, py in pts for dx in range(-r, r + 1) for dy in range(-r, r + 1)} - pts
    if shadow is not None:
        for px, py in pts | ring:
            q = (px + scale, py + scale)
            if q not in pts and q not in ring and 0 <= x + q[0] < W and 0 <= y + q[1] < H:
                put((x + q[0], y + q[1]), shadow)
    for px, py in ring:
        if 0 <= x + px < W and 0 <= y + py < H:
            put((x + px, y + py), outline)
    for px, py in pts:
        if 0 <= x + px < W and 0 <= y + py < H:
            put((x + px, y + py), ink)
    return w


def selftest():
    from PIL import Image
    assert measure("A") > 0 and measure("AA", bold=True) == 2 * measure("A", bold=True) + 1
    assert measure("Hi", scale=2) == 2 * measure("Hi")
    img = Image.new("RGB", (40, 20))
    draw(img, 2, 2, "Hi", (255, 255, 255), outline=(0, 0, 255))
    colours = {img.getpixel((x, y)) for x in range(40) for y in range(20)}
    assert colours == {(0, 0, 0), (255, 255, 255), (0, 0, 255)}, colours
    print("letter selftest ok")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        raise SystemExit(selftest())
    if a[:1] == ["measure"]:
        opt = lambda f, d: int(a[a.index(f) + 1]) if f in a else d  # noqa: E731
        print(measure(a[1], "--bold" in a, opt("--scale", 1), opt("--track", 0)))
        raise SystemExit(0)
    print(__doc__)
