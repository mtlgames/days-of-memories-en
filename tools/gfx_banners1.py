"""Location banners, DoM1 + DoM2 + DoM3 (groups banners1, banners23): pilot recipe (erase to paper, centred text in the
original's ink/outline). Too wide -> track=-1, else two lines.  Originals: work/gfx/orig/eplace<d>_<NN>.png (see
work/gfx/banners1.txt / banners23.txt for the render command; rendered with --w 10 and map_ue_p_map_ue.bin).

    python -X utf8 tools/gfx_banners1.py   -> gfx/out/banners1|banners23/*.png, gfx/banners1|banners23.tsv + .manifest.tsv
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

D1 = {
    1: ("通学路", "School Route"), 2: ("清嶺学園", "Seirei Academy"), 3: ("教室", "Classroom"), 4: ("廊下", "Hallway"),
    5: ("柔剣部道場", "Judo-Kendo Dojo"), 6: ("イリュージョン", "Illusion"), 7: ("ネオジオランド", "NeoGeo Land"),
    8: ("極限流道場", "Kyokugen Dojo"), 10: ("繁華街", "Downtown"), 12: ("舞の部屋", "Mai's Room"),
    13: ("河川敷", "Riverbank"), 14: ("観光地", "Tourist Spot"), 15: ("街", "Town"), 16: ("工場", "Factory"),
    17: ("病院", "Hospital"), 18: ("海水浴場", "Beach"), 19: ("コンテスト会場", "Contest Hall"),
    20: ("雷門学園前", "Raimon Academy"), 21: ("武道天覧会会場", "Tournament Hall"), 22: ("ライブ会場", "Live Venue"),
    23: ("肝試し会場", "Test of Courage"), 24: ("北の廃工場", "Abandoned Factory"), 25: ("工場裏", "Behind Factory"),
    26: ("星空の見える丘", "Stargazing Hill"), 27: ("映画館", "Cinema"), 28: ("ショッピングモール", "Shopping Mall"),
    29: ("夜の工場", "Factory at Night"), 30: ("ダイアモンド家の屋敷", "Diamond Mansion"),
    31: ("舞の実家", "Mai's Family Home"), 99: ("移動", "Travel"),
}
D2 = {
    1: ("清嶺学園", "Seirei Academy"), 2: ("清嶺大学", "Seirei University"), 3: ("イリュージョン", "Illusion"),
    4: ("繁華街", "Downtown"), 5: ("ネオジオワールド", "NeoGeo World"), 7: ("神楽神社", "Kagura Shrine"),
    8: ("アパート", "Apartment"), 9: ("河川敷", "Riverbank"), 10: ("洞窟", "Cave"), 11: ("海水浴場", "Beach"),
    12: ("水着売り場", "Swimwear Shop"), 13: ("ボーリング場", "Bowling Alley"), 14: ("映画館", "Cinema"),
    15: ("海", "Sea"), 16: ("コンサート会場", "Concert Hall"), 17: ("キサラ宅前", "Kisarah's House"),
    18: ("公園", "Park"), 19: ("駅", "Station"), 20: ("街", "Town"), 99: ("移動", "Travel"),
}
D3 = {
    1: ("寺子屋橘", "Tachibana School"), 2: ("むささび屋", "Musasabiya"), 3: ("蜜蜂屋", "Mitsubachiya"),
    4: ("城下町", "Castle Town"), 5: ("ねおじ山", "Mt. Neoji"), 6: ("枯華院", "Koka-in"),
    7: ("剣術道場", "Sword Dojo"), 8: ("河原", "Riverbank"), 9: ("まいほうむ", "My Home"), 10: ("森", "Forest"),
    11: ("破れ屋", "Shabby House"), 12: ("海", "Sea"), 13: ("江坂歌舞伎座", "Esaka Kabukiza"),
    14: ("町はずれの破れ屋", "Outskirts Shack"), 15: ("呉服屋", "Kimono Shop"), 99: ("移動", "Travel"),
}
PAL = "map_ue_p_map_ue.bin"


def banner(orig_png, text, out_png):
    img = Image.open(orig_png).convert("RGB")
    W, H = img.size
    edge = Counter(img.getpixel((x, y)) for y in range(H) for x in list(range(3)) + list(range(W - 3, W)))
    paper = edge.most_common(1)[0][0]
    inner = Counter(img.getpixel((x, y)) for y in range(3, H - 3) for x in range(3, W - 3))
    ink_cols = [c for c, _ in inner.most_common() if c != paper]
    outline, ink = ink_cols[0], ink_cols[1]
    if sum(ink) < sum(outline):
        ink, outline = outline, ink
    img.paste(paper, (0, 0, W, H))
    track = 0
    lines = [text]
    sp = [i for i, c in enumerate(text) if c == " "]
    if measure(text) > W - 2:
        if measure(text, track=-1) <= W - 2:  # single-line tight tracking fits cleanly inside 24 px bar height
            track = -1
        elif sp:
            i = min(sp, key=lambda i: abs(i - len(text) / 2))
            lines = [text[:i], text[i + 1:]]
        else:
            track = -1
    lh = 10 if len(lines) == 2 else 11
    y0 = 2 if len(lines) == 2 else (H - 10) // 2
    for k, ln in enumerate(lines):
        if track < 0 and " " in ln:
            # Keep tight tracking inside words while preserving a crisp word gap so words never run together.
            words = ln.split(" ")
            ww = [measure(w, track=track) for w in words]
            for gap in (4, 3):
                tw = sum(ww) + gap * (len(words) - 1)
                if tw <= W - 2:
                    break
            assert tw <= W - 2, (text, ln, tw)
            x = (W - tw) // 2
            for w, cw in zip(words, ww):
                draw(img, x, y0 + k * lh, w, ink, outline=outline, bold=False, track=track)
                x += cw + gap
        else:
            draw(img, (W - measure(ln, track=track)) // 2, y0 + k * lh, ln, ink, outline=outline, bold=False, track=track)
            assert measure(ln, track=track) <= W - 2, (text, ln)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return len(lines), track


def run(group, jobs):
    tsv, man = [], []
    for d, tbl in jobs:
        for n, (jp, en) in tbl.items():
            name = f"eplace{d}_{n:02d}"
            r = banner(ROOT / f"work/gfx/orig/{name}.png", en, ROOT / f"gfx/out/{group}/{name}.png")
            if r != (1, 0):
                print(group, name, en, r)
            tsv.append(f"{name}.png\t{jp}\t{en}")
            man.append(f"{group}\tgfx/out/{group}/{name}.png\tinfodom{d}/eplace_{n:02d}_bg_eplace_{n:02d}c.bin\t"
                       f"infodom{d}/eplace_{n:02d}_bg_eplace_{n:02d}s.bin\tinfodom{d}/{PAL}\t10\t8\t0\t0")
    (ROOT / f"gfx/{group}.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / f"gfx/{group}.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    run("banners1", [(1, D1)])
    run("banners23", [(2, D2), (3, D3)])
