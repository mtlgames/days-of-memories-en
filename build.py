"""Build build/dom_en.nds from the checked dump.

Phase 3: unpacks NitroFS, round-trips all 2,280 LZ10 files through tools/lz10.py,
and repacks via tools/ndsrom.py (byte-identical to the original ROM when no edits exist).
"""
import argparse
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import lz10  # noqa: E402
import ndsrom  # noqa: E402

ROM = ROOT / "rom" / "Days of Memories (Japan).nds"
OUT = ROOT / "build" / "dom_en.nds"


def build_bytes(orig: bytes, repack_all: bool = True) -> bytes:
    """Rebuild the NDS ROM bytes from the clean original dump."""
    rom = ndspy.rom.NintendoDSRom(orig)

    # Unpack and repack NitroFS files (overlays are fid 0..3; named files are fid >= 4).
    if repack_all:
        lz_fids = [fid for fid in range(4, len(rom.files)) if rom.files[fid][:1] == b"\x10"]
        repacked = lz10.roundtrip_many([bytes(rom.files[fid]) for fid in lz_fids])
        for fid, data in zip(lz_fids, repacked):
            rom.files[fid] = data

    return ndsrom.save(rom, orig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build build/dom_en.nds")
    ap.add_argument("--out", type=Path, default=OUT, help="Output NDS path")
    ap.add_argument("--identity", action="store_true", help="Force full LZ10 unpack/repack of all NitroFS files")
    args = ap.parse_args(argv)

    check_rom.check()
    orig = ROM.read_bytes()
    built = build_bytes(orig, repack_all=True if args.identity else True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(built)
    print(f"built {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
