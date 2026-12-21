"""HUD graphics (group hud): stat gauge badges (STR/INT/ANG), weekday sprites, DoM3 time-of-day sprites, "Afterward".

    python -X utf8 tools/gfx_hud.py   -> gfx/out/hud/<name>.png, gfx/hud.tsv, gfx/hud.manifest.tsv
Originals: work/gfx/orig/{gauge_bg_gauges,infobarobj(cols 4),infobar3obj(cols 4),infobar_after_obj(cols 8)}.png
Also holds the shared helpers used by tools/gfx_config.py.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, mask, measure  # noqa: E402

ORIG = ROOT / "work/gfx/orig"


def near(a, b, t=30):
    return sum(abs(p - q) for p, q in zip(a, b)) <= t


def wipe(img, rect, fill, t=30, grow=1):
    """Inside rect (x0,y0,x1,y1 inclusive) set every pixel that is not near `fill`, and its neighbours, to `fill`."""
    x0, y0, x1, y1 = rect
    hit = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if not near(img.getpixel((x, y)), fill, t)}
    for x, y in hit:
        for dx in range(-grow, grow + 1):
            for dy in range(-grow, grow + 1):
                if x0 <= x + dx <= x1 and y0 <= y + dy <= y1:
                    img.putpixel((x + dx, y + dy), fill)
    return hit


def rowfill(img, rect, refx):
    """Each row of rect (inclusive) takes the colour of the clean pixel at refx (x, x+1: keeps a 2 px dither) in that row."""
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 1):
        cols = [img.getpixel((refx + i, y)) for i in (0, 1)]
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), cols[(x - refx) % 2])


def colfill(img, rect, ysrc):
    """Each column of rect takes the pixel at row ysrc (a clean row above/below the text); ysrc(y) -> row."""
    x0, y0, x1, y1 = rect
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            img.putpixel((x, y), img.getpixel((x, ysrc(y))))


def text_box(img, rect, fill, t=30):
    x0, y0, x1, y1 = rect
    pts = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if not near(img.getpixel((x, y)), fill, t)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def put(img, cx, cy, text, ink, outline=None, halo=None, bold=False, track=0, scale=1):
    """Text whose ink box is centred on (cx, cy); optional 1 px outline and a second 1 px halo ring."""
    w = measure(text, bold, scale, track)
    x, y = cx - w // 2, cy - 5 * scale
    if halo is not None:
        pts, _, _ = mask(text, bold, scale, track)
        r1 = {(px + dx, py + dy) for px, py in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        r2 = {(px + dx, py + dy) for px, py in r1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        for px, py in r2:
            if 0 <= x + px < img.width and 0 <= y + py < img.height:
                img.putpixel((x + px, y + py), halo)
    draw(img, x, y, text, ink, outline=outline, bold=bold, track=track, scale=scale)
    return w


def get_sprite(sheet, cols, t0, w, h):
    s = Image.new("RGB", (w * 8, h * 8))
    for i in range(w * h):
        t = t0 + i
        s.paste(sheet.crop(((t % cols) * 8, (t // cols) * 8, (t % cols) * 8 + 8, (t // cols) * 8 + 8)), ((i % w) * 8, (i // w) * 8))
    return s


def put_sprite(sheet, cols, t0, w, h, s):
    for i in range(w * h):
        t = t0 + i
        sheet.paste(s.crop(((i % w) * 8, (i // w) * 8, (i % w) * 8 + 8, (i // w) * 8 + 8)), ((t % cols) * 8, (t // cols) * 8))


def check(img, name, *cols):
    have = set(img.getdata())
    for c in cols:
        assert c in have, (name, c)


def main():
    out = ROOT / "gfx/out/hud"
    out.mkdir(parents=True, exist_ok=True)
    tsv, man = [], []

    def save(img, n, jp, en, char, screen, pal, w, cols):
        img.save(out / f"{n}.png")
        tsv.append(f"{n}.png\t{jp}\t{en}")
        man.append(f"hud\tgfx/out/hud/{n}.png\t{char}\t{screen}\t{pal}\t{w}\t8\t0\t{cols}")

    # gauge: 武/知/怒 badges -> STR/INT/ANG (white letters, dark outline), badge colour restored flat
    # Circle badges span x=17..38 (centre cx=27.5), y=16*i+1..16*i+14.
    img = Image.open(ORIG / "gauge_bg_gauges.png").convert("RGB")
    for i, (en, fill) in enumerate((("STR", (16, 104, 248)), ("INT", (248, 240, 16)), ("ANG", (240, 8, 0)))):
        wipe(img, (19, 16 * i + 1, 37, 16 * i + 14), fill, t=20)
        put(img, 28, 16 * i + 8, en, (248, 248, 248), outline=(48, 48, 48), track=-1)
    save(img, "gauge", "武 / 知 / 怒", "STR / INT / ANG", "gauge_bg_gaugec.bin", "gauge_bg_gauges.bin", "gauge_p_gauge.bin", 32, 0)

    # weekdays: 32x16 sprites at tile rows 20.. (cols 4): Mon..Sat blue, Sun red
    img = Image.open(ORIG / "infobarobj.png").convert("RGB")
    G = (0, 248, 0)
    days = [("Mon", "月"), ("Tue", "火"), ("Wed", "水"), ("Thu", "木"), ("Fri", "金"), ("Sat", "土"), ("Sun", "日")]
    for k, (en, jp) in enumerate(days):
        t0 = (20 + 2 * k) * 4
        s = Image.new("RGB", (32, 16), G)
        red = en == "Sun"
        ink, o1, halo = ((248, 216, 216), (104, 0, 0), (224, 160, 128)) if red else ((56, 200, 248), (8, 8, 104), (176, 160, 168))
        put(s, 16, 8, f"({en})", ink, outline=o1, halo=halo)
        put_sprite(img, 4, t0, 4, 2, s)
        tsv.append(f"infobarobj.png\t({jp})\t({en})")
    check(img, "infobarobj", (56, 200, 248), (8, 8, 104), (176, 160, 168), (248, 216, 216), (104, 0, 0), (224, 160, 128))
    img.save(out / "infobarobj.png")
    man.append("hud\tgfx/out/hud/infobarobj.png\tinfobarobj.nbfcn\t\tinfobarobj.nbfpn\t0\t8\t0\t4")

    # DoM3 time of day: 5 kanji sprites 32x32 (tiles 0..79, cols 4) + shared tail 64x32 (tiles 80..111), both drawn
    # at screen (172, 0). Extract the game's own 16x16 blue digits (0..9) from infobarobj.png and snap them to
    # infobar3obj's palette so 8:00 / 12:00 / 14:00 / 16:00 / 20:00 match "7/ 1" height (y=4..19) and styling!
    img = Image.open(ORIG / "infobar3obj.png").convert("RGB")
    pal3 = sorted(set(img.getdata()) - {G})
    digits_src = Image.open(ORIG / "infobarobj.png").convert("RGB")

    def snap3(c):
        return min(pal3, key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2)

    def get_digit(d):
        # Each digit d (0..9) in infobarobj.png (cols=4) is 2 tile rows: tiles [8*d, 8*d+1] top 16x8, [8*d+2, 8*d+3] bottom 16x8
        sp = Image.new("RGB", (16, 16), G)
        sp.paste(digits_src.crop((0, d * 16, 16, d * 16 + 8)), (0, 0))
        sp.paste(digits_src.crop((16, d * 16, 32, d * 16 + 8)), (0, 8))
        xs = [x for y in range(16) for x in range(16) if sp.getpixel((x, y)) != G]
        x0, x1 = min(xs), max(xs)
        out_d = Image.new("RGB", (x1 - x0 + 1, 16), G)
        for y in range(16):
            for x in range(x0, x1 + 1):
                c = sp.getpixel((x, y))
                if c != G:
                    out_d.putpixel((x - x0, y), snap3(c))
        return out_d

    digs = {str(d): get_digit(d) for d in range(10)}

    def paste_opaque(dst, src, ox, oy):
        for y in range(src.height):
            for x in range(src.width):
                c = src.getpixel((x, y))
                if c != G and 0 <= ox + x < dst.width and 0 <= oy + y < dst.height:
                    dst.putpixel((ox + x, oy + y), c)

    # Hour sprites (right-aligned to x=25 inside 32x32 so 1-digit "8" and 2-digit "12".."20" meet the shared ":00" cleanly)
    times = [("辰", "8", "8:00"), ("午", "12", "12:00"), ("未", "14", "14:00"), ("申", "16", "16:00"), ("戌", "20", "20:00")]
    for k, (jp, hr, label) in enumerate(times):
        s = Image.new("RGB", (32, 32), G)
        kerning = -1
        total_w = sum(digs[ch].width for ch in hr) + kerning * (len(hr) - 1)
        x = 26 - total_w
        for ch in hr:
            paste_opaque(s, digs[ch], x, 4)
            x += digs[ch].width + kerning
        put_sprite(img, 4, 16 * k, 4, 4, s)
        tsv.append(f"infobar3obj.png\t{jp}の刻\t{label}")

    # Shared tail sprite (64x32 at tiles 80..111): bold ":" at x=27..30 + "00" at x=31..55, y=4..19
    tail = Image.new("RGB", (64, 32), G)
    # Colon dots matching the digit ink/outline/halo
    colon = Image.new("RGB", (6, 16), G)
    INK3, OUT3, HALO3 = (72, 216, 248), (8, 16, 88), (184, 168, 192)
    dot_pts = {(x, y) for cy in (5, 11) for x in (2, 3) for y in (cy, cy + 1)}
    r1 = {(x + dx, y + dy) for x, y in dot_pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - dot_pts
    r2 = {(x + dx, y + dy) for x, y in r1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - r1 - dot_pts
    for pts, col in ((r2, HALO3), (r1, OUT3), (dot_pts, INK3)):
        for x, y in pts:
            if 0 <= x < 6 and 0 <= y < 16:
                colon.putpixel((x, y), col)
    paste_opaque(tail, colon, 26, 4)
    d0 = digs["0"]
    paste_opaque(tail, d0, 32, 4)
    paste_opaque(tail, d0, 32 + d0.width - 1, 4)
    put_sprite(img, 4, 80, 8, 4, tail)
    check(img, "infobar3obj", (72, 216, 248), (8, 16, 88), (184, 168, 192))
    img.save(out / "infobar3obj.png")
    man.append("hud\tgfx/out/hud/infobar3obj.png\tinfobar3obj.nbfcn\t\tinfobar3obj.nbfpn\t0\t8\t0\t4")

    # それから -> Afterward: A = 64x32 (tiles 0..31), B = 32x32 (tiles 32..47), side by side
    img = Image.open(ORIG / "infobar_after_obj.png").convert("RGB")
    c = Image.new("RGB", (96, 32), G)
    put(c, 38, 11, "Afterward", (72, 216, 248), outline=(8, 16, 88), halo=(184, 168, 192), bold=True)
    check(c, "after", (72, 216, 248), (8, 16, 88), (184, 168, 192))
    put_sprite(img, 8, 0, 8, 4, c.crop((0, 0, 64, 32)))
    put_sprite(img, 8, 32, 4, 4, c.crop((64, 0, 96, 32)))
    img.save(out / "infobar_after_obj.png")
    tsv.append("infobar_after_obj.png\tそれから\tAfterward")
    man.append("hud\tgfx/out/hud/infobar_after_obj.png\tinfobar_after_obj.nbfcn\t\tinfobar_after_obj.nbfpn\t0\t8\t0\t8")

    (ROOT / "gfx/hud.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / "gfx/hud.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
