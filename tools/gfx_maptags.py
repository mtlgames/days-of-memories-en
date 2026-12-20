"""Map location tags (group maptags): 6 OBJ 4bpp sheets, 8-9 tags each, off (blue) and on (red) twins.

A tag is two sprites in the 8-tile-wide sheet, 48 tiles per tag: a 64x32 sprite (tiles 0-31, 64x24 used) and a 32x32
sprite (tiles 32-47) of which 16x24 is used (it carries the tag's right end). They are stitched into an 80x24 canvas,
the interior (x 2-77, y 2-15, inside the 2 px frame) is relettered, and the pixels go back where they came from.

    python -X utf8 tools/gfx_maptags.py   -> gfx/out/maptags/*.png, gfx/maptags.tsv, gfx/maptags.manifest.tsv
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

# (sheet pixel rect x, y, w, h  ->  canvas x, y), relative to the tag's first sheet row
PARTS = [(0, 0, 64, 24, 0, 0), (0, 32, 16, 8, 64, 0), (32, 32, 16, 8, 64, 8), (0, 40, 16, 8, 64, 16)]
# off: fill, text outline, text fill;  on: the same in the selected (red) palette. All present in the original sheets.
STYLE = {"off": ((248, 248, 168), (8, 40, 208), (0, 248, 248)), "on": ((248, 232, 24), (240, 8, 0), (248, 248, 248))}
KEEP = {"OROCHI", "NESTS"}  # Latin already
SHEETS = {
    "map1": [("清嶺学園", "Seirei Academy"), ("柔剣部道場", "Judo-Kendo Dojo"), ("イリュージョン", "Illusion"),
             ("ネオジオランド", "NeoGeo Land"), ("極限流道場", "Kyokugen Dojo"), ("OROCHI", "OROCHI"),
             ("繁華街", "Downtown"), ("アパート", "Apartment")],
    "map2": [("清嶺学園", "Seirei Academy"), ("清嶺大学", "Seirei University"), ("イリュージョン", "Illusion"),
             ("繁華街", "Downtown"), ("ネオジオワールド", "NeoGeo World"), ("NESTS", "NESTS"),
             ("神楽神社", "Kagura Shrine"), ("アパート", "Apartment")],
    "map3": [("寺子屋橘", "Tachibana School"), ("むささび屋", "Musasabiya"), ("城下町", "Castle Town"),
             ("ねおじ山", "Mt. Neoji"), ("枯華院", "Koka-in"), ("剣術道場", "Sword Dojo"), ("河原", "Riverbank"),
             ("まいほうむ", "My Home"), ("修行", "Training")],
}


def tag_rects(i):
    y0 = i * 48
    return [(sx, y0 + sy, w, h, cx, cy) for sx, sy, w, h, cx, cy in PARTS]


def main():
    out = ROOT / "gfx/out/maptags"
    out.mkdir(parents=True, exist_ok=True)
    tsv, man = [], []
    for g, tags in SHEETS.items():
        for st, (fill, edge, ink) in STYLE.items():
            name = f"{g}move_name{st}_obj"
            sheet = Image.open(ROOT / f"work/gfx/orig/{name}.png").convert("RGB")
            assert sheet.height == 48 * len(tags), (name, sheet.size)
            res = sheet.copy()
            for i, (jp, en) in enumerate(tags):
                if jp in KEEP:
                    continue
                cv = Image.new("RGB", (80, 24))
                for sx, sy, w, h, cx, cy in tag_rects(i):
                    cv.paste(sheet.crop((sx, sy, sx + w, sy + h)), (cx, cy))
                assert cv.getpixel((78, 8)) == cv.getpixel((1, 8)) != fill, (name, i)  # right frame where expected
                for y in range(2, 16):
                    for x in range(2, 78):
                        cv.putpixel((x, y), fill)
                track = 0 if measure(en) + 2 <= 76 else -1
                label = en.replace(" ", "  ") if track == -1 else en  # keep word outlines separated when tightly tracked
                w = measure(label, track=track)
                assert w + 2 <= 76, (name, en, w)
                draw(cv, 2 + (76 - w) // 2, 3, label, ink, outline=edge, bold=False, track=track)
                for sx, sy, w_, h, cx, cy in tag_rects(i):
                    res.paste(cv.crop((cx, cy, cx + w_, cy + h)), (sx, sy))
            res.save(out / f"{name}.png")
            tsv.append(f"{name}.png\t" + " | ".join(t[0] for t in tags) + "\t" + " | ".join(t[1] for t in tags))
            man.append(f"maptags\tgfx/out/maptags/{name}.png\t{name}.nbfcn\t\t{name}.nbfpn\t0\t4\t0\t8")
    (ROOT / "gfx/maptags.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / "gfx/maptags.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
