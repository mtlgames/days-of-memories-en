"""Phase 4 extraction tests: table codec, byte-exact roundtrip across all 883 .mes files, and coverage."""
import json
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import mes  # noqa: E402
from tbl import Table  # noqa: E402

ROM_PATH = ROOT / "rom" / "Days of Memories (Japan).nds"
TBL_PATH = ROOT / "tbl" / "jp.tbl"
SCRIPT_DIR = ROOT / "script"

needs_rom = pytest.mark.skipif(not ROM_PATH.is_file(), reason="no dump (clone without ROM)")


def test_tbl_loads_and_unique():
    t = Table.load(TBL_PATH)
    assert len(t.dec) == 3366
    assert len(t.enc) == 3366
    assert len(t.ctrl) == 7
    assert t.keylen == 4
    sample = b"\x5c\x50\x32\x32\x1a\x02\x5c\x6e\x80\x00\x5c\x50\x12\x08\x5c\x48"
    text, used = t.decode(sample, length=len(sample))
    assert used == len(sample)
    assert text == "{P22}！{n} {P}あ{H}"
    assert t.encode(text) == sample


def test_script_files_unique_ids_and_no_unknown_bytes():
    seen = set()
    files = sorted((SCRIPT_DIR / "root").glob("*.json")) + sorted((SCRIPT_DIR / "story").glob("*.json"))
    assert len(files) == 18 + 853
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        entries = doc["entries"]
        assert entries, f"empty entries in {path}"
        for e in entries:
            eid = e["id"]
            assert eid not in seen, f"duplicate id {eid}"
            seen.add(eid)
            assert "[" not in e["jp"], f"unknown hex escape in {eid}: {e['jp']!r}"


@needs_rom
def test_roundtrip_all_root_mes():
    t = Table.load(TBL_PATH)
    rom = ndspy.rom.NintendoDSRom(ROM_PATH.read_bytes())
    root_mes = [(n, fid) for n, fid in mes.walk_nitrofs(rom.filenames) if n.lower().endswith(".mes") and "/" not in n]
    assert len(root_mes) == 18
    for name, fid in root_mes:
        stem = Path(name).stem
        orig = ndspy.lz10.decompress(bytes(rom.files[fid]))
        doc = json.loads((SCRIPT_DIR / "root" / f"{stem}.json").read_text(encoding="utf-8"))
        parsed = mes.parse_root_mes(orig, t, stem)
        assert [e["jp"] for e in doc["entries"]] == [e["jp"] for e in parsed["entries"]]
        assert mes.build_root_mes(doc, t, use_en=False, align4=False) == orig


@needs_rom
def test_roundtrip_and_coverage_all_script_mes():
    t = Table.load(TBL_PATH)
    rom = ndspy.rom.NintendoDSRom(ROM_PATH.read_bytes())
    all_files = mes.walk_nitrofs(rom.filenames)
    mes_files = [(n, fid) for n, fid in all_files if n.lower().endswith(".mes")]
    root_mes = [n for n, _ in mes_files if "/" not in n]
    script_mes = [(n, fid) for n, fid in mes_files if n.startswith("Script/")]
    assert len(root_mes) == 18
    assert len(script_mes) == 865
    assert len(mes_files) == 883

    nl_orig = ndspy.lz10.decompress(bytes(rom.getFileByName("namelist1.mes")))
    speakers = [e["jp"] for e in mes.parse_root_mes(nl_orig, t, "namelist1")["entries"]]

    empty_count = 0
    for name, fid in script_mes:
        stem = Path(name).stem
        orig = ndspy.lz10.decompress(bytes(rom.files[fid]))
        parsed = mes.parse_script_mes(orig, t, stem, speakers=speakers)

        # Verify every instruction and jump target inside orig.
        off = 0
        inst_offs = set()
        while off < len(orig):
            inst_offs.add(off)
            op = struct.unpack_from("<H", orig, off)[0]
            assert op <= 0x2C
            size = struct.unpack_from("<h", orig, off + 2)[0] if op in (0, 1) else 12
            off += size
        assert off == len(orig)
        inst_offs.add(len(orig))

        off = 0
        while off < len(orig):
            op = struct.unpack_from("<H", orig, off)[0]
            size = struct.unpack_from("<h", orig, off + 2)[0] if op in (0, 1) else 12
            if op in (2, 3):
                assert off + struct.unpack_from("<h", orig, off + 8)[0] in inst_offs
            elif op == 0x29:
                assert off + struct.unpack_from("<h", orig, off + 2)[0] in inst_offs
            off += size

        json_path = SCRIPT_DIR / "story" / f"{stem}.json"
        if not parsed["entries"]:
            empty_count += 1
            assert not json_path.exists()
            assert mes.build_script_mes(orig, parsed, t, use_en=False) == orig
            continue

        doc = json.loads(json_path.read_text(encoding="utf-8"))
        assert [e["jp"] for e in doc["entries"]] == [e["jp"] for e in parsed["entries"]]
        assert mes.build_script_mes(orig, doc, t, use_en=False) == orig

    assert empty_count == 12


@needs_rom
def test_script_jump_recalculation():
    t = Table.load(TBL_PATH)
    rom = ndspy.rom.NintendoDSRom(ROM_PATH.read_bytes())
    orig = ndspy.lz10.decompress(bytes(rom.getFileByName("Script/dom1Athena_L01.mes")))
    doc = json.loads((SCRIPT_DIR / "story" / "dom1Athena_L01.json").read_text(encoding="utf-8"))
    # Mutate every op=0/1 entry to longer/shorter text and verify jump target instructions stay identical.
    for idx, e in enumerate(doc["entries"]):
        e["en"] = f"Line {idx}" if idx % 2 == 0 else "A much longer replacement string to shift offsets."
    rebuilt = mes.build_script_mes(orig, doc, t, use_en=True)
    assert len(rebuilt) != len(orig)

    def collect_insts(buf):
        out = []
        off = 0
        while off < len(buf):
            op = struct.unpack_from("<H", buf, off)[0]
            size = struct.unpack_from("<h", buf, off + 2)[0] if op in (0, 1) else 12
            out.append((off, op))
            off += size
        assert off == len(buf)
        return out

    orig_insts = collect_insts(orig)
    new_insts = collect_insts(rebuilt)
    assert [op for _, op in orig_insts] == [op for _, op in new_insts]
    orig_idx = {o: i for i, (o, _) in enumerate(orig_insts)}
    new_idx = {o: i for i, (o, _) in enumerate(new_insts)}
    for i, ((oo, op), (no, _)) in enumerate(zip(orig_insts, new_insts)):
        if op in (2, 3):
            oi = orig_idx[oo + struct.unpack_from("<h", orig, oo + 8)[0]]
            ni = new_idx[no + struct.unpack_from("<h", rebuilt, no + 8)[0]]
            assert oi == ni
        elif op == 0x29:
            oi = orig_idx[oo + struct.unpack_from("<h", orig, oo + 2)[0]]
            ni = new_idx[no + struct.unpack_from("<h", rebuilt, no + 2)[0]]
            assert oi == ni


def test_extract_refuses_clobber(tmp_path, monkeypatch):
    target = tmp_path / "root"
    target.mkdir(parents=True)
    (target / "common.json").write_text("{}", encoding="utf-8")
    if not ROM_PATH.is_file():
        pytest.skip("no dump")
    with pytest.raises(SystemExit):
        extract.extract_all(out_dir=tmp_path, force=False)
