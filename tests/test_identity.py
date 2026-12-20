"""Phase 3 identity build test: unpack -> decompress/recompress all NitroFS LZ10 files -> repack -> byte-identical."""
import hashlib
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import lz10  # noqa: E402
import ndsrom  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories (Japan).nds"
needs_rom = pytest.mark.skipif(not ROM_PATH.is_file(), reason="no dump (clone without ROM)")


@needs_rom
def test_identity_build_byte_identical(tmp_path):
    orig = ROM_PATH.read_bytes()
    out_path = tmp_path / "identity.nds"

    built = build.build_bytes(orig, repack_all=True)
    out_path.write_bytes(built)

    assert len(built) == len(orig)
    assert hashlib.sha1(built).hexdigest() == hashlib.sha1(orig).hexdigest()
    assert built == orig


@needs_rom
def test_ndsrom_save_identity():
    orig = ROM_PATH.read_bytes()
    assert ndsrom.save(ndspy.rom.NintendoDSRom(orig), orig) == orig


def test_lz10_roundtrip_edge_cases():
    for sample in (b"", b"A", b"AB", b"ABC", b"\x00" * 64, b"Days of Memories " * 20):
        comp = lz10.compress(sample)
        assert len(comp) % 4 == 0
        assert lz10.decompress(comp) == sample
