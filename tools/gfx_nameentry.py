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


_HEADER_CAPS = {
    "F": ["####", "#...", "###.", "#...", "#...", "#...", "#...", "#..."],
    "A": [".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#", "#..#"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "L": ["#...", "#...", "#...", "#...", "#...", "#...", "#...", "####"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "G": [".###", "#...", "#...", "#.##", "#..#", "#..#", "#..#", ".###"],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."],
    "E": ["####", "#...", "#...", "###.", "#...", "#...", "#...", "####"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#", "#..#", "#..#", "#..#"],
}


def draw_header_word(img, cx, y_ink, word, ink, outline):
    """Draw 8-px-tall crisp uppercase header word centred at cx with 1-px outline (stays in y_ink-1..y_ink+8)."""
    pts, x = set(), 0
    for ch in word:
        rows = _HEADER_CAPS[ch]
        w = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, c in enumerate(row):
                if c == "#":
                    pts.add((x + rx, ry))
        x += w + 1
    total_w = x - 1
    ox = cx - total_w // 2
    ring = {(px + dx, py + dy) for px, py in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - pts
    for px, py in ring:
        img.putpixel((ox + px, y_ink + py), outline)
    for px, py in pts:
        img.putpixel((ox + px, y_ink + py), ink)


def bottom(n, tabs, strip):
    img = load(n)
    PINK, OUTL = (248, 72, 136), (144, 16, 80)
    # field label: top bar cells (x 32..63) and the two source blocks below the screen (x 0..31 = surname, 32..63 = given name)
    # 8-px-tall caps at y0 + 7 (outline y0+6..y0+15) match JP 名字/名前 vertical bounds with 2-px pink margin at y0+4..y0+5.
    for x0, y0, word in ((32, 0, FAMILY.upper()), (0, 192, FAMILY.upper()), (32, 192, GIVEN.upper())):
        fill(img, x0, y0 + 4, x0 + 31, y0 + 15, PINK)
        draw_header_word(img, x0 + 16, y0 + 7, word, ink=WHITE, outline=OUTL)
    # Unify the 3 small JP character slots (x=102..149, y=6..21) into one clean 56 px English input field (x=102..158)
    BOX_BORDER, BOX_FILL = (232, 0, 120), (248, 184, 208)
    fill(img, 103, 7, 157, 20, BOX_FILL)
    for x in range(102, 159):
        img.putpixel((x, 6), BOX_BORDER)
        img.putpixel((x, 21), BOX_BORDER)
    for y in range(6, 22):
        img.putpixel((102, y), BOX_BORDER)
        img.putpixel((158, y), BOX_BORDER)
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
        draw(img, bx + 6, by + 3, word, ink=BLACK, bold=False)  # the typed name starts at x 104: keep clear of it
    save(img, n, "プレイヤー名入力 / 名字を入力してください。最大3文字です。 / 名字 名前", f"Enter Player Name / {FAMILY} name, please. Up to 9 letters. / {FAMILY} {GIVEN}",
         "name_screen_u_bg_name_screen_u01c.bin", "name_screen_u_bg_name_screen_u01s.bin", "name_screen_u_p_name_screen_u.bin")


def sprite(sheet, start, w, h, cols=8):
    s = Image.new("RGB", (w * 8, h * 8))
    for i in range(w * h):
        t = start + i
        s.paste(sheet.crop((t % cols * 8, t // cols * 8, t % cols * 8 + 8, t // cols * 8 + 8)), (i % w * 8, i // w * 8))
    return s


def put(sheet, s, start, w, h, cols=8):
    for i in range(w * h):
        t = start + i
        sheet.paste(s.crop((i % w * 8, i // w * 8, i % w * 8 + 8, i // w * 8 + 8)), (t % cols * 8, t // cols * 8))


def face_text(sheet, start, w, h, text, ink, outline, scale=1, track=0, bold=False, margin=5, left=5, base=None):
    """Replace the label of a button sprite: repaint its flat face, letter `text` centred, clipped to the face.
    When `base` is given (an untouched sheet + sprite index whose bevel is clean), copy the button body from it so
    wide Japanese labels that bled onto the bevel (e.g. デフォルト) leave zero stray strokes behind."""
    s = sprite(base[0], base[1], w, h) if base is not None else sprite(sheet, start, w, h)
    nongreen = [(x, y) for x in range(s.width) for y in range(s.height) if s.getpixel((x, y)) != (0, 248, 0)]
    x1, y1 = max(p[0] for p in nongreen), max(p[1] for p in nongreen)
    fx0, fy0, fx1, fy1 = left, 4, x1 - margin, y1 - 5
    from collections import Counter
    face = Counter(c for c in (s.getpixel((x, y)) for x in range(fx0, fx1 + 1) for y in range(fy0, fy1 + 1))
                   if c not in ((80, 32, 0), WHITE, (0, 0, 0))).most_common(1)[0][0]
    fill(s, fx0, fy0, fx1, fy1, face)
    t = s.copy()
    tw = measure(text, bold=bold, scale=scale, track=track)
    draw(t, (fx0 + fx1 + 1 - tw) // 2, fy0 + (fy1 - fy0 + 1 - 10 * scale) // 2 + (1 if scale == 1 else 0), text, ink=ink, outline=outline if scale > 1 else None, shadow=outline if scale == 1 else None, bold=bold, scale=scale, track=track)
    for y in range(fy0, fy1 + 1):  # keep the button frame
        for x in range(fx0, fx1 + 1):
            s.putpixel((x, y), t.getpixel((x, y)))
    put(sheet, s, start, w, h)


def nameobj():
    """OK/Delete/Default (3 states each, palette 1) and Yes/No (2 states each, palette 0) in the OBJ sheet.
    Palette-1 buttons are edited on a palette-1 render, then the sheet is re-rendered in palette 0 for Yes/No."""
    import gfx
    import ndspy.rom
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/Days of Memories (Japan).nds"))
    files = gfx.rom_files(rom)
    char, pal = gfx.unlz(files["nameobj.nbfcn"])[0], gfx.unlz(files["nameobj.nbfpn"])[0]
    DARK = (80, 32, 0)
    orig_p1 = gfx.render(char, pal, 8, palidx=1, cols=8)
    sheet = orig_p1.copy()
    delete_starts = (260, 292, 324)
    for starts, text, track, left, bases in (
        ((164, 196, 228), "OK", 0, 5, None),
        (delete_starts, "Delete", 0, 5, None),
        ((356, 388, 420), "Default", -1, 3, delete_starts),
    ):
        for i, s in enumerate(starts):
            base = (orig_p1, bases[i]) if bases is not None else None
            face_text(sheet, s, 8, 4, text, DARK, WHITE, track=track, left=left, base=base)  # dark ink, light drop shadow: legible on every face
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "nameobj_buttons.png")
    char1, _, _ = gfx.import_png(sheet, char, pal, 8, palidx=1, cols=8)
    sheet = gfx.render(char1, pal, 8, palidx=0, cols=8)
    for s, text, outline in ((500, "Yes", BLACK), (532, "Yes", (240, 0, 72)), (564, "No", BLACK), (596, "No", (240, 0, 72))):
        face_text(sheet, s, 8, 4, text, WHITE, outline, scale=2, margin=6)
    # Replace the 16x16 3-slot yellow box cursor (tile 16, 2x2 tiles, pal 0) with a clean 2-px vertical caret
    # positioned dynamically by OV1 hook_ov1_cursor_x at the pixel end of English names.
    caret = Image.new("RGB", (16, 16), (0, 248, 0))
    for y in range(2, 14):
        caret.putpixel((1, y), (120, 136, 200))
        caret.putpixel((2, y), (120, 136, 200))
    put(sheet, caret, 16, 2, 2)
    sheet.save(OUT / "nameobj_yesno.png")
    TSV.append("nameobj_buttons.png\t決定 / 消す / デフォルト (3 states each)\tOK / Delete / Default")
    TSV.append("nameobj_yesno.png\tはい / いいえ (2 states each)\tYes / No")
    for png, pi in (("nameobj_buttons", 1), ("nameobj_yesno", 0)):
        MAN.append(f"nameentry\tgfx/out/nameentry/{png}.png\tnameobj.nbfcn\t\tnameobj.nbfpn\t0\t8\t{pi}\t8")


def main():
    bottom_screens()
    top_screen()
    nameobj()
    (ROOT / "gfx/nameentry.tsv").write_text("\n".join(TSV) + "\n", encoding="utf-8")
    (ROOT / "gfx/nameentry.manifest.tsv").write_text("\n".join(MAN) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
