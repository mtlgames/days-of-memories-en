"""Debug tool helpers: save CRC and editor, script record walker.

The save tests read the game-written autosaves tools/debug/phase2_check.py copies into work/saves/ (saves stay out of
git): skipped until it has run.
"""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "debug"))

import save  # noqa: E402
from mes_records import records  # noqa: E402

SAVES = ROOT / "work" / "saves"
needs_saves = pytest.mark.skipif(not (SAVES / "dom2_base.dsv").exists(), reason="run tools/debug/phase2_check.py")


@needs_saves
def test_crc_matches_game_written_saves():
    for g in (1, 2, 3):
        raw, _ = save.split(SAVES / f"dom{g}_base.dsv")
        assert save.valid(raw, *save.record(g, 9))
        assert save.valid(raw, *save.SYSTEM)


@needs_saves
def test_edit_keeps_records_valid(tmp_path):
    out = tmp_path / "e.dsv"

    class A:
        save, game, slot = str(SAVES / "dom2_base.dsv"), 2, 9
        set, pc, surname, given, unlock = ["30=0102"], "21F8", "0c8f145e0c8f", None, True
    A.out = str(out)
    save.edit(A)
    raw, footer = save.split(out)
    start, size = save.record(2, 9)
    assert save.valid(raw, start, size) and save.valid(raw, *save.SYSTEM)
    assert struct.unpack_from("<I", raw, start + 4 + 0x1C)[0] == 0x21F8
    assert raw[start + 4:start + 14] == bytes.fromhex("0c8f145e0c8f5c6e5c6e")
    assert raw[start + 4 + 0x30:start + 4 + 0x32] == b"\x01\x02"
    assert footer.startswith(b"|<--Snip")


def test_record_walker():
    text = struct.pack("<HhHh", 0, 16, 2, -1) + b"\x01\x02" + b"\x5c\x6e\x5c\x6e" + b"\0\0"
    other = struct.pack("<H", 0x29) + bytes(10)
    end = struct.pack("<H", 0x2B) + bytes(10)
    assert list(records(other + text + end)) == [(0, 0x29, 12), (12, 0, 16), (28, 0x2B, 12)]
