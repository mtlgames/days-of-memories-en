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
    img = Image.open(ORIG / "gauge_bg_gauges.png").convert("RGB")
    for i, (en, fill) in enumerate((("STR", (16, 104, 248)), ("INT", (248, 240, 16)), ("ANG", (240, 8, 0)))):
        wipe(img, (22, 16 * i + 1, 38, 16 * i + 14), fill, t=20)
        put(img, 29, 16 * i + 8, en, (248, 248, 248), outline=(48, 48, 48))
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

    # DoM3 time of day: 5 kanji sprites 32x32 (tiles 0..79, cols 4) + 辰の刻's tail 64x32 (tiles 80..111).
    # Clock time in the kanji sprite (two lines), tail sprite blank.
    img = Image.open(ORIG / "infobar3obj.png").convert("RGB")
    times = [("辰", "8", "AM"), ("午", "12", "PM"), ("未", "2", "PM"), ("申", "4", "PM"), ("戌", "8", "PM")]
    for k, (jp, a, b) in enumerate(times):
        s = Image.new("RGB", (32, 32), G)
        for line, cy in ((a, 10), (b, 23)):
            put(s, 16, cy, line, (72, 216, 248), outline=(8, 16, 88), halo=(184, 168, 192))
        put_sprite(img, 4, 16 * k, 4, 4, s)
        tsv.append(f"infobar3obj.png\t{jp}の刻\t{a} {b}")
    put_sprite(img, 4, 80, 8, 4, Image.new("RGB", (64, 32), G))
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
