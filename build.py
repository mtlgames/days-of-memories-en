"""Build build/dom_en.nds from the checked dump.

Modes:
  python -X utf8 build.py                 -> English build (VWF font, ARM9/OV1/OV3 hooks, translated .mes)
  python -X utf8 build.py --identity      -> Byte-identical unpack/repack of original ROM (Phase 3 check)
  python -X utf8 build.py --marker --out build/dom_marker.nds
                                          -> Marker build (every translatable string replaced by [id] marker)
  python -X utf8 build.py --qa ID=TEXT    -> Override individual entry IDs (for box measurement / torture test)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import arm_patch  # noqa: E402
import check_rom  # noqa: E402
import font_en  # noqa: E402
import gfx  # noqa: E402
import lz10  # noqa: E402
import mes  # noqa: E402
import ndsrom  # noqa: E402
import tbl  # noqa: E402

ROM = ROOT / "rom" / "Days of Memories (Japan).nds"
OUT = ROOT / "build" / "dom_en.nds"
SCRIPT_DIR = ROOT / "script"
EN_TBL_PATH = ROOT / "tbl" / "en.tbl"

TOKEN_RE = re.compile(r"\{[^\}\n]*\}|\[[0-9A-Fa-f]{2}\]")
JAPANESE_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
JP_PUNCT_RE = re.compile(r"[、。，．・：？！「」『』（）〜…！-～―‘’“”]")

DEFAULT_PLAYER_NAMES = {
    "playername@000": "Murakami",
    "playername@001": "Daichi",
    "playername@002": "Amagi",
    "playername@003": "Yu",
    "playername@004": "Murakami",
    "playername@005": "Dainosuke",
}

ENGLISH_NAME_GRID = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    "0123456789#·%!?@-♪"
)


def _needs_marker(entry: dict) -> bool:
    if entry.get("data"):
        return False
    plain = TOKEN_RE.sub("", entry.get("jp") or "").strip(" 　")
    return bool(JAPANESE_RE.search(plain) or JP_PUNCT_RE.search(plain))


def _make_marker(entry: dict) -> str:
    """Build a marker string that preserves non-newline control codes and stays inside box-safe length."""
    eid = entry["id"]
    box = entry.get("box", "")
    jp = entry.get("jp", "")

    if eid in DEFAULT_PLAYER_NAMES:
        return DEFAULT_PLAYER_NAMES[eid]
    if eid == "strindex@000":
        return ENGLISH_NAME_GRID
    if box == "name_grid":
        # Keep kana/kanji picker pages intact so JP input stays valid
        return ""
    if eid == "saveload@000":
        # Keep exact fixed byte offsets patched in-place by ARM9 0x0201f5bc..0x0201f778;
        # trailing placeholder '時' (overwritten by memcpy +0x40) replaced by space so 0 JP remains.
        return jp[:-1] + " "
    if eid == "saveload@001":
        # Keep date/time offsets (+4..+0x1E); replace trailing それから (offset +0x38) with English
        return "２０００／００／００　　００：００{n}　　　　　　　　　　　　　After"
    if box == "saveload" and entry.get("index", 99) in range(2, 12):
        # 6-byte memcpy slot (3 glyphs)
        idx = entry["index"]
        labels = {
            2: " 8h", 3: "12h", 4: "15h", 5: "17h", 6: "20h",
            7: "Dra", 8: "Hrs", 9: "Shp", 10: "Mky", 11: "Dog",
        }
        return labels[idx]
    if not _needs_marker(entry):
        return ""

    # Preserve non-{n} control codes ({H}, {W}, {r}, {P}, {P11}, {P22}) in order
    codes = [t for t in TOKEN_RE.findall(jp) if t != "{n}"]
    short_id = eid.split("@")[-1]
    if box == "speaker_name":
        base = f"[{short_id}] Speaker"
        return "".join(codes) + base if codes else base
    if box == "choice":
        base = f"[{short_id}] Choice option text"
        return base + "".join(codes)
    if box in ("ending_title", "sound_title"):
        return f"[{short_id}] Sample Title Text"
    if box == "chara_profile":
        lines = [f"[{short_id}] Line {i+1}: Sample" for i in range(6)]
        return "{n}".join(lines)
    if box == "credits":
        return f"[{short_id}]{{n}}Sample Credit" if "{n}" in jp else f"[{short_id}] Credit"
    if box in ("prompt", "saveload"):
        return f"[{short_id}] Prompt message text.{{n}}Second line check."

    # Dialogue: preserve {H} page breaks and {P11}/{P22} name codes inside marker text
    parts = re.split(r"(\{H\}|\{W\}|\{r\})", jp)
    out_parts = []
    pnum = 0
    for part in parts:
        if part in ("{H}", "{W}", "{r}"):
            out_parts.append(part)
            continue
        if not part.strip(" 　") and not TOKEN_RE.search(part):
            continue
        pnum += 1
        p_codes = [t for t in TOKEN_RE.findall(part) if t in ("{P}", "{P11}", "{P22}")]
        name_bit = (" " + " ".join(p_codes)) if p_codes else ""
        if pnum == 1:
            out_parts.append(f"[{short_id}]{name_bit} Quick brown fox{{n}}jumps over the lazy dog.")
        else:
            out_parts.append(f"[{short_id}:p{pnum}]{name_bit} Next page text.")
    return "".join(out_parts)


def _load_script_docs() -> list[tuple[Path, dict]]:
    out = []
    for sub in ("root", "story"):
        d = SCRIPT_DIR / sub
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.json")):
            out.append((p, json.loads(p.read_text(encoding="utf-8"))))
    return out


def build_bytes(
    orig: bytes,
    repack_all: bool = True,
    english: bool = False,
    marker: bool = False,
    qa_overrides: dict[str, str] | None = None,
) -> bytes:
    """Rebuild the NDS ROM bytes from the clean original dump.

    When english=False, marker=False, and qa_overrides is empty, performs a byte-identical
    identity rebuild (Phase 3 test contract).
    """
    rom = ndspy.rom.NintendoDSRom(orig)

    if not english and not marker and not qa_overrides:
        if repack_all:
            lz_fids = [fid for fid in range(4, len(rom.files)) if rom.files[fid][:1] == b"\x10"]
            repacked = lz10.roundtrip_many([bytes(rom.files[fid]) for fid in lz_fids])
            for fid, data in zip(lz_fids, repacked):
                rom.files[fid] = data
        return ndsrom.save(rom, orig)

    # Engine patches: VWF font + ARM9/OV1/OV3 hooks
    files_map = dict(mes.walk_nitrofs(rom.filenames))
    font_fid = files_map["Font_DOM.nbfc"]
    rom.files[font_fid] = font_en.patch_font(bytes(rom.files[font_fid]))
    arm_patch.apply_all(rom)
    for note in gfx.apply(gfx.rom_files(rom)):  # redrawn graphics text (gfx/manifest.tsv)
        print(note)

    # Rebuild modified .mes files
    en_tbl = tbl.Table.load(str(EN_TBL_PATH))
    overrides = qa_overrides or {}
    to_compress: list[tuple[int, bytes]] = []

    for _, doc in _load_script_docs():
        nitro_path = doc["file"]
        fid = files_map[nitro_path]
        changed = False
        entries = doc["entries"]

        if marker or overrides:
            patched_entries = []
            for e in entries:
                e2 = dict(e)
                eid = e2["id"]
                if eid in overrides:
                    e2["en"] = overrides[eid]
                    changed = True
                elif marker:
                    m = _make_marker(e2)
                    if m:
                        e2["en"] = m
                        changed = True
                elif e2.get("en"):
                    changed = True
                patched_entries.append(e2)
            doc_use = dict(doc, entries=patched_entries)
        else:
            changed = any(bool(e.get("en")) for e in entries)
            doc_use = doc

        if not changed:
            continue

        if doc_use["format"] == "root":
            built_mes = mes.build_root_mes(doc_use, en_tbl, use_en=True, align4=True)
        else:
            orig_mes = ndspy.lz10.decompress(rom.files[fid])
            built_mes = mes.build_script_mes(orig_mes, doc_use, en_tbl, use_en=True)
        to_compress.append((fid, built_mes))

    # Compress all modified .mes files (use fast standard ndspy.lz10.compress for modified files,
    # or tools/lz10.compress; ndspy.lz10.compress is fast C/Python and BIOS-compatible, 4-byte padded).
    for fid, raw in to_compress:
        comp = ndspy.lz10.compress(raw)
        if len(comp) % 4:
            comp += b"\x00" * (4 - (len(comp) % 4))
        rom.files[fid] = comp

    return ndsrom.save(rom, orig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build build/dom_en.nds")
    ap.add_argument("--out", type=Path, default=OUT, help="Output NDS path")
    ap.add_argument("--identity", action="store_true", help="Byte-identical unpack/repack of original ROM")
    ap.add_argument("--marker", action="store_true", help="Build marker ROM with [id] placeholder text")
    ap.add_argument(
        "--qa",
        action="append",
        default=[],
        metavar="ID=TEXT",
        help="Override a single entry id with TEXT (may be repeated)",
    )
    args = ap.parse_args(argv)

    qa_map: dict[str, str] = {}
    for item in args.qa:
        if "=" not in item:
            raise SystemExit(f"--qa expects ID=TEXT, got {item!r}")
        k, v = item.split("=", 1)
        qa_map[k] = v

    check_rom.check()
    orig = ROM.read_bytes()
    built = build_bytes(
        orig,
        repack_all=True,
        english=not args.identity,
        marker=args.marker,
        qa_overrides=qa_map,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(built)
    if not args.identity and not args.marker and not qa_map:
        import strings
        strings.write_strings(args.out.parent / "strings.tsv", ROM)
    rel = args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out
    print(f"built {rel} ({len(built):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
