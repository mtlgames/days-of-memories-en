"""Title screens, game-select buttons and the title speech bubble (group titles).

    python -X utf8 tools/gfx_titles.py   -> gfx/out/titles/*.png, gfx/titles.tsv, gfx/titles.manifest.tsv
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out/titles"
GREEN = (0, 248, 0)
TSV, MAN = [], []


def load(n):
    return Image.open(ORIG / f"{n}.png").convert("RGB")


def box(img, x0, y0, x1, y1, f):
    """Set every pixel of [x0,x1]x[y0,y1] to f(x, y), reading the untouched original."""
    src = img.copy()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), f(src, x, y))


def centred(img, cx, y, text, **kw):
    draw(img, cx - measure(text, bold=kw.get("bold", True), scale=kw.get("scale", 1), track=kw.get("track", 0)) // 2, y, text, **kw)


def save(img, name, jp, en, char, screen, pal, w=32, bpp=8, cols=0):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.png")
    TSV.append(f"{name}.png\t{jp}\t{en}")
    MAN.append(f"titles\tgfx/out/titles/{name}.png\t{char}\t{screen}\t{pal}\t{w}\t{bpp}\t0\t{cols}")


def title01():
    n = "title01_bg_title01s"
    img = load(n)
    ORANGE = (248, 176, 40)
    box(img, 70, 139, 200, 150, lambda s, x, y: ORANGE)
    centred(img, 131, 139, "~My Hot Summer with Her~", ink=(80, 80, 176), bold=False)
    save(img, n, "~僕と彼女の熱い夏~", "~My Hot Summer with Her~", "title01_bg_title01c.bin", "title01_bg_title01s.bin", "title01_p_title01.bin")


def title02():
    n = "title02_bg_title02s"
    img = load(n)

    def art(x, y):  # is the logo glow under this pixel (the original's ragged edge, estimated)
        if x < 98 and y > 138 + (x - 71) * 5 / 27:
            return False
        return x <= (190 if y <= 135 else 190 - (y - 135) * 2.6)

    def col(s, x):  # glow colour of column x: row 143 is clean under x 98..135, row 130 beyond
        if x < 98:
            return (248, 168, 200)
        if x >= 136:
            return s.getpixel((x, 130))
        while s.getpixel((x, 143)) == GREEN:
            x += 1
        return s.getpixel((x, 143))

    box(img, 68, 131, 181, 142, lambda s, x, y: col(s, x) if art(x, y) else GREEN)
    centred(img, 125, 132, "To You, Most Precious to Me", ink=(248, 248, 248), outline=(0, 48, 160), bold=False)
    save(img, n, "僕の一番大切な君へ", "To You, Most Precious to Me", "title02_bg_title02c.bin", "title02_bg_title02s.bin", "title02_p_title02.bin")


def title03():
    n = "title03_bg_title03s"
    img = load(n)
    DARK, EDGE, LIGHT, SHADE = (192, 0, 72), (208, 64, 144), (240, 208, 208), (240, 232, 224)
    for x in range(82, 191):  # one plate instead of seven cells
        img.putpixel((x, 135), EDGE)
        img.putpixel((x, 149), LIGHT)
        for y in range(136, 149):
            img.putpixel((x, y), DARK)
    centred(img, 136, 138, "Oedo Love Scroll", ink=SHADE, bold=True)
    save(img, n, "大江戸恋愛絵巻", "Oedo Love Scroll", "title03_bg_title03c.bin", "title03_bg_title03s.bin", "title03_p_title03.bin")


def title04():
    n = "title04_bg_title0s"
    img = load(n)
    box(img, 80, 101, 175, 122, lambda s, x, y: GREEN)  # katakana "Extra" under the English logo
    save(img, n, "エキストラ", "(removed: the logo already says EXTRA)", "title04_bg_title0c.bin", "title04_bg_title0s.bin", "title04_p_title04.bin")


def main_title():
    n = "main_title_bg_main_titles"
    img = load(n)
    src = img.copy()

    def pink(p):
        return 224 <= p[0] <= 248 and 64 <= p[1] <= 128 and 120 <= p[2] <= 176

    pal = {p for p in (src.getpixel((x, y)) for x in range(256) for y in range(256)) if pink(p)}
    # Sample clean backdrop pink from the band above/beside the katakana ruby (excluding green & white)
    samples = []
    for y in range(112, 130):
        for x in range(68, 192):
            if 82 <= x <= 175 and 118 <= y <= 130:
                continue
            p = src.getpixel((x, y))
            if pink(p):
                samples.append((x, y, p))

    def bg_fill(x, y):
        near = sorted(samples, key=lambda s: (s[0] - x) ** 2 + ((s[1] - y) * 3) ** 2)[:16]
        want = [sum(p[i] for _, _, p in near) / len(near) for i in range(3)]
        return min(pal, key=lambda c: sum((c[i] - want[i]) ** 2 for i in range(3)))

    WHITE = (248, 248, 248)
    aa_pal = {src.getpixel((x, y)) for y in range(108, 120) for x in range(68, 192)
              if src.getpixel((x, y))[0] >= 224 and src.getpixel((x, y))[2] >= src.getpixel((x, y))[1]}

    # 1. Erase katakana (x=82..175, y=119..129) with smoothly interpolated backdrop pink
    for y in range(119, 130):
        for x in range(82, 176):
            img.putpixel((x, y), bg_fill(x, y))
    # 2. Restore the 1-px cursive letter bottoms & soft pink halo below row y=118 (no flat horizontal cut)
    for x in range(82, 176):
        above = src.getpixel((x, 118))
        bg0 = img.getpixel((x, 119))
        if above[1] >= 180:
            # Cursive stroke ended at y=118: round it smoothly into y=119..120
            img.putpixel((x, 119), min(aa_pal, key=lambda c: sum((c[i] - (above[i] * 2 + bg0[i]) / 3) ** 2 for i in range(3))))
            img.putpixel((x, 120), min(aa_pal, key=lambda c: sum((c[i] - (above[i] + bg0[i] * 3) / 4) ** 2 for i in range(3))))
        elif above[1] >= 115:
            img.putpixel((x, 119), min(aa_pal, key=lambda c: sum((c[i] - (above[i] + bg0[i] * 2) / 3) ** 2 for i in range(3))))
    # 3. Trim the pink backdrop tightly under "Memories" (y=124..135) into a smooth arch hugging the cursive
    #    baseline (~3 px pink outline + 1 px white rim + transparent green below), removing the katakana belly.
    for x in range(89, 167):
        dist = abs(x - 127.5) / 39.0
        # Shallow arch: y_edge = 123 in the middle, curving smoothly down to 129 where it meets the side curls
        y_edge = int(round(123 + 6 * (dist ** 3)))
        for y in range(y_edge, 136):
            if y == y_edge:
                img.putpixel((x, y), bg_fill(x, y))
            elif y == y_edge + 1:
                img.putpixel((x, y), WHITE)
            else:
                img.putpixel((x, y), GREEN)
    save(img, n, "ディズ オブ メモリーズ", "(removed ruby)", "main_title_bg_main_titlec.bin", "main_title_bg_main_titles.bin", "main_title_p_main_title.bin")


def mini_subs(img, d):
    """The DoM1/2/3 thumbnail logos' 4-px subtitles (unreadable at any size): erased to a plain bar / glow / plate."""
    def dominant(x0, y0, x1, y1, ok):
        return Counter(p for p in img.crop((x0, y0, x1 + 1, y1 + 1)).getdata() if ok(p)).most_common(1)[0][0]
    orange = dominant(30 + d, 72 + d, 98 + d, 76 + d, lambda p: p[0] >= 200 and p[2] <= 110)
    box(img, 41 + d, 72 + d, 88 + d, 76 + d, lambda s, x, y: orange)  # DoM1: orange bar
    rim = dominant(30 + d, 77 + d, 98 + d, 77 + d, lambda p: True)
    box(img, 41 + d, 77 + d, 88 + d, 77 + d, lambda s, x, y: rim)  # its pale bottom edge (the words' rims touch it)
    ink = lambda p: p[0] <= 224 and p[2] > p[1] + 16  # noqa: E731  DoM2: lavender words on the glow
    x0, y0, x1, y1 = 166 + d, 66 + d, 214 + d, 74 + d
    mask = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if ink(img.getpixel((x, y)))}
    mask |= {(x + e, y) for x, y in mask for e in (-1, 1)}
    src = img.copy()
    for x, y in mask:
        img.putpixel((x, y), next(src.getpixel((x + s, y)) for k in range(1, 40) for s in (-k, k) if (x + s, y) not in mask))
    plate = dominant(46 + d, 149 + d, 87 + d, 155 + d, lambda p: p[1] < 100)  # DoM3: seven cells -> one plate
    box(img, 46 + d, 149 + d, 86 + d, 154 + d, lambda s, x, y: plate)


def menu_b():
    for n, dx, ink, out in (("menu_b_bg_menu_bs", 0, (248, 248, 192), (0, 136, 40)), ("menu_b_bg_menu_b_ons", -3, (248, 248, 192), (0, 136, 40))):
        img = load(n)
        mini_subs(img, dx)
        bg = img.getpixel((142, 130 + dx))
        box(img, 145 + dx, 120 + dx, 236 + dx, 150 + dx, lambda s, x, y: bg)
        centred(img, 192 + dx, 127 + dx, "EXTRA", ink=ink, outline=out, bold=True, scale=2)
        save(img, n, "エキストラ", "EXTRA", "menu_b_bg_menu_bc.bin", f"{n.replace('menu_b_bg_', 'menu_b_bg_')}.bin", "menu_b_p_menu_b.bin")


def sprite(sheet, start, w, h, cols=8):
    """The w x h-tile OBJ sprite whose tiles start at `start` (1D mapping), as one image."""
    s = Image.new("RGB", (w * 8, h * 8))
    for i in range(w * h):
        t = start + i
        s.paste(sheet.crop((t % cols * 8, t // cols * 8, t % cols * 8 + 8, t // cols * 8 + 8)), (i % w * 8, i // w * 8))
    return s


def put(sheet, s, start, w, h, cols=8):
    for i in range(w * h):
        t = start + i
        sheet.paste(s.crop((i % w * 8, i // w * 8, i % w * 8 + 8, i // w * 8 + 8)), (t % cols * 8, t // cols * 8))


def titleobj():
    """Speech bubble: a 64x64 sprite (tiles 0..63) with a 32x40 one (tiles 64..83) as its right end, side by side."""
    sheet = load("titleobj")
    cv = Image.new("RGB", (96, 64), GREEN)
    cv.paste(sprite(sheet, 0, 8, 8), (0, 0))
    cv.paste(sprite(sheet, 64, 4, 5), (64, 0))
    box(cv, 4, 3, 91, 34, lambda s, x, y: (248, 248, 248))
    for y, line in ((6, "Choose a game"), (20, "to play!")):
        centred(cv, 48, y, line, ink=(64, 64, 64), bold=True)
    put(sheet, cv.crop((0, 0, 64, 64)), 0, 8, 8)
    put(sheet, cv.crop((64, 0, 96, 40)), 64, 4, 5)
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "titleobj.png")
    TSV.append("titleobj.png\t遊びたいタイトルを選んでね。 (タイトルを / 選んでね。)\tChoose a game to play!")
    MAN.append("titles\tgfx/out/titles/titleobj.png\ttitleobj.nbfcn\t\ttitleobj.nbfpn\t0\t8\t0\t8")


def main():
    title01()
    title02()
    title03()
    title04()
    main_title()
    menu_b()
    titleobj()
    (ROOT / "gfx/titles.tsv").write_text("\n".join(TSV) + "\n", encoding="utf-8")
    (ROOT / "gfx/titles.manifest.tsv").write_text("\n".join(MAN) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
