"""Ending list and Sound mode screens (group endsound): header words, "Switch Page" bars, "Page 1/2" tabs.

    python -X utf8 tools/gfx_endsound.py -> gfx/out/endsound/*.png, gfx/endsound.tsv, gfx/endsound.manifest.tsv
Originals come from work/gfx/orig/ (render commands in work/gfx/endsound.txt).
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

PINK, WHITE = (232, 0, 136), (248, 248, 248)  # header ink / outline (colours of the original lettering)
BAR_FILL, BAR_LINE = (248, 152, 184), (240, 0, 72)
TAB_LINE = (0, 48, 72)


def scrub(img, x0, x1, y1):
    """Title strip (rows 0..y1-1, columns x0..x1-1): text pixels are the saturated pinks and the white outline
    (grown 1 px); each is replaced by the nearest background pixel in its row (keeps the left gradient)."""
    inbox = lambda x, y: x0 <= x < x1 and 0 <= y < y1  # noqa: E731
    pinkish = lambda p: p[2] > p[1] + 8 or p == WHITE  # noqa: E731  (the peach gradient has blue <= green)
    mask = {(x, y) for y in range(y1) for x in range(x0, x1) if pinkish(img.getpixel((x, y)))}
    mask |= {(x + dx, y + dy) for x, y in mask for dx in (-1, 0, 1) for dy in (-1, 0, 1) if inbox(x + dx, y + dy)}
    src = img.copy()
    ok = lambda x, y: 0 <= x < 256 and (x, y) not in mask and not pinkish(src.getpixel((x, y)))  # noqa: E731
    for x, y in mask:
        for d in range(1, 130):
            c = next((src.getpixel((x + s, y)) for s in (-d, d) if ok(x + s, y)), None)
            if c:
                img.putpixel((x, y), c)
                break


def header(img, text, x0=14):
    scrub(img, 10, 126, 18)  # clear left tips of エ/サ beside the corner starburst without clipping its bottom petal
    scrub(img, x0, 126, 21)
    draw(img, 16, 6, text, PINK, outline=WHITE, bold=True)


def sub1(img):
    """DoM1 logo: orange bar (x 44..218, y 141..152, a left-to-right gradient): refill each column with its bar colour."""
    fill = None
    for x in range(45, 218):
        col = [img.getpixel((x, y)) for y in range(141, 153)]
        bar_px = Counter(p for p in col if p[0] == 248 and p[2] < p[1] - 40)
        fill = bar_px.most_common(1)[0][0] if bar_px else fill  # column all lettering: the one to its left
        for y in range(141, 153):
            img.putpixel((x, y), fill)
    draw(img, 131 - measure(SUBS[0][1], bold=False) // 2, 141, SUBS[0][1], (152, 144, 200), bold=False)

def sub2(img):
    """DoM2 logo: lavender words with a white rim over the glow: scrub them (nearest clean pixel in the row), redraw."""
    text = lambda p: (p[0] <= 224 and p[2] > p[1] + 16) or min(p) >= 224  # noqa: E731
    box = [(x, y) for y in range(137, 155) for x in range(48, 174)]
    mask = {(x, y) for x, y in box if text(img.getpixel((x, y)))}
    mask |= {(x + dx, y) for x, y in mask for dx in (-1, 1) if 48 <= x + dx < 174}
    src = img.copy()
    for x, y in mask:
        for d in range(1, 60):
            c = next((src.getpixel((x + s, y)) for s in (-d, d) if (x + s, y) not in mask), None)
            if c:
                img.putpixel((x, y), c)
                break
    draw(img, 108 - measure(SUBS[1][1], bold=False) // 2, 140, SUBS[1][1], (152, 144, 200), outline=(248, 240, 232), bold=False)

def sub3(img):
    """DoM3 logo: seven pink kanji cells (x 82..189, y 137..150) become one plate, like title03."""
    for x in range(82, 190):
        for y in range(137, 151):
            img.putpixel((x, y), (224, 112, 152))
    draw(img, 136 - measure(SUBS[2][1], bold=True) // 2, 138, SUBS[2][1], (240, 208, 200))

SUBS = [("～僕と彼女の熱い夏～", "~My Hot Summer with Her~", sub1), ("僕の一番大切な君へ", "To You, Most Precious to Me", sub2),
        ("大江戸恋愛絵巻", "Oedo Love Scroll", sub3)]

def bar(img, text="Switch Page"):
    for y in range(170, 187):
        for x in range(76, 157):
            img.putpixel((x, y), BAR_FILL)
    w = measure(text, bold=True)
    draw(img, 117 - w // 2, 174, text, WHITE, outline=BAR_LINE, bold=True)


def tab(img, x0, x1, text, cx):
    box = (x0, 9, x1, 23)
    fill = Counter(img.crop(box).getdata()).most_common(1)[0][0]
    for y in range(9, 23):
        for x in range(x0, x1):
            img.putpixel((x, y), fill)
    w = measure(text, bold=True)
    draw(img, cx - w // 2, 10, text, WHITE, outline=TAB_LINE, bold=True)


def sound_tabs(img):
    tab(img, 14, 82, "Page 1", 47)
    tab(img, 104, 172, "Page 2", 137)


# (png name, char, screen, pal, jp, en, ops)
U = [("ending_u01", "ENDINGS", "エンディング"), ("ending_u02", "ENDINGS", "エンディング"),
     ("ending_u03", "ENDINGS", "エンディング"), ("soundmode_u01", "SOUND MODE", "サウンドモード"),
     ("soundmode_u02", "SOUND MODE", "サウンドモード"), ("soundmode_u03", "SOUND MODE", "サウンドモード")]
FILES = {
    "ending_u01": ("ending_u01_bg_ending_u01c.bin", "ending_u01_bg_ending_u01s.bin", "ending_u01_p_ending_u01.bin"),
    "ending_u02": ("ending_u02_bg_ending_u02c.bin", "ending_u02_bg_ending_u02s.bin", "ending_u02_p_ending_u02.bin"),
    "ending_u03": ("ending_u03_bg_ending_u03c.bin", "ending_u03_bg_ending_u03s.bin", "ending_u03_p_ending_u03.bin"),
    "soundmode_u01": ("soundmode_u01_bg_soundmode_u01c.bin", "soundmode_u01_bg_soundmode_u01s.bin", "soundmode_u01_p_soundmode_u.bin"),
    "soundmode_u02": ("soundmode_u02_bg_soundmode_u01c.bin", "soundmode_u02_bg_soundmode_u01s.bin", "soundmode_u02_p_soundmode_u.bin"),
    "soundmode_u03": ("soundmode_u03_bg_soundmode_u01c.bin", "soundmode_u03_bg_soundmode_u01s.bin", "soundmode_u03_p_soundmode_u.bin"),
}
for n in ("01", "02", "03", "04", "05"):
    FILES[f"ending_b{n}"] = ("ending_b_bg_ending_b01c.bin", f"ending_b_bg_ending_b{n}s.bin", "ending_b_p_ending_b.bin")
for n in ("01", "02"):
    FILES[f"soundmode_b{n}"] = ("soundmode_b_bg_soundmode_b01c.bin", f"soundmode_b_bg_soundmode_b{n}s.bin", "soundmode_b_p_soundmode_b.bin")


def orig_path(name):
    return ROOT / f"work/gfx/orig/{FILES[name][1][:-4]}.png"


def main():
    out = ROOT / "gfx/out/endsound"
    out.mkdir(parents=True, exist_ok=True)
    tsv, man = [], []
    jobs = [(n, f"{en} / {SUBS[int(n[-1]) - 1][1]}", f"{jp} / {SUBS[int(n[-1]) - 1][0]}",
             lambda im, en=en, n=n: (header(im, en, 12 if n.startswith("sound") else 14), SUBS[int(n[-1]) - 1][2](im)))
            for n, en, jp in U]
    jobs += [(f"ending_b{n}", "Switch Page", "ページ切り替え", bar) for n in ("01", "02", "03", "04", "05")]
    jobs += [(f"soundmode_b{n}", "Switch Page / Page 1 / Page 2", "ページ切り替え / 1ページ / 2ページ",
              lambda im: (bar(im), sound_tabs(im))) for n in ("01", "02")]
    for name, en, jp, op in jobs:
        char, screen, pal = FILES[name]
        img = Image.open(orig_path(name)).convert("RGB")
        op(img)
        img.save(out / f"{name}.png")
        tsv.append(f"{name}.png\t{jp}\t{en}")
        man.append(f"endsound\tgfx/out/endsound/{name}.png\t{char}\t{screen}\t{pal}\t32\t8\t0\t0")
    (ROOT / "gfx/endsound.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / "gfx/endsound.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
