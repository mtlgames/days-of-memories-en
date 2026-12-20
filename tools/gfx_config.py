"""Config / save / load / log graphics (group config).

    python -X utf8 tools/gfx_config.py   -> gfx/out/config/<name>.png, gfx/config.tsv, gfx/config.manifest.tsv
Originals: work/gfx/orig/*.png (render commands in work/gfx/config.txt; saveloadobj and talkobj rendered with --cols 8 / 4).
Helpers shared with tools/gfx_hud.py.
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from gfx_hud import ORIG, colfill, get_sprite, put, put_sprite, rowfill, wipe  # noqa: E402
from letter import draw  # noqa: E402

WHITE = (248, 248, 248)
BLUE_BTN, BLUE_INK = (120, 192, 240), (16, 104, 248)
YEL_BTN, YEL_INK = (248, 248, 32), (232, 0, 96)
PILL, PILL_HALO = (232, 0, 120), (248, 144, 184)
G = (0, 248, 0)

tsv, man, used = [], [], {}


def row(name, char, screen, pal, w, cols, palidx=0):
    man.append(f"config\tgfx/out/config/{name}.png\t{char}\t{screen}\t{pal}\t{w}\t8\t{palidx}\t{cols}")


def keep(img, name, jp, en):
    img.save(ROOT / f"gfx/out/config/{name}.png")
    tsv.append(f"{name}.png\t{jp}\t{en}")


def button(img, rect, fill, cx, cy, text, ink, outline):
    wipe(img, rect, fill)
    put(img, cx, cy, text, ink, outline=outline, bold=True)


def main():
    (ROOT / "gfx/out/config").mkdir(parents=True, exist_ok=True)

    # --- option_window: Config window (title pill + Save / Load / Text Speed)
    img = Image.open(ORIG / "option_window_bg_option_windows.png").convert("RGB")
    wipe(img, (44, 5, 132, 18), PILL)
    put(img, 87, 12, "Config", WHITE, outline=PILL_HALO)
    for y, t in ((36, "Save"), (68, "Load"), (100, "Text Speed")):
        button(img, (20, y - 11, 156, y + 10), BLUE_BTN, 87, y, t, BLUE_INK, WHITE)  # rects: rectcover on the original
    keep(img, "option_windows", "コンフィグ / セーブ / ロード / メッセージ速度", "Config / Save / Load / Text Speed")
    row("option_windows", "option_window_bg_option_windowc.bin", "option_window_bg_option_windows.bin", "option_window_p_option_window.bin", 32, 0)

    # --- option_window: the same three buttons, blue (off) and yellow (selected)
    img = Image.open(ORIG / "option_window_bg_option_switchs.png").convert("RGB")
    for y0 in (0, 24, 48):
        t = ("Save", "Load", "Text Speed")[y0 // 24]
        button(img, (13, y0 + 1, 147, y0 + 22), BLUE_BTN, 80, y0 + 12, t, BLUE_INK, WHITE)
        button(img, (13, y0 + 72, 147, y0 + 94), YEL_BTN, 80, y0 + 84, t, YEL_INK, WHITE)
    keep(img, "option_switchs", "セーブ / ロード / メッセージ速度", "Save / Load / Text Speed")
    row("option_switchs", "option_window_bg_option_windowc.bin", "option_window_bg_option_switchs.bin", "option_window_p_option_window.bin", 32, 0)

    # --- speed: Text Speed window (Normal / Fast / Page), blue panel at left, yellow (selected) twins at right
    img = Image.open(ORIG / "speed_bg_speeds.png").convert("RGB")
    wipe(img, (20, 8, 104, 22), PILL)
    put(img, 62, 16, "Text Speed", WHITE, outline=PILL_HALO)
    for i, t in enumerate(("Normal", "Fast", "Page")):
        button(img, (38, 33 + 32 * i, 106, 54 + 32 * i), BLUE_BTN, 70, 44 + 32 * i, t, (16, 88, 224), WHITE)
        button(img, (156, 3 + 24 * i, 226, 21 + 24 * i), YEL_BTN, 190, 13 + 24 * i, t, PILL, WHITE)
    keep(img, "speed", "メッセージ速度 / 普通 / 速い / ページ", "Text Speed / Normal / Fast / Page")
    row("speed", "speed_bg_speedc.bin", "speed_bg_speeds.bin", "speed_p_speed.bin", 32, 0)

    # --- load_save_u (top screen): headings on a soft gradient; text pixels get the clean row above them
    img = Image.open(ORIG / "load_save_u_bg_load_us.png").convert("RGB")
    colfill(img, (0, 1, 140, 20), lambda y: 0)
    draw(img, 4, 1, "File Select", (232, 0, 136), bold=False, scale=2)
    colfill(img, (0, 193, 62, 211), lambda y: 191)
    draw(img, 4, 193, "Save", (232, 0, 136), bold=False, scale=2)
    keep(img, "load_save_u", "ファイルセレクト / セーブ", "File Select / Save")
    row("load_save_u", "load_save_u_bg_load_uc.bin", "load_save_u_bg_load_us.bin", "load_save_u_p_load_u.bin", 32, 0)

    # --- load_save_b (bottom screen): the three page tabs, one image per active tab
    navy = (0, 48, 72)
    for n in (1, 2, 3):
        name = f"page0{n}s"
        img = Image.open(ORIG / f"load_save_b_bg_{name}.png").convert("RGB")
        for k, a in enumerate((8, 88, 168)):
            rowfill(img, (a + 9, 11, a + 66, 24), a + 6)
            put(img, a + 36, 18, f"Page {k + 1}", WHITE, outline=navy, bold=True)
        keep(img, f"load_save_b_{name}", "1ページ / 2ページ / 3ページ", "Page 1 / Page 2 / Page 3")
        row(f"load_save_b_{name}", "load_save_b_bg_page01c.bin", f"load_save_b_bg_{name}.bin", "load_save_b_p_load_b.bin", 32, 0)

    # --- saveloadobj (OBJ, cols 8): "Return to Title" (3 sprites 64x32 = 192 px, yellow and pink), Yes / No, page tabs
    img = Image.open(ORIG / "saveloadobj.png").convert("RGB")
    for t0, outline in ((48, (240, 0, 72)), (144, (104, 0, 0))):
        c = Image.new("RGB", (192, 32), G)
        for i in range(3):
            c.paste(get_sprite(img, 8, t0 + 32 * i, 8, 4), (64 * i, 0))
        rowfill(c, (44, 3, 146, 19), 40)
        put(c, 91, 10, "Return to Title", WHITE, outline=outline, bold=True)
        for i in range(3):
            put_sprite(img, 8, t0 + 32 * i, 8, 4, c.crop((64 * i, 0, 64 * i + 64, 32)))
    # Yes / No: 64x32 sprites; grey (black outline) and yellow (red outline) twins
    for t0, text, outline in ((240, "Yes", (0, 0, 0)), (272, "Yes", (240, 0, 72)), (304, "No", (0, 0, 0)), (336, "No", (240, 0, 72))):
        s = get_sprite(img, 8, t0, 8, 4)
        ref = (s.getpixel((6, 14)), s.getpixel((58, 14)))
        fill = Counter(s.crop((8, 5, 57, 27)).getdata()).most_common(1)[0][0]  # the face, not the outline at (10, 14)
        wipe(s, (5, 4, 57, 26), fill, t=40, grow=1)
        put(s, 32, 15, text, WHITE, outline=outline, bold=True, scale=2)
        put_sprite(img, 8, t0, 8, 4, s)
    # tabs: faded 64x16 (tiles 368/416/464) and active 64x32 (512/560/608)
    for k, (ta, tb) in enumerate(((368, 512), (416, 560), (464, 608))):
        s = get_sprite(img, 8, ta, 8, 2)
        rowfill(s, (9, 3, 63, 15), 5)
        put(s, 38, 9, f"Page {k + 1}", WHITE, outline=(224, 160, 128))
        put_sprite(img, 8, ta, 8, 2, s)
        s = get_sprite(img, 8, tb, 8, 4)
        rowfill(s, (5, 3, 63, 16), 3)
        put(s, 36, 10, f"Page {k + 1}", WHITE, outline=(200, 16, 104))
        put_sprite(img, 8, tb, 8, 4, s)
    keep(img, "saveloadobj", "タイトルにもどる / はい / いいえ / 1ページ..3ページ", "Return to Title / Yes / No / Page 1..3")
    row("saveloadobj", "saveloadobj.nbfcn", "", "saveloadobj.nbfpn", 0, 8)

    # --- talkobj (OBJ, cols 4): the log icon ログ -> Log (32x32 sprites at tiles 32 and 48)
    img = Image.open(ORIG / "talkobj.png").convert("RGB")
    for t0, fill in ((32, (152, 176, 192)), (48, (192, 248, 200))):
        s = get_sprite(img, 4, t0, 4, 4)
        wipe(s, (3, 3, 24, 18), fill)  # ロ starts at x 3
        put(s, 14, 11, "Log", (0, 80, 0), bold=True)
        put_sprite(img, 4, t0, 4, 4, s)
    keep(img, "talkobj", "ログ", "Log")
    row("talkobj", "talkobj.nbfcn", "", "talkobj.nbfpn", 0, 4)

    (ROOT / "gfx/config.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / "gfx/config.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
