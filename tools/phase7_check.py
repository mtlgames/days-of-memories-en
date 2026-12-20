"""Phase 7 gate (insert, fit, check): one command.

    python -X utf8 tools/phase7_check.py

1. Builds the English ROM in memory (build.build_bytes) with the redrawn graphics.
2. Leaf diff: only NitroFS files the build means to touch changed (translated .mes, the font, gfx/manifest.tsv
   char/screen files, ARM9 overlays); every manifest file and every translated .mes did change.
3. Re-extract: every built .mes parses back with tbl/en.tbl and each entry reads its English (or its JP when it
   has none); a translated entry that still decodes with kana/kanji fails (leftover Japanese).
4. batches.py lint and the phase-5 box gate (tools/phase5_check.py: boxes.py widths, ARM tests).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import gfx  # noqa: E402
import mes  # noqa: E402
import tbl  # noqa: E402

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
HEX = re.compile(r"\[([0-9A-F]{2})\]")


def unpack(data):
    return ndspy.lz10.decompress(data) if data[:1] == b"\x10" else bytes(data)


def main():
    fails = []
    orig_bytes = build.ROM.read_bytes()
    orig = ndspy.rom.NintendoDSRom(orig_bytes)
    new = ndspy.rom.NintendoDSRom(build.build_bytes(orig_bytes, english=True))
    names = {fid: path for path, fid in mes.walk_nitrofs(orig.filenames)}
    docs = build._load_script_docs()
    want_mes = {d["file"] for _, d in docs if any(e.get("en") for e in d["entries"])}
    want_gfx = {r["char"] for r in gfx.rows()}  # screens may change too (split tiles) but need not

    changed = {names.get(fid, f"#{fid}") for fid in range(len(orig.files))
               if unpack(orig.files[fid]) != unpack(new.files[fid])}
    screens = {r["screen"] for r in gfx.rows() if r["screen"]}
    other = sorted(c for c in changed - want_mes - want_gfx - screens - {"Font_DOM.nbfc"} if not c.startswith("#"))
    unchanged = sorted((want_mes | want_gfx) - changed)
    print(f"leaf diff: {len(changed)} files changed; unexpected {other[:5]}; expected but unchanged {unchanged[:5]}")
    if other or unchanged:
        fails.append("leaf diff")

    en_tbl = tbl.Table.load(str(build.EN_TBL_PATH))
    fid_of = {path: fid for fid, path in names.items()}
    bad, total = [], 0
    for _, doc in docs:
        if doc["file"] not in want_mes:
            continue
        data = unpack(new.files[fid_of[doc["file"]]])
        stem = Path(doc["file"]).stem
        parsed = (mes.parse_root_mes(data, en_tbl, stem) if doc["format"] == "root"
                  else mes.parse_script_mes(data, en_tbl, stem))
        if len(parsed["entries"]) != len(doc["entries"]):
            bad.append(f"{doc['file']}: {len(parsed['entries'])} entries built, {len(doc['entries'])} in script")
            continue
        # ids are byte offsets, which move once English changes lengths: pair entries by order
        for b, e in zip(parsed["entries"], doc["entries"]):
            want, got = e.get("en") or e["jp"], b["jp"]
            if stem == "playername":  # 1-byte ASCII names, 0xFF-padded (docs/re/engine_en.md)
                got = bytes(int(h, 16) for h in HEX.findall(got)).rstrip(b"\xff").decode("ascii", "replace")
            total += 1
            if got != want:
                bad.append(f"{e['id']}: built {got!r} != {want!r}")
            elif e.get("en") and JP.search(got):
                bad.append(f"{e['id']}: Japanese left in {got!r}")
    print(f"re-extract: {total - len(bad)}/{total} entries read back as written")
    for line in bad[:10]:
        print("  " + line)
    if bad:
        fails.append("re-extract")

    for cmd in (["tools/batches.py", "lint"], ["tools/phase5_check.py"]):
        r = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8")
        print(f"{cmd[0]}: " + " | ".join((r.stdout + r.stderr).strip().splitlines()[-2:]))
        if r.returncode:
            fails.append(cmd[0])

    print("FAIL: " + "; ".join(fails) if fails else "phase 7 OK")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
