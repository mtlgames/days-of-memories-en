"""Name entry screens (group nameentry): top-screen prompt, bottom-screen labels and tabs, OK/Default/Delete/Yes/No buttons.

    python -X utf8 tools/gfx_nameentry.py   -> gfx/out/nameentry/*.png, gfx/nameentry.tsv, gfx/nameentry.manifest.tsv

The "Surname"/"Given Name" words swap by copying 4-cell (32 px) or 5-cell (40 px) blocks, so they are lettered
as "Family"/"Given" (the longest that fit).
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out/nameentry"
TSV, MAN = [], []
WHITE, BLACK = (248, 248, 248), (0, 0, 0)
FAMILY, GIVEN = "Family", "Given"


def load(n):
    return Image.open(ORIG / f"{n}.png").convert("RGB")


def fill(img, x0, y0, x1, y1, c, keep=()):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if img.getpixel((x, y)) not in keep:
                img.putpixel((x, y), c)


def centred(img, cx, y, text, **kw):
    w = measure(text, bold=kw.get("bold", True), scale=kw.get("scale", 1), track=kw.get("track", 0))
    draw(img, cx - w // 2, y, text, **kw)


def save(img, name, jp, en, char, screen, pal, w=32, bpp=8, cols=0):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.png")
    TSV.append(f"{name}.png\t{jp}\t{en}")
    MAN.append(f"nameentry\tgfx/out/nameentry/{name}.png\t{char}\t{screen}\t{pal}\t{w}\t{bpp}\t0\t{cols}")


def bottom(n, tabs, strip):
    img = load(n)
    PINK, OUTL = (248, 72, 136), (144, 16, 80)
    # field label: top bar cells (x 32..63) and the two source blocks below the screen (x 0..31 = surname, 32..63 = given name)
    for x0, y0, word in ((32, 0, FAMILY), (0, 192, FAMILY), (32, 192, GIVEN)):
        fill(img, x0, y0 + 4, x0 + 31, y0 + 15, PINK)
        centred(img, x0 + 16, y0 + 5, word, ink=WHITE, outline=OUTL, bold=False)
    for (bg, x0, x1, y0, y1, ink, outl, text, ytxt, cx) in tabs:
        fill(img, x0, y0, x1, y1, bg)
        centred(img, cx, ytxt, text, ink=ink, outline=outl, bold=True)
    bg, x0, x1, y0, y1, ink, outl, text, ytxt, cx = strip
    fill(img, x0, y0, x1, y1, bg, keep=((248, 160, 56),))
    centred(img, cx, ytxt, text, ink=ink, outline=outl, bold=True)
    return img


def bottom_screens():
    YEL, WH, BLUE, GREEN = (248, 248, 48), WHITE, (168, 232, 248), (200, 248, 144)
    DK1, DK2 = (56, 24, 0), (40, 40, 40)
    kana, alpha = "Kana/Kanji", "A-Z/Symbols"
    ch, sc = "name_screen_b_bg_name_screen_b01c.bin", "name_screen_b_p_name_screen_b.bin"
    img = bottom("name_screen_b_bg_name_screen_b01s", [
        (WH, 34, 99, 25, 39, YEL, DK1, kana, 27, 66),         # selected (white) kana tab
        (GREEN, 153, 230, 25, 39, WHITE, DK2, alpha, 27, 192),  # idle (green) A-Z tab
    ], (YEL, 34, 99, 209, 223, WHITE, DK1, kana, 213, 66))
    save(img, "name_screen_b_bg_name_screen_b01s", "名字 名前 かな・漢字 英数字・記号", f"{FAMILY} {GIVEN} {kana} {alpha}", ch, "name_screen_b_bg_name_screen_b01s.bin", sc)
    img = bottom("name_screen_b_bg_name_screen_b02s", [
        (BLUE, 34, 99, 25, 39, WHITE, DK1, kana, 27, 66),     # idle (blue) kana tab
        (WH, 153, 230, 25, 39, YEL, DK2, alpha, 27, 192),     # selected (white) A-Z tab
    ], (YEL, 25, 102, 209, 223, WHITE, DK2, alpha, 213, 64))
    save(img, "name_screen_b_bg_name_screen_b02s", "名字 名前 かな・漢字 英数字・記号", f"{FAMILY} {GIVEN} {kana} {alpha}", ch, "name_screen_b_bg_name_screen_b02s.bin", sc)


def top_screen():
    n = "name_screen_u_bg_name_screen_u01s"
    img = load(n)
    src = img.copy()
    PANEL, PINK, MAGENTA = (248, 240, 240), (240, 0, 64), (232, 0, 136)
    # title: the plaid repeats every 36 px; rebuild the strip from the clean part to the right
    for y in range(0, 21):
        for x in range(0, 140):
            k = next(k for k in range(1, 8) if 140 <= x + 36 * k <= 255)
            img.putpixel((x, y), src.getpixel((x + 36 * k, y)))
    draw(img, 6, 6, "Enter Player Name", ink=MAGENTA, outline=WHITE, bold=True)
    # prompt: word block (x 64..95, swapped between family/given) + fixed rest of the line
    fill(img, 66, 62, 210, 82, PANEL)
    fill(img, 66, 83, 210, 100, PANEL)
    for x0, y0, word in ((64, 64, FAMILY), (0, 192, FAMILY), (32, 192, GIVEN)):
        if y0 == 192:
            fill(img, x0, 192, x0 + 31, 207, PANEL)
        draw(img, x0 + 2, y0 + 3, word, ink=PINK, bold=False)
    draw(img, 99, 66, "name, please.", ink=BLACK, bold=True)
    draw(img, 68, 85, "Up to 9 letters.", ink=BLACK, bold=True)
    # field bars: visible pair and the four source bars below the screen
    for bx, by, colour, word in ((64, 102, (128, 248, 104), FAMILY), (64, 126, (248, 240, 128), GIVEN),
                                 (0, 214, (128, 248, 104), FAMILY), (128, 214, (248, 240, 128), FAMILY),
                                 (0, 238, (128, 248, 104), GIVEN), (128, 238, (248, 240, 128), GIVEN)):
        fill(img, bx + 2, by, bx + 66, by + 15, colour, keep=(PANEL,))
        draw(img, bx + 10, by + 3, word, ink=BLACK, bold=True)
    save(img, n, "プレイヤー名入力 / 名字を入力してください。最大3文字です。 / 名字 名前", f"Enter Player Name / {FAMILY} name, please. Up to 9 letters. / {FAMILY} {GIVEN}",
         "name_screen_u_bg_name_screen_u01c.bin", "name_screen_u_bg_name_screen_u01s.bin", "name_screen_u_p_name_screen_u.bin")


def main():
    bottom_screens()
    top_screen()
    (ROOT / "gfx/nameentry.tsv").write_text("\n".join(TSV) + "\n", encoding="utf-8")
    (ROOT / "gfx/nameentry.manifest.tsv").write_text("\n".join(MAN) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
