"""Extra menu graphics (group extra): buttons, bubble, tabs, titles. Everything not Japanese text stays pixel-identical.

OBJ sheets are 1D tile sheets (8 tiles = 64 px per row); each sprite group is stitched into a canvas, edited, and
written back tile for tile. Layouts come from the game's OAM (dumped from the album and extra-menu scenes):
  extra_menusub      6 buttons x 128 rows: 64x56 piece at sheet y k*128, 56x56 piece at y k*128+64 -> 120x56 canvas
  extra_b_icon       5 labels, 64x24 at sheet y 160+48k
  extra_topu_obj     bubble 128x64: left 64x64 = tiles 0-63, right 64x64 = tiles 64-127
  *_albumsub/_onsub  9 tabs of 96 tiles (tab k at tile T0+96k): 64x64 sprite (tiles 0-63, 8 wide) + 32x64 sprite
                     (tiles 64-95, 4 wide) -> 96x64 canvas; T0 = 128 (after 8 portraits) for albumsub, 0 for onsub
BG screens (extra_u, album_u) are the composed 256x256 screens.

    python -X utf8 tools/gfx_extra.py   -> gfx/out/extra/*.png, gfx/extra.tsv, gfx/extra.manifest.tsv
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

ORIG = ROOT / "work/gfx/orig"
OUT = ROOT / "gfx/out/extra"
WHITE = (248, 248, 248)
TSV, MAN = [], []


def load(n):
    return Image.open(ORIG / f"{n}.png").convert("RGB")


def save(img, n, jp, en, char=None, screen=None, pal=None, w=0, bpp=8, cols=8):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{n}.png")
    TSV.append(f"{n}.png\t{jp}\t{en}")
    if screen:
        MAN.append(f"extra\tgfx/out/extra/{n}.png\t{char}\t{screen}\t{pal}\t{w}\t{bpp}\t0\t0")
    else:
        MAN.append(f"extra\tgfx/out/extra/{n}.png\t{n}.nbfcn\t\t{n}.nbfpn\t0\t{bpp}\t0\t{cols}")


def stitch(sheet, rects):
    """rects: (sx, sy, w, h, cx, cy) -> canvas of the bounding size."""
    cw = max(cx + w for _, _, w, _, cx, _ in rects)
    ch = max(cy + h for _, _, _, h, _, cy in rects)
    cv = Image.new("RGB", (cw, ch))
    for sx, sy, w, h, cx, cy in rects:
        cv.paste(sheet.crop((sx, sy, sx + w, sy + h)), (cx, cy))
    return cv


def unstitch(sheet, cv, rects):
    for sx, sy, w, h, cx, cy in rects:
        sheet.paste(cv.crop((cx, cy, cx + w, cy + h)), (sx, sy))


def fill(img, rect, colour):
    x0, y0, x1, y1 = rect
    for y in range(y0, y1):
        for x in range(x0, x1):
            img.putpixel((x, y), colour)


def inpaint(img, mask, rect):
    """Replace masked pixels by the commonest colour among the 7 nearest unmasked pixels in rect (avoids 1-px smears)."""
    x0, y0, x1, y1 = rect
    src = img.copy()
    mask = {(x + dx, y + dy) for x, y in mask for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            if x0 <= x + dx < x1 and y0 <= y + dy < y1}  # antialiased fringe pixels can share art colours
    keep = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if (x, y) not in mask]
    for x, y in sorted(mask):
        near = sorted(keep, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[:7]
        col = Counter(src.getpixel(p) for p in near).most_common(1)[0][0]
        img.putpixel((x, y), col)


def ringed(img, x, y, text, ink, ring, **kw):
    """1 px outline whatever the scale (letter.draw's ring is `scale` px)."""
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            draw(img, x + dx, y + dy, text, ring, outline=None, **kw)
    draw(img, x, y, text, ink, outline=None, **kw)


# ---- menusub: Album / Endings / Sound buttons (pink = normal, yellow = selected) -------------------------------
def menusub():
    n = "extra_menusub"
    sheet = load(n)
    out = sheet.copy()
    words = ["Album", "Endings", "Sound"]
    flat = [stitch(sheet, [(0, k * 128, 64, 56, 0, 0)]).getpixel((20, 24)) for k in (0, 3)]  # Album button: no text at x=20
    for k in range(6):
        rects = [(0, k * 128, 64, 56, 0, 0), (0, k * 128 + 64, 56, 56, 64, 0)]
        cv = stitch(sheet, rects)
        fill(cv, (9, 11, 109, 41), flat[k // 3])
        text = words[k % 3]
        w = measure(text, scale=2)
        assert w + 4 <= 96, text
        draw(cv, (120 - w) // 2, 15, text, WHITE, outline=(232, 0, 120), bold=False, scale=2)
        unstitch(out, cv, rects)
    # game mini-logos (64x64 sprites at sheet y 768/864/960, DoM3 again at 1088): their 4-px subtitles, unreadable at
    # any size, become a plain bar (DoM1), plain background (DoM2), one plate (DoM3); all inside the 64-px main piece
    def dominant(Y, x0, y0, x1, y1, ok=lambda p: True):
        return Counter(p for p in out.crop((x0, Y + y0, x1, Y + y1)).getdata() if ok(p)).most_common(1)[0][0]
    fill(out, (9, 768 + 37, 63, 768 + 42), dominant(768, 9, 37, 63, 42, lambda p: p[0] > 200 and 150 < p[1] < 220 and p[2] < 160))
    fill(out, (14, 864 + 34, 53, 864 + 40), dominant(864, 2, 40, 62, 42))
    for Y in (960, 1088):
        fill(out, (22, Y + 36, 62, Y + 41), dominant(Y, 22, 36, 62, 41, lambda p: p[1] < 80))
    save(out, n, "アルバム | エンディング | サウンド (normal x3, selected x3); DoM1-3 mini-logo subtitles erased",
         "Album | Endings | Sound")


# ---- extra_b_icon: Profile / Switch label next to the arrow ---------------------------------------------------
def bicon():
    n = "extra_b_icon"
    sheet = load(n)
    out = sheet.copy()
    for k in range(5):
        y = 160 + 48 * k
        rects = [(0, y, 64, 24, 0, 0)]
        cv = stitch(sheet, rects)
        panel = cv.getpixel((30, 12))
        edge = cv.getpixel((40, 0))  # the frame colour; text outline in the original is the same dark tone
        fill(cv, (25, 1, 64, 24), panel)
        for text, ty in (("Profile", 2), ("Switch", 13)):
            w = measure(text)
            draw(cv, 25 + (38 - w) // 2, ty, text, WHITE, outline=edge, bold=False)
        unstitch(out, cv, rects)
    save(out, n, "プロフィール / 切り替え (x5 variants)", "Profile / Switch")


# ---- extra_topu_obj: speech bubble ----------------------------------------------------------------------------
def bubble():
    n = "extra_topu_obj"
    sheet = load(n)
    rects = [(0, 0, 64, 64, 0, 0), (0, 64, 64, 64, 64, 0)]
    cv = stitch(sheet, rects)
    bg = cv.getpixel((60, 52))
    from collections import Counter
    ink = min((c for c, _ in Counter(cv.crop((14, 12, 110, 50)).getdata()).most_common(6)), key=sum)
    fill(cv, (12, 10, 112, 50), bg)
    lines = ["Choose the mode", "you want to see."]
    for i, t in enumerate(lines):
        assert 16 + measure(t) <= 112, t
        draw(cv, 16, 16 + 16 * i, t, ink, outline=None, bold=False)
    out = sheet.copy()
    unstitch(out, cv, rects)
    save(out, n, "見たいモードを / 選んでね。", "Choose the mode / you want to see.")


# ---- heroine tabs ---------------------------------------------------------------------------------------------
TABS = {
    "dom1": ["Athena", "Mai", "Yuri", "King", "Kasumi", "B. Jenet", "Kula", "Leona", "Others"],
    "dom2": ["Shizuku", "Hotaru", "Kisarah", "Fiolina", "Chizuru", "Blue Mary", "Mature", "Athena", "Others"],
    "dom3": ["Nakoruru", "Shino", "Mina", "Rinka", "Saya", "Mikoto", "Shiki", "Iroha", "Others"],
}
JPTABS = {
    "dom1": "麻宮アテナ | 不知火舞 | ユリ・サカザキ | キング | 藤堂香澄 | B・ジェニー | クーラ・ダイアモンド | レオナ・ハイデルン | その他",
    "dom2": "巳沢雫 | 双葉ほたる | キサラ・ウェストフィールド | フィオリーナ・ジェルミ | 神楽ちづる | ブルー・マリー | マチュア | 麻宮アテナ | その他",
    "dom3": "ナコルル | 詩乃 | 真鏡名ミナ | 吉野凛花 | サヤ | 命 | 色 | いろは | その他",
}
TRECT = (4, 23, 71, 39)  # where a tab's name sits (x0, y0, x1, y1), inside the frame


def tab_rects(T):
    r = []
    for i in range(64):
        t = T + i
        r.append(((t % 8) * 8, (t // 8) * 8, 8, 8, (i % 8) * 8, (i // 8) * 8))
    for i in range(32):
        t = T + 64 + i
        r.append(((t % 8) * 8, (t // 8) * 8, 8, 8, 64 + (i % 4) * 8, (i // 4) * 8))
    return r


def tabs(sheetname, t0, names, jp, ink_is_white):
    sheet = load(sheetname)
    out = sheet.copy()
    x0, y0, x1, y1 = TRECT
    from collections import Counter
    inside = lambda x, y: x0 <= x < x1 and y0 <= y < y1  # noqa: E731
    data = []
    for k in range(len(names)):
        rects = tab_rects(t0 + 96 * k)
        cv = stitch(sheet, rects)
        art = {cv.getpixel((x, y)) for y in range(64) for x in range(96) if not inside(x, y)}
        cnt = Counter(cv.getpixel((x, y)) for y in range(y0, y1) for x in range(x0, x1))
        pick = [c for c, _ in cnt.most_common() if c not in art and c != WHITE][0]  # white may also occur in the art
        data.append((rects, cv, art, cnt, pick))
    major = Counter(d[4] for d in data[:-1]).most_common(1)[0][0]  # the sheet's usual colour (art can hide it in a tab)
    for k, name in enumerate(names):
        rects, cv, art, cnt, pick = data[k]
        other = major if k < len(names) - 1 and cnt[major] >= 20 else pick
        ink, ring = (WHITE, other) if ink_is_white else (other, WHITE)
        mask = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if cv.getpixel((x, y)) in (ink, ring) or cv.getpixel((x, y)) not in art}
        if sheetname == "extra_dom3_albumsub":
            # In extra_dom3_albumsub.nbfpn, pal0 indices 201 (pal1 yellow) and 204 (pal1 pink) share RGB (208,192,192).
            # Exclude (208,192,192) from inpaint sources so changed pixels pick index 181 (pal1 pink) instead of 201.
            inpaint(cv, mask | {(x, y) for y in range(y0, y1) for x in range(x0, x1) if cv.getpixel((x, y)) == (208, 192, 192)}, TRECT)
        else:
            inpaint(cv, mask, TRECT)
        w = measure(name, bold=True)
        right = 69  # uniform right edge inside folder border; y=27 keeps top outline (y=26) clear of portrait border (y=25)
        assert w + 2 <= right - 6, (name, w, right)
        draw(cv, right - w, 27, name, ink, outline=ring, bold=True)
        unstitch(out, cv, rects)
    save(out, sheetname, jp, " | ".join(names))


# ---- BG titles --------------------------------------------------------------------------------------------------
def bg_title(n, char, screen, pal, rect, text, x, y, extra=None):
    img = load(n)
    x0, y0, x1, y1 = rect
    mask = {(a, b) for b in range(y0, y1) for a in range(x0, x1)
            if img.getpixel((a, b))[1] < 150 or img.getpixel((a, b)) == WHITE}
    return img, mask


def bgs():
    ink = (232, 0, 136)
    # extra_u: "EXTRA" top left
    n = "extra_u_bg_extra_us"
    img, mask = bg_title(n, "extra_u_bg_extra_uc.bin", "extra_u_bg_extra_us.bin", "extra_u_p_extra_u.bin", (0, 0, 100, 21), "", 0, 0)
    inpaint(img, mask, (0, 0, 100, 21))
    ringed(img, 6, 1, "EXTRA", ink, WHITE, bold=True, scale=2)
    save(img, n, "エキストラ", "EXTRA", "extra_u_bg_extra_uc.bin", "extra_u_bg_extra_us.bin", "extra_u_p_extra_u.bin", 32)
    # album_u: "ALBUM" (beside the star, x>=15) and the capsule label
    n = "album_u_bg_album_us"
    img, mask = bg_title(n, "", "", "", (15, 0, 100, 21), "", 0, 0)
    inpaint(img, mask, (15, 0, 100, 21))
    ringed(img, 18, 1, "ALBUM", ink, WHITE, bold=True, scale=2)
    cap = (150, 154, 256, 167)
    mask = {(a, b) for b in range(cap[1], cap[3]) for a in range(cap[0], cap[2])
            if img.getpixel((a, b))[1] < 150 or img.getpixel((a, b)) == WHITE}
    inpaint(img, mask, cap)
    t = "Event CG Completion"
    assert 152 + measure(t) + 2 <= 254
    draw(img, 152, 155, t, (232, 0, 128), outline=WHITE, bold=False)
    save(img, n, "アルバム | イベントＣＧ閲覧率", "ALBUM | Event CG Completion", "album_u_bg_album_uc.bin",
         "album_u_bg_album_us.bin", "album_u_p_album_u.bin", 32)


def main():
    menusub()
    bicon()
    bubble()
    for g in ("dom1", "dom2", "dom3"):
        tabs(f"extra_{g}_albumsub", 128, TABS[g], JPTABS[g], True)
        tabs(f"extra_af{g}_onsub", 0, TABS[g], JPTABS[g], False)
    bgs()
    (ROOT / "gfx/extra.tsv").write_text("\n".join(TSV) + "\n", encoding="utf-8")
    (ROOT / "gfx/extra.manifest.tsv").write_text("\n".join(MAN) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
