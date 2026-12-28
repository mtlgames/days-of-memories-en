"""Every jump and resume offset in every English script lands on the same instruction as in the Japanese one (issue #1).

    python -X utf8 tests/test_script_offsets.py ROM     check a built ROM; exit 1 and list the bad offsets
"""
import json
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import mes  # noqa: E402
from tbl import Table  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories (Japan).nds"


def targets(data):
    """[(op, index of the instruction its offset points to, or a 'bad' string)] for every op that holds one."""
    insts = list(mes._iter_instructions(data))
    index = {off: i for i, (off, _, _) in enumerate(insts)}
    index[len(data)] = len(insts)
    out = []
    for off, op, raw in insts:
        if op in (2, 3):
            to = off + struct.unpack_from("<h", raw, 8)[0]
        elif op == 0x29:
            rel = struct.unpack_from("<h", raw, 2)[0]
            to = off + (rel or struct.unpack_from("<i", raw, 4)[0])  # 0 = the 32-bit form (arm_patch.py)
        elif op in (0x1F, 0x23):
            to = struct.unpack_from("<H", raw, 2 if op == 0x1F else 4)[0]
        else:
            continue
        out.append((op, index.get(to, f"bad {to:#x} at {off:#x}")))
    return out


def scripts(rom):
    return {n: ndspy.lz10.decompress(bytes(rom.files[fid]))
            for n, fid in mes.walk_nitrofs(rom.filenames) if n.startswith("Script/") and n.endswith(".mes")}


def wrong(jp, en):
    return [f"{name} op {a[0]:#x}: {b[1]}, want instruction {a[1]}"
            for name in jp for a, b in zip(targets(jp[name]), targets(en[name]), strict=True) if a != b]


@pytest.mark.skipif(not ROM_PATH.is_file(), reason="no dump (clone without ROM)")
def test_offsets_survive_translation():
    jp = scripts(ndspy.rom.NintendoDSRom(ROM_PATH.read_bytes()))
    ops = [op for d in jp.values() for op, _ in targets(d)]
    assert (len(jp), ops.count(0x1F), ops.count(0x23)) == (865, 18, 52)
    tbl = Table.load(ROOT / "tbl" / "en.tbl")
    en = {}
    for name, data in jp.items():
        path = ROOT / "script" / "story" / f"{Path(name).stem}.json"
        doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"file": name, "entries": []}
        en[name] = mes.build_script_mes(data, doc, tbl, use_en=True)
    assert wrong(jp, en) == []


if __name__ == "__main__":
    bad = wrong(*(scripts(ndspy.rom.NintendoDSRom(Path(p).read_bytes())) for p in (ROM_PATH, sys.argv[1])))
    print("\n".join(bad) or "ok")
    sys.exit(bool(bad))
