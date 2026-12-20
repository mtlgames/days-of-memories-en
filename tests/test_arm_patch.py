"""Tests for tools/font_en.py and tools/arm_patch.py (VWF font, autoload block, branch-target safety)."""
import struct
import sys
from pathlib import Path

import capstone
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import arm_patch  # noqa: E402
import font_en  # noqa: E402
import mes  # noqa: E402
import tbl  # noqa: E402

ROM = ROOT / "rom" / "Days of Memories (Japan).nds"


def test_font_en_glyphs_and_patch():
    font_en.validate_glyphs()
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    files = dict(mes.walk_nitrofs(rom.filenames))
    orig_font = bytes(rom.files[files["Font_DOM.nbfc"]])
    patched = font_en.patch_font(orig_font)
    assert len(patched) == len(orig_font)
    # Original rows 0x00..0xD0 untouched
    assert patched[: 0xD1 << 12] == orig_font[: 0xD1 << 12]
    # Unused rows 0xD5..0xDF untouched
    assert patched[0xD5 << 12 :] == orig_font[0xD5 << 12 :]
    # 'A' at row 0xD2, col 1 (idx 33) has ink
    a_top = (0xD2 << 12) + (1 << 6)
    assert any(b == 0x0F for b in patched[a_top : a_top + 64])


def test_en_tbl_encodes_all_vwf_and_controls():
    t = tbl.Table.load(str(ROOT / "tbl" / "en.tbl"))
    sample = "{P22} {P11}: \"Hello, world!\" —‘test’…♪☆♥Café{n}0123456789{H}"
    enc = t.encode(sample)
    assert len(enc) % 2 == 0
    dec, used = t.decode(enc, length=len(enc))
    assert used == len(enc)
    assert dec == sample
    # Verify ASCII letters encode to rows 0xD1..0xD3 (VWF), NOT original rows 0x00..0x02
    enc_hi = t.encode("Hi")
    # 'H' = idx 40 -> row 0xD2, col 8 (0x88); 'i' = idx 73 -> row 0xD3, col 9 (0x89)
    assert enc_hi == bytes([0x88, 0xD2, 0x89, 0xD3])


def test_arm_payload_disassembles_cleanly():
    payload, entries = arm_patch._asm_payload()
    assert len(payload) % 32 == 0
    assert len(payload) <= 0x1000
    # Layout: +0x00..+0x3F jump table (16 words), +0x40..+0xBF VWF width table (128 B),
    # +0xC0..+0xD3 literal pool (5 words), +0xD4.. code!
    assert payload[0x40:0xC0] == font_en.VWF_WIDTHS
    pool = struct.unpack_from("<5I", payload, 0xC0)
    assert pool[0] == arm_patch.HOOK_BASE + 0x40
    assert pool[1] == 0x02028D78
    assert pool[2] == 0x02028D82
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    jt = list(md.disasm(payload[:0x34], arm_patch.HOOK_BASE))
    assert len(jt) == 13 and all(i.mnemonic == "b" for i in jt)
    # Trim trailing zero padding (code ends before 32-byte alignment zeros)
    code_end = len(payload)
    while code_end > 0xD4 and struct.unpack_from("<I", payload, code_end - 4)[0] == 0:
        code_end -= 4
    code_insns = list(md.disasm(payload[0xD4:code_end], arm_patch.HOOK_BASE + 0xD4))
    assert len(code_insns) == (code_end - 0xD4) // 4
    # Verify every ldr [pc, ...] inside our hook payload points inside the literal pool 0xC0..0xD3
    for insn in code_insns:
        if insn.mnemonic == "ldr" and "[pc" in insn.op_str:
            disp = int(insn.op_str.split("#")[1].rstrip("]"), 0)
            tgt = insn.address + 8 + disp
            assert arm_patch.HOOK_BASE + 0xC0 <= tgt < arm_patch.HOOK_BASE + 0xD4, (
                f"bad pc-rel ldr at {insn.address:#x} -> {tgt:#x}"
            )


def test_arm_patch_applies_and_no_branch_lands_inside_hook_spans():
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    orig_arm9 = bytes(rom.arm9)
    orig_ov1 = bytes(rom.files[1])
    orig_ov3 = bytes(rom.files[3])

    # Apply patches (verifies every expected original instruction word)
    patched_arm9, entries = arm_patch.patch_arm9(orig_arm9)
    patched_ov1 = arm_patch.patch_ov1(orig_ov1, entries)
    patched_ov3 = arm_patch.patch_ov3(orig_ov3, entries)
    assert len(patched_arm9) > len(orig_arm9)
    assert len(patched_ov1) == len(orig_ov1)
    assert len(patched_ov3) == len(orig_ov3)

    # Disassemble +/- 4 KB around every multi-instruction hook span in the ORIGINAL binaries
    # and assert no B/Bcc/BL instruction lands strictly inside (start, end).
    bins = {
        "ARM9": (arm_patch.ARM9_BASE, orig_arm9),
        "OV1": (arm_patch.OV1_BASE, orig_ov1),
        "OV3": (arm_patch.OV3_BASE, orig_ov3),
    }
    spans = arm_patch.get_hook_spans()
    for name, span_list in spans.items():
        base, buf = bins[name]
        for start, end in span_list:
            if end - start <= 4:
                continue
            scan_lo = max(base, start - 0x1000)
            scan_hi = min(base + len(buf), end + 0x1000)
            for off in range(scan_lo - base, scan_hi - base, 4):
                w = struct.unpack_from("<I", buf, off)[0]
                op = (w >> 24) & 0x0F
                if op in (0x0A, 0x0B):
                    imm = w & 0xFFFFFF
                    if imm & 0x800000:
                        imm -= 0x1000000
                    pc = base + off
                    tgt = pc + 8 + (imm << 2)
                    assert not (start < tgt < end), (
                        f"{name}: branch at {pc:#010x} lands inside hook span {start:#010x}..{end:#010x} at {tgt:#010x}"
                    )
