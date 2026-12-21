"""Write build/strings.tsv (id<TAB>hex_id) for textcover.py and qa_gate.py --cover.

    python -X utf8 tools/strings.py [--out build/strings.tsv]

ID encoding (32-bit hex, unique per displayed record / root string):
  - Story scripts (script/story/<stem>.json):  (game << 24) | (script_id << 12) | rec_idx
      game      = 1..3 (DoM1..DoM3)
      script_id = OV3 NAME_TABLE index (0..340, matching warp.lua story.id)
      rec_idx   = 1-based text/choice record number in the script (matching warp.lua VIEW v.k)
      All entries belonging to the same op 1 choice record share rec_idx (all options render together).
  - /namelist1.mes (speaker names):            (0x04 << 24) | index
  - Remaining 16 root .mes files (excluding data-only common.mes), sorted alphabetically by stem:
      ((0x05 + file_idx) << 24) | index
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/debug"))

ROOT_FILES = [
    "dom1chara",
    "dom2chara",
    "dom3chara",
    "endtitledom1",
    "endtitledom2",
    "endtitledom3",
    "extraopen",
    "mapmove",
    "nameinput",
    "orochiendroll",
    "playername",
    "saveload",
    "soundnamedom1",
    "soundnamedom2",
    "soundnamedom3",
    "strindex",
]
ROOT_TAG = {stem: 0x05 + i for i, stem in enumerate(ROOT_FILES)}
ROOT_TAG["namelist1"] = 0x04


def build_table(rom_path: Path | None = None) -> list[tuple[str, int]]:
    import ndspy.rom
    from gen_scenes import script_table
    from mes_records import load, records

    rom = ndspy.rom.NintendoDSRom.fromFile(str(rom_path or (ROOT / "rom/Days of Memories (Japan).nds")))
    last_id: dict[tuple[int, str], int] = {}
    for g, i, name in script_table(rom):
        if name:
            last_id[(g, name)] = i
    by_name = {name: (g, i) for (g, name), i in last_id.items()}

    rows: list[tuple[str, int]] = []
    # Root .mes entries (skip data-only entries such as common.mes)
    for p in sorted((ROOT / "script/root").glob("*.json")):
        stem = p.stem
        if stem not in ROOT_TAG:
            continue
        tag = ROOT_TAG[stem]
        doc = json.loads(p.read_text(encoding="utf-8"))
        for e in doc["entries"]:
            if e.get("data"):
                continue
            rows.append((e["id"], (tag << 24) | int(e["index"])))

    # Story .mes entries
    for p in sorted((ROOT / "script/story").glob("*.json")):
        stem = p.stem
        g, sid = by_name[stem]
        recs = [off for off, op, _ in records(load(rom, stem)) if op <= 1]
        off_to_k = {off: k for k, off in enumerate(recs, 1)}
        doc = json.loads(p.read_text(encoding="utf-8"))
        for e in doc["entries"]:
            k = off_to_k[int(e["addr"], 16)]
            rows.append((e["id"], (g << 24) | (sid << 12) | k))
    return rows


def write_strings(out_path: Path, rom_path: Path | None = None) -> int:
    rows = build_table(rom_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# id\thex_id"] + [f"{eid}\t{code:08X}" for eid, code in rows]
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(rows)


def write_root_sigs_lua(out_path: Path, rom_path: Path | None = None) -> None:
    """Write a Lua table of unique (w0, w24, optional w52) RAM signatures for every root .mes in the built ROM."""
    import mes
    import ndspy.lz10
    import ndspy.rom

    rom = ndspy.rom.NintendoDSRom.fromFile(str(rom_path or (ROOT / "build/dom_en.nds")))
    fmap = dict(mes.walk_nitrofs(rom.filenames))
    lines = ["return {"]
    for stem, tag in sorted(ROOT_TAG.items(), key=lambda x: x[1]):
        raw = ndspy.lz10.decompress(rom.files[fmap[stem + ".mes"]])
        w0 = int.from_bytes(raw[0:4], "little")
        # saveload.mes is patched in-place by FormatNumber at +4..+0x45; w0 ("20" = 0xD190D192) is unique & constant.
        if stem == "saveload":
            w24_s, w52_s = "nil", "nil"
        else:
            w24_s = f"0x{int.from_bytes(raw[24:28], 'little'):08X}"
            w52_s = f"0x{int.from_bytes(raw[52:56], 'little'):08X}" if len(raw) >= 64 else "nil"
        lines.append(f'  {{ tag = 0x{tag:02X}, name = "{stem}", w0 = 0x{w0:08X}, w24 = {w24_s}, w52 = {w52_s} }},')
    lines.append("}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "build/strings.tsv")
    args = ap.parse_args(argv)
    n = write_strings(args.out)
    print(f"wrote {args.out} ({n} strings)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
