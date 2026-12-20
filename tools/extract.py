"""Extract all 883 .mes text files from the checked Japanese ROM into script/.

Refuses to overwrite existing files unless --force is passed (dump never clobbers English).
"""
import argparse
import json
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import mes  # noqa: E402
from tbl import Table  # noqa: E402

ROM = ROOT / "rom" / "Days of Memories (Japan).nds"
TBL = ROOT / "tbl" / "jp.tbl"
SCRIPT = ROOT / "script"


def _write_json(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def extract_all(rom_path: Path = ROM, tbl_path: Path = TBL, out_dir: Path = SCRIPT, force: bool = False) -> dict:
    check_rom.check()
    tbl = Table.load(tbl_path)
    rom = ndspy.rom.NintendoDSRom(rom_path.read_bytes())

    files = mes.walk_nitrofs(rom.filenames)
    root_mes = [(n, fid) for n, fid in files if n.lower().endswith(".mes") and "/" not in n]
    script_mes = [(n, fid) for n, fid in files if n.startswith("Script/") and n.lower().endswith(".mes")]
    other_mes = [(n, fid) for n, fid in files if n.lower().endswith(".mes") and "/" in n and not n.startswith("Script/")]
    if other_mes:
        raise ValueError(f"unexpected .mes paths: {other_mes}")

    if not force:
        existing = list(out_dir.glob("root/*.json")) + list(out_dir.glob("story/*.json"))
        if existing:
            sys.exit(f"refusing to overwrite {len(existing)} existing files in {out_dir} (pass --force)")

    # Parse namelist1.mes first so scenario entries carry speaker names.
    nl_raw = bytes(rom.getFileByName("namelist1.mes"))
    nl_data = ndspy.lz10.decompress(nl_raw) if nl_raw[:1] == b"\x10" else nl_raw
    nl_doc = mes.parse_root_mes(nl_data, tbl, "namelist1")
    speakers = [e["jp"] for e in nl_doc["entries"]]

    seen_ids: set[str] = set()
    root_count = 0
    story_count = 0
    empty_scripts: list[str] = []
    entry_count = 0

    for n, fid in root_mes:
        stem = Path(n).stem
        raw = bytes(rom.files[fid])
        data = ndspy.lz10.decompress(raw) if raw[:1] == b"\x10" else raw
        doc = mes.parse_root_mes(data, tbl, stem)
        rebuilt = mes.build_root_mes(doc, tbl, use_en=False, align4=False)
        if rebuilt != data:
            raise AssertionError(f"roundtrip mismatch on {n}")
        for e in doc["entries"]:
            if e["id"] in seen_ids:
                raise AssertionError(f"duplicate id {e['id']}")
            seen_ids.add(e["id"])
            entry_count += 1
        _write_json(out_dir / "root" / f"{stem}.json", doc)
        root_count += 1

    for n, fid in script_mes:
        stem = Path(n).stem
        raw = bytes(rom.files[fid])
        data = ndspy.lz10.decompress(raw) if raw[:1] == b"\x10" else raw
        doc = mes.parse_script_mes(data, tbl, stem, speakers=speakers)
        rebuilt = mes.build_script_mes(data, doc, tbl, use_en=False)
        if rebuilt != data:
            raise AssertionError(f"roundtrip mismatch on {n}")
        if not doc["entries"]:
            empty_scripts.append(n)
            continue
        for e in doc["entries"]:
            if e["id"] in seen_ids:
                raise AssertionError(f"duplicate id {e['id']}")
            seen_ids.add(e["id"])
            entry_count += 1
        _write_json(out_dir / "story" / f"{stem}.json", doc)
        story_count += 1

    return {
        "root_files": root_count,
        "story_files": story_count,
        "empty_scripts": empty_scripts,
        "entries": entry_count,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract all .mes files into script/")
    ap.add_argument("--force", action="store_true", help="Overwrite existing JSON files in script/")
    args = ap.parse_args(argv)
    stats = extract_all(force=args.force)
    print(
        f"extracted {stats['entries']} entries across {stats['root_files']} root + "
        f"{stats['story_files']} story files ({len(stats['empty_scripts'])} flag-only scripts skipped)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
