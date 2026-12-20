"""Heroine nameplates (group plates): erase the JP name (rows 0-20, above the rule at row 21), letter the English name.

    python -X utf8 tools/gfx_plates.py   -> gfx/out/plates/<name>.png, gfx/plates.tsv, gfx/plates.manifest.tsv
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from letter import draw, measure  # noqa: E402

NAMES = {
    "athena": ("麻宮 アテナ", "Athena Asamiya"), "chizuru": ("神楽 ちづる", "Chizuru Kagura"),
    "fio": ("フィオリーナ･ジェルミ", "Fiolina Germi"), "hotaru": ("双葉 ほたる", "Hotaru Futaba"),
    "iroha": ("いろは", "Iroha"), "jenny": ("B・ジェニー", "B. Jenet"), "kasumi": ("藤堂 香澄", "Kasumi Todoh"),
    "king": ("キング", "King"), "kisarah": ("キサラ・ウェストフィールド", "Kisarah Westfield"),
    "kula": ("クーラ・ダイアモンド", "Kula Diamond"), "leona": ("レオナ・ハイデルン", "Leona Heidern"),
    "mai": ("不知火 舞", "Mai Shiranui"), "mary": ("ブルー・マリー", "Blue Mary"), "mature": ("マチュア", "Mature"),
    "mikoto": ("命", "Mikoto"), "mina": ("真鏡名 ミナ", "Mina Majikina"), "nakoruru": ("ナコルル", "Nakoruru"),
    "rinka": ("吉野 凛花", "Rinka Yoshino"), "saya": ("サヤ", "Saya"), "shiki": ("色", "Shiki"),
    "shino": ("詩乃", "Shino"), "shizuku": ("巳沢 雫", "Shizuku Misawa"), "yuri": ("ユリ・サカザキ", "Yuri Sakazaki"),
}
PAPER, WHITE, INK = (248, 240, 240), (248, 248, 248), (232, 0, 136)  # paper, outline, fill: from the original pixels
RULE_Y = 21


def main():
    out = ROOT / "gfx/out/plates"
    out.mkdir(parents=True, exist_ok=True)
    tsv, man = [], []
    for n, (jp, en) in NAMES.items():
        img = Image.open(ROOT / f"work/gfx/orig/{n}_bg_names.png").convert("RGB")
        for y in range(RULE_Y):
            for x in range(img.width):
                img.putpixel((x, y), PAPER)
        track = 0
        w = measure(en, bold=True)
        if w + 4 > img.width:
            track = -1
        draw(img, 3, 5, en, INK, outline=WHITE, bold=True, track=track)
        img.save(out / f"{n}.png")
        tsv.append(f"{n}.png\t{jp}\t{en}")
        man.append(f"plates\tgfx/out/plates/{n}.png\t{n}_bg_namec.bin\tathena_bg_names.bin\tathena_p_name.bin\t13\t8\t0\t0")
    (ROOT / "gfx/plates.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    (ROOT / "gfx/plates.manifest.tsv").write_text("\n".join(man) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
