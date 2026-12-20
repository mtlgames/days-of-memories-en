"""Generate tbl/jp.tbl from the verified /Font_DOM.nbfc character map (docs/re/font.md)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tbl" / "jp.tbl"

HW_CHARS = (
    " ,.·:?!_'()-<>¥#&0123456789ABCDE"  # row 0x00 (32)
    "FGHIJKLMNOPRSTUVWXYabcdefghiklmn"   # row 0x01 (32)
    "oprstuwyz"                          # row 0x02 cols 0..8 (9)
)

FW_LIST = (
    "　、。，．・：？！々ー" +          # row 0x02 cols 10..30 (11)
    "―／～…‘’“”（）「」『』－×" +      # row 0x03 (16)
    "＝＜＞％＃＆＠☆◎♪０１２３４５" +    # row 0x04 (16)
    "６７８９ＡＢＣＤＥＦＧＨＩＪＫＬ" +    # row 0x05 (16)
    "ＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂ" +    # row 0x06 (16)
    "ｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒ" +    # row 0x07 (16)
    "ｓｔｕｖｗｘｙｚぁあぃいぅうぇえ" +    # row 0x08 (16)
    "ぉおかがきぎくぐけげこごさざしじ" +    # row 0x09 (16)
    "すずせぜそぞただちぢっつづてでと" +    # row 0x0A (16)
    "どなにぬねのはばぱひびぴふぶぷへ" +    # row 0x0B (16)
    "べぺほぼぽまみむめもゃやゅゆょよ" +    # row 0x0C (16)
    "らりるれろわをんァアィイゥウェエ" +    # row 0x0D (16)
    "ォオカガキギクグケゲコゴサザシジ" +    # row 0x0E (16)
    "スズセゼソゾタダチヂッツヅテデト" +    # row 0x0F (16)
    "ドナニヌネノハバパヒビピフブプヘ" +    # row 0x10 (16)
    "ベペホボポマミムメモャヤュユョヨ" +    # row 0x11 (16)
    "ラリルレロワヲンヴヶ"               # row 0x12 cols 0..18 (10)
)

L2_KANJI = (
    "丼傲儂儚凛凰刹厠吼呵咎呟咫啖埒奢奸孵峙巫悸悴愕愧慄慟憔憑戌掟摯朦朧楔檻"
    "沐淹渾炒煌熾爛狆璧瓊甦瘍眩瞑祟祓穢筐絆綺罠羞翔蓆裔貶賽贅踪遽鍼騙"
)


def build_lines() -> list[str]:
    lines = [
        "# Days of Memories (NDS) /Font_DOM.nbfc character table (docs/re/font.md)",
        "# Control codes",
        "5C503131={P11}",
        "5C503232={P22}",
        "5C50={P}",
        "5C6E={n}",
        "5C48={H}",
        "5C57={W}",
        "5C72={r}",
        "",
        "# Half-width glyphs (col_byte = 0x80 | col, row_byte = row)",
    ]
    for idx, ch in enumerate(HW_CHARS):
        col = idx % 32
        row = idx // 32
        val = r"\s" if ch == " " else ch
        lines.append(f"{0x80 | col:02X}{row:02X}={val}")

    lines.extend(["", "# Full-width punctuation, alphanumerics, kana (rows 0x02..0x12)"])
    pos = 2 * 16 + 5
    for i, ch in enumerate(FW_LIST):
        slot = pos + i
        col = (slot % 16) * 2
        row = slot // 16
        lines.append(f"{col:02X}{row:02X}={ch}")

    lines.extend(["", "# JIS X 0208 Level 1 kanji (2,965 glyphs, rows 0x12..0xCB)"])
    l1 = []
    for ku in range(16, 48):
        for ten in range(1, 95):
            try:
                l1.append(bytes([0xA0 + ku, 0xA0 + ten]).decode("euc_jp"))
            except UnicodeDecodeError:
                pass
    assert len(l1) == 2965
    pos_l1 = 0x12 * 16 + 10
    for i, ch in enumerate(l1):
        slot = pos_l1 + i
        col = (slot % 16) * 2
        row = slot // 16
        lines.append(f"{col:02X}{row:02X}={ch}")

    lines.extend(["", "# Extra JIS Level 2 kanji (67 glyphs, rows 0xCB..0xD0)"])
    assert len(L2_KANJI) == 67
    pos_l2 = pos_l1 + len(l1)
    for i, ch in enumerate(L2_KANJI):
        slot = pos_l2 + i
        col = (slot % 16) * 2
        row = slot // 16
        lines.append(f"{col:02X}{row:02X}={ch}")

    return lines


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = build_lines()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
