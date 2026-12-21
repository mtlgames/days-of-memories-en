"""ARM9 / OV1 / OV3 engine patches for Days of Memories (NDS) English translation.

Installs a resident autoload block at 0x021EE4A0 (free Main RAM arena start; raises
arenaLo at 0x02011D30 past it) containing:
  - VWF width lookup (rows 0xD1..0xD4, 128 half-width slots) + kinsoku bypass for VWF
  - 1-byte NUL-terminated ASCII support in DrawText & MeasureLineWidth (for 10-byte player names)
  - Pixel-accurate \\P / \\P11 / \\P22 cursor advance in DrawText
  - OV3 26-tile choice box width fix (prevents premature wrap / buffer overflow on long English choices)
  - OV3 op 0x29 32-bit relative jump extension (when s16 at +2 == 0, reads s32 at +4)
  - OV1 Name Entry proportional display, default alphanumeric tab, and 9-char ASCII editing
"""
from __future__ import annotations

import struct
from pathlib import Path

import keystone

import font_en

ARM9_BASE = 0x02000000
OV1_BASE = 0x021BF120
OV3_BASE = 0x021BF120
HOOK_BASE = 0x021EE4A0

# ARM9 static addresses used by hooks
ADDR_DRAW_KINSOKU_SKIP = 0x0201E340
ADDR_DRAW_P_DONE = 0x0201E234
ADDR_OV1_REDRAW = 0x021C140C

# Expected original instruction words at each patch site (verified against rom.sha1).
ORIG_ARM9 = {
    0x02000B68: [0x02028A00, 0x02028A18, 0x02028380],
    0x02011D30: [0x021EE4A0],
    0x0201E068: [0xE0D6B0B2],
    0x0201E1C0: [0xE3A01000, 0xE3A00001],
    0x0201E2EC: [0x13A00008, 0x158D002C, 0x03A0000C, 0x058D002C, 0xE3580000],
    0x0201E714: [0xE59F1028],
    0x0201F81C: [0xE280000C],  # Save/Load slot surname->given gap (add r0, r0, #12 -> #5)
}

ORIG_OV3 = {
    0x021CC54C: [0xE1A07827],
    0x021CC5B4: [0xE1A07827],
    0x021CC888: [0xE1A0C82C],
    0x021CC8F0: [0xE1A0C82C],
    0x021CCBD8: [0xE3A02D05],  # Orochi credits BG tilemap dst offset (row 5 col 0 = 0x140 -> col 4 = 0x148, +32 px)
    0x021CDE64: [0xE1D230F2],
    0x021D0970: [0xE1D000F2],
    0x021D0988: [0xE1D100F2],
}

ORIG_OV1 = {
    0x021BFE90: [0xE1A01005],
    0x021BFEB4: [0x3AFFFFED],
    0x021BFF18: [0xE1A01005],
    0x021BFF3C: [0x3AFFFFED],
    0x021C04E0: [0xE3A00001],
    0x021C0790: [0xE1A01201, 0xE2811066, 0xE1A01B81, 0xE18E13A1],
    0x021C0DB0: [0xE1510000],
    0x021C0F50: [0xE1510000],
    0x021C10B4: [0xE1510000],
    0x021C0F80: [0xE1A03085, 0xE19110B3],
    0x021C1108: [0xE1A01083, 0xE19010B1],
    0x021C1168: [0xE1A01083, 0xE19010B1],
    0x021C1214: [0xE1A01083, 0xE19010B1],
    0x021C0C70: [0xE5D42036, 0xE59F1270, 0xE1A02082, 0xE18100B2],
    0x021C0CD8: [0xE5D42036, 0xE59F120C, 0xE1A02082, 0xE18100B2],
    0x021C1340: [0xE5D40035, 0xE5D42036],
}


def encode_b(src: int, dst: int, link: bool = False, cond: int = 0xE) -> int:
    """Encode an ARM B/BL instruction from src to dst."""
    diff = dst - (src + 8)
    assert diff % 4 == 0, f"unaligned branch {src:#x} -> {dst:#x}"
    imm = diff >> 2
    assert -(1 << 23) <= imm < (1 << 23), f"branch out of range: {src:#x} -> {dst:#x}"
    op = 0x0B if link else 0x0A
    return (cond << 28) | (op << 24) | (imm & 0xFFFFFF)


def _asm_payload() -> tuple[bytes, dict[str, int]]:
    """Assemble the resident hook payload at HOOK_BASE and return (bytes, label_addrs)."""
    widths_bytes = ", ".join(str(b) for b in font_en.VWF_WIDTHS)

    # Note: keystone has no numeric local labels; every label is uniquely named.
    # Also avoid literal pool syntax (=const) across long distances: load constants explicitly
    # or place a small local pool right after the code.
    src = f"""
    @ Fixed-offset entry jump table at HOOK_BASE (0x021EE4A0).
    b hook_draw_fetch           @ +0x00
    b hook_glyph_width          @ +0x04
    b hook_measure_line_width   @ +0x08
    b hook_p_advance            @ +0x0C
    b hook_op29_r3              @ +0x10
    b hook_op29_r0              @ +0x14
    b hook_op29_r1              @ +0x18
    b hook_ov1_is_empty         @ +0x1C
    b hook_ov1_cursor_r0        @ +0x20
    b hook_ov1_cursor_r1        @ +0x24
    b hook_ov1_insert_sur       @ +0x28
    b hook_ov1_insert_giv       @ +0x2C
    b hook_ov1_delete           @ +0x30
    b hook_ov1_cursor_x         @ +0x34
    nop                         @ +0x38
    nop                         @ +0x3C

    @ +0x40: 128-byte VWF width table (0x021EE4E0..0x021EE55F), reachable by ldr from anywhere in payload.
vwf_width_table:
    .byte {widths_bytes}

lit_vwf_table:
    .word {HOOK_BASE + 0x40}
lit_savebuf_sur:
    .word 0x02028D78
lit_savebuf_giv:
    .word 0x02028D82
lit_ov1_redraw:
    .word {ADDR_OV1_REDRAW}
lit_ov1_del_resume:
    .word 0x021C1348

    @ ---- 1. DrawText fetch (called via BL from 0x0201E068) ----
    @ Reads 1-byte ASCII (0x20..0x7E excl '\\'), 0xFF terminator, or 2-byte glyph/control code from [r6].
    @ Note: 0x00 is a valid first byte for col=0 full-width glyphs (e.g. 00 05 = FW '6'), so NEVER treat 0x00 as terminator!
    @ Outputs 16-bit code in fp (r11) and advances r6. Clobbers r0, r1 (both dead at 0x0201E06C).
hook_draw_fetch:
    ldrb r0, [r6]
    cmp  r0, #0xFF
    bne  fetch_not_end
    mov  fp, #0x5C
    orr  fp, fp, #0x6E00
    mov  r0, #1
    str  r0, [sp, #0x44]
    bx   lr
fetch_not_end:
    cmp  r0, #0x20
    blo  fetch_two_byte
    cmp  r0, #0x7E
    bhi  fetch_two_byte
    cmp  r0, #0x5C
    beq  fetch_two_byte
    add  r6, r6, #1
    sub  r0, r0, #0x20
    lsr  r1, r0, #5
    add  r1, r1, #0xD1
    and  r0, r0, #0x1F
    orr  r0, r0, #0x80
    orr  fp, r0, r1, lsl #8
    bx   lr
fetch_two_byte:
    ldrb r1, [r6, #1]
    add  r6, r6, #2
    orr  fp, r0, r1, lsl #8
    bx   lr

    @ ---- 2. Glyph width helper: input fp (r11) = glyph code -> r0 = width_px, r1 = is_vwf (0/1) ----
    @ Called via BL from 0x0201E2EC. Clobbers r0, r1, r2.
hook_glyph_width:
    tst  fp, #0x80
    beq  gw_fullwidth
    lsr  r1, fp, #8
    cmp  r1, #0xD1
    blo  gw_orig_hw
    cmp  r1, #0xD4
    bhi  gw_orig_hw
    sub  r1, r1, #0xD1
    and  r0, fp, #0x1F
    orr  r0, r0, r1, lsl #5
    ldr  r2, lit_vwf_table
    ldrb r0, [r2, r0]
    mov  r1, #1
    bx   lr
gw_orig_hw:
    mov  r0, #8
    mov  r1, #0
    bx   lr
gw_fullwidth:
    mov  r0, #12
    mov  r1, #0
    bx   lr

    @ ---- 3. MeasureLineWidth replacement (branched to from 0x0201E714) ----
    @ Input r0 = string ptr. Preserves original r0 in ip (r12) for hook_p_advance!
    @ Supports NUL-terminated 1-byte ASCII and 2-byte VWF/JP strings terminated by 0x6E5C.
hook_measure_line_width:
    push {{r4, r5, lr}}
    mov  ip, r0
    mov  r3, #0
    mov  r1, #0x5C
    orr  r1, r1, #0x6E00
    ldr  r4, lit_vwf_table
mlw_loop:
    ldrb r2, [r0]
    cmp  r2, #0xFF
    beq  mlw_done
    cmp  r2, #0x20
    blo  mlw_two_byte
    cmp  r2, #0x7E
    bhi  mlw_two_byte
    cmp  r2, #0x5C
    beq  mlw_two_byte
    add  r0, r0, #1
    sub  r2, r2, #0x20
    ldrb r5, [r4, r2]
    add  r3, r3, r5
    b    mlw_loop
mlw_two_byte:
    ldrb r5, [r0, #1]
    orr  r2, r2, r5, lsl #8
    cmp  r2, r1
    beq  mlw_done
    add  r0, r0, #2
    tst  r2, #0x80
    beq  mlw_fw
    lsr  r5, r2, #8
    cmp  r5, #0xD1
    blo  mlw_hw8
    cmp  r5, #0xD4
    bhi  mlw_hw8
    sub  r5, r5, #0xD1
    and  r2, r2, #0x1F
    orr  r2, r2, r5, lsl #5
    ldrb r5, [r4, r2]
    add  r3, r3, r5
    b    mlw_loop
mlw_hw8:
    add  r3, r3, #8
    b    mlw_loop
mlw_fw:
    add  r3, r3, #12
    b    mlw_loop
mlw_done:
    mov  r0, r3
    pop  {{r4, r5, pc}}

    @ ---- 4. DrawText \\P / \\P11 / \\P22 pixel-exact cursor advance (called via BL from 0x0201E1C0) ----
    @ On entry: ip = name_ptr (saved by MeasureLineWidth), sl (r10) = x_px, sb (r9) = y_px,
    @ r7 = box_width_px. Updates sl, sb, r4 (wrapped flag) identically to DrawText.
hook_p_advance:
    push {{r0, r1, r2, r3, r5, lr}}
    mov  r0, ip
    mov  r4, #0
    mov  r1, #0x5C
    orr  r1, r1, #0x6E00
    ldr  r5, lit_vwf_table
padv_loop:
    ldrb r2, [r0]
    cmp  r2, #0xFF
    beq  padv_done
    cmp  r2, #0x20
    blo  padv_two_byte
    cmp  r2, #0x7E
    bhi  padv_two_byte
    cmp  r2, #0x5C
    beq  padv_two_byte
    add  r0, r0, #1
    sub  r2, r2, #0x20
    ldrb r3, [r5, r2]
    b    padv_step
padv_two_byte:
    ldrb r3, [r0, #1]
    orr  r2, r2, r3, lsl #8
    cmp  r2, r1
    beq  padv_done
    add  r0, r0, #2
    tst  r2, #0x80
    beq  padv_fw
    lsr  r3, r2, #8
    cmp  r3, #0xD1
    blo  padv_hw8
    cmp  r3, #0xD4
    bhi  padv_hw8
    sub  r3, r3, #0xD1
    and  r2, r2, #0x1F
    orr  r2, r2, r3, lsl #5
    ldrb r3, [r5, r2]
    b    padv_step
padv_hw8:
    mov  r3, #8
    b    padv_step
padv_fw:
    mov  r3, #12
padv_step:
    add  r2, sl, r3
    cmp  r2, r7
    ble  padv_same_line
    add  sb, sb, #16
    lsl  sb, sb, #16
    lsr  sb, sb, #16
    mov  sl, #0
    mov  r4, #1
    b    padv_add
padv_same_line:
    mov  r4, #0
padv_add:
    add  sl, sl, r3
    lsl  sl, sl, #16
    lsr  sl, sl, #16
    b    padv_loop
padv_done:
    pop  {{r0, r1, r2, r3, r5, pc}}

    @ ---- 5. OV3 op 0x29 32-bit jump extensions ----
hook_op29_r3:
    ldrsh r3, [r2, #2]
    cmp   r3, #0
    ldreq r3, [r2, #4]
    bx    lr

hook_op29_r0:
    ldrsh r1, [r0, #2]
    cmp   r1, #0
    ldreq r1, [r0, #4]
    mov   r0, r1
    bx    lr

hook_op29_r1:
    ldrsh r0, [r1, #2]
    cmp   r0, #0
    ldreq r0, [r1, #4]
    bx    lr

    @ ---- 6. OV1 Name Entry helpers (1-byte ASCII up to 9 chars / 48 px in 10-byte 0xFF-padded buffer) ----
    @ Input r1 = first halfword of name buf, r0 = 0x6E5C. Sets Z=1 if empty (0xFF byte 0 or 0x6E5C).
hook_ov1_is_empty:
    cmp  r1, r0
    bxeq lr
    and  r1, r1, #0xFF
    cmp  r1, #0xFF
    bx   lr

    @ Compute visual cursor index (0..2) for name buffer in r0 (or r1) and store in [r4, #0x36].
hook_ov1_cursor_r1:
    mov  r0, r1
hook_ov1_cursor_r0:
    push {{r1, r2, r3, lr}}
    ldrb r1, [r0]
    cmp  r1, #0xFF
    beq  cur_zero
    cmp  r1, #0x20
    blo  cur_2byte
    cmp  r1, #0x7E
    bhi  cur_2byte
    cmp  r1, #0x5C
    beq  cur_2byte
    @ 1-byte ASCII: count up to 9 bytes
    mov  r2, #0
cur_ascii_loop:
    ldrb r1, [r0, r2]
    cmp  r1, #0xFF
    beq  cur_clamp
    add  r2, r2, #1
    cmp  r2, #9
    blo  cur_ascii_loop
    b    cur_clamp
cur_2byte:
    mov  r2, #0
    mov  r3, #0x5C
    orr  r3, r3, #0x6E00
cur_2b_loop:
    lsl  r1, r2, #1
    ldrh r1, [r0, r1]
    cmp  r1, r3
    beq  cur_clamp
    cmp  r1, #0
    beq  cur_clamp
    add  r2, r2, #1
    cmp  r2, #3
    blo  cur_2b_loop
cur_clamp:
    cmp  r2, #2
    movhi r2, #2
    strb r2, [r4, #0x36]
    pop  {{r1, r2, r3, pc}}
cur_zero:
    mov  r2, #0
    strb r2, [r4, #0x36]
    pop  {{r1, r2, r3, pc}}

    @ OV1 Name Entry insert: r0 = 16-bit glyph code from strindex.mes, r4 = task struct.
    @ hook_ov1_insert_sur uses 0x02028D78; hook_ov1_insert_giv uses 0x02028D82.
hook_ov1_insert_sur:
    ldr  r1, lit_savebuf_sur
    b    ov1_insert_common
hook_ov1_insert_giv:
    ldr  r1, lit_savebuf_giv
ov1_insert_common:
    push {{r2, r3, r5, r6, lr}}
    @ Check if r0 is VWF ASCII (0xD1..0xD3, col 0x80..0x9F, idx < 95)
    tst  r0, #0x80
    beq  ins_jp
    lsr  r2, r0, #8
    cmp  r2, #0xD1
    blo  ins_jp
    cmp  r2, #0xD3
    bhi  ins_jp
    sub  r2, r2, #0xD1
    and  r3, r0, #0x1F
    orr  r3, r3, r2, lsl #5        @ idx = 0..95
    cmp  r3, #95
    bhs  ins_jp
    add  r5, r3, #0x20             @ ASCII byte
    cmp  r5, #0x5C                 @ never store raw backslash in 1-byte mode
    beq  ins_done
    @ If existing buf[0] is not 0xFF and not 1-byte ASCII, clear buffer to 0xFFs first
    ldrb r2, [r1]
    cmp  r2, #0xFF
    beq  ins_ascii_ok
    cmp  r2, #0x20
    blo  ins_clear_ascii
    cmp  r2, #0x7E
    bhi  ins_clear_ascii
    cmp  r2, #0x5C
    bne  ins_ascii_ok
ins_clear_ascii:
    mvn  r2, #0
    str  r2, [r1]
    str  r2, [r1, #4]
    strh r2, [r1, #8]
ins_ascii_ok:
    @ Find strlen and pixel width of current buffer (max 9 chars AND <= 48 px!)
    mov  r2, #0                    @ len
    mov  r6, #0                    @ px width
    ldr  lr, lit_vwf_table
ins_len_loop:
    ldrb r0, [r1, r2]
    cmp  r0, #0xFF
    beq  ins_len_done
    sub  r0, r0, #0x20
    ldrb r0, [lr, r0]
    add  r6, r6, r0
    add  r2, r2, #1
    cmp  r2, #9
    blo  ins_len_loop
    b    ins_done                  @ already 9 chars full
ins_len_done:
    ldrb r0, [lr, r3]              @ new glyph width
    add  r6, r6, r0
    cmp  r6, #48
    bhi  ins_done                  @ would exceed 48 px name box
    strb r5, [r1, r2]
    mov  r0, #0xFF
    add  r2, r2, #1
    strb r0, [r1, r2]
    cmp  r2, #2
    movhi r2, #2
    strb r2, [r4, #0x36]
    b    ins_done
ins_jp:
    @ Original 2-byte JP insert: if buf was 1-byte ASCII or 0xFF empty, reset to 5C6E padding first
    ldrb r2, [r1]
    cmp  r2, #0xFF
    beq  ins_jp_clear
    cmp  r2, #0x20
    blo  ins_jp_store
    cmp  r2, #0x7E
    bhi  ins_jp_store
    cmp  r2, #0x5C
    beq  ins_jp_store
ins_jp_clear:
    mov  r2, #0x5C
    orr  r2, r2, #0x6E00
    strh r2, [r1]
    strh r2, [r1, #2]
    strh r2, [r1, #4]
    strh r2, [r1, #6]
    strh r2, [r1, #8]
    mov  r2, #0
    strb r2, [r4, #0x36]
ins_jp_store:
    ldrb r2, [r4, #0x36]
    lsl  r2, r2, #1
    strh r0, [r1, r2]
ins_done:
    pop  {{r2, r3, r5, r6, pc}}

    @ OV1 Name Entry Delete (branched to from 0x021C1340).
    @ Handles 1-byte ASCII backspace; falls back to original 2-byte delete for JP names.
hook_ov1_delete:
    ldrb r0, [r4, #0x35]
    cmp  r0, #0
    ldreq r1, lit_savebuf_sur
    ldrne r1, lit_savebuf_giv
    ldrb r2, [r1]
    cmp  r2, #0xFF
    beq  del_redraw
    cmp  r2, #0x20
    blo  del_jp
    cmp  r2, #0x7E
    bhi  del_jp
    cmp  r2, #0x5C
    beq  del_jp
    @ 1-byte ASCII: pop last non-0xFF byte
    mov  r2, #0
del_len_loop:
    ldrb r3, [r1, r2]
    cmp  r3, #0xFF
    beq  del_pop
    add  r2, r2, #1
    cmp  r2, #9
    blo  del_len_loop
del_pop:
    subs r2, r2, #1
    movlt r2, #0
    mov  r3, #0xFF
    strb r3, [r1, r2]
    cmp  r2, #2
    movhi r2, #2
    strb r2, [r4, #0x36]
del_redraw:
    ldr  pc, lit_ov1_redraw
del_jp:
    @ Execute the 2 instructions overwritten at 0x021C1340 and resume at 0x021C1348
    ldrb r0, [r4, #0x35]
    ldrb r2, [r4, #0x36]
    ldr  pc, lit_ov1_del_resume

    @ OV1 Name Entry cursor OAM X positioning (called via BL from 0x021C0794).
    @ On entry: r4 = task struct, r1 = slot (0..2), r2 = OAM attr0|attr1 base (0x40002006), r0 = OAM buf ptr.
    @ Returns packed OAM word in r1, preserving r0 and r4.
hook_ov1_cursor_x:
    push {{r0, r2, r3, lr}}
    ldrb r3, [r4, #0x35]
    cmp  r3, #0
    ldreq r0, lit_savebuf_sur
    ldrne r0, lit_savebuf_giv
    ldrb r3, [r0]
    cmp  r3, #0xFF
    beq  cx_empty
    cmp  r3, #0x20
    blo  cx_jp
    cmp  r3, #0x7E
    bhi  cx_jp
    cmp  r3, #0x5C
    beq  cx_jp
    @ 1-byte ASCII name: position caret at pixel end (104 + MeasureLineWidth(buf), clamped to 154)
    bl   hook_measure_line_width
    add  r1, r0, #104
    cmp  r1, #154
    movhi r1, #154
    b    cx_pack
cx_empty:
    mov  r1, #104
    b    cx_pack
cx_jp:
    lsl  r1, r1, #4
    add  r1, r1, #0x66
cx_pack:
    ldr  r2, [sp, #4]              @ reload saved attr0|attr1 base (0x40002006)
    lsl  r1, r1, #0x17
    orr  r1, r2, r1, lsr #7
    pop  {{r0, r2, r3, pc}}
"""
    ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    encoding, _ = ks.asm(src, addr=HOOK_BASE)
    payload = bytes(encoding)
    # Pad to 32-byte alignment for clean cache-line & arena alignment
    pad = (-len(payload)) % 32
    payload += b"\x00" * pad

    entries = {
        "hook_draw_fetch": HOOK_BASE + 0x00,
        "hook_glyph_width": HOOK_BASE + 0x04,
        "hook_measure_line_width": HOOK_BASE + 0x08,
        "hook_p_advance": HOOK_BASE + 0x0C,
        "hook_op29_r3": HOOK_BASE + 0x10,
        "hook_op29_r0": HOOK_BASE + 0x14,
        "hook_op29_r1": HOOK_BASE + 0x18,
        "hook_ov1_is_empty": HOOK_BASE + 0x1C,
        "hook_ov1_cursor_r0": HOOK_BASE + 0x20,
        "hook_ov1_cursor_r1": HOOK_BASE + 0x24,
        "hook_ov1_insert_sur": HOOK_BASE + 0x28,
        "hook_ov1_insert_giv": HOOK_BASE + 0x2C,
        "hook_ov1_delete": HOOK_BASE + 0x30,
        "hook_ov1_cursor_x": HOOK_BASE + 0x34,
    }
    return payload, entries


def _patch_words(buf: bytearray, base: int, addr: int, expected: list[int], replacement: list[int], label: str) -> None:
    off = addr - base
    assert len(expected) == len(replacement), f"{label}: length mismatch"
    for i, exp in enumerate(expected):
        got = struct.unpack_from("<I", buf, off + 4 * i)[0]
        assert got == exp, f"{label} @ {addr + 4*i:#010x}: expected {exp:#010x}, got {got:#010x}"
    for i, val in enumerate(replacement):
        struct.pack_into("<I", buf, off + 4 * i, val)


def patch_arm9(orig_arm9: bytes) -> tuple[bytes, dict[str, int]]:
    """Patch ARM9 binary with resident autoload block at 0x021EE4A0 and text-engine hooks."""
    payload, entries = _asm_payload()
    hook_size = len(payload)

    # Verify original autoload layout
    assert len(orig_arm9) == 0x28A18, f"unexpected ARM9 size {len(orig_arm9):#x}"
    al_table = orig_arm9[0x28A00:0x28A18]
    e0 = struct.unpack_from("<III", al_table, 0)
    e1 = struct.unpack_from("<III", al_table, 12)
    assert e0 == (0x01FF8000, 0x620, 0x0), f"unexpected autoload 0: {e0}"
    assert e1 == (0x027E0000, 0x60, 0x20), f"unexpected autoload 1: {e1}"

    # Build new ARM9: static + autoload0 + autoload1 + autoload2(payload) + 3-entry autoload table
    new_table = al_table + struct.pack("<III", HOOK_BASE, hook_size, 0)
    buf = bytearray(orig_arm9[:0x28A00]) + payload + new_table

    # Update module_params autoload_list_start / end
    new_list_start = 0x02028A00 + hook_size
    new_list_end = new_list_start + len(new_table)
    _patch_words(
        buf, ARM9_BASE, 0x02000B68,
        ORIG_ARM9[0x02000B68],
        [new_list_start, new_list_end, 0x02028380],
        "ARM9 module_params",
    )

    # Raise Main RAM arenaLo past our resident hook block
    _patch_words(
        buf, ARM9_BASE, 0x02011D30,
        ORIG_ARM9[0x02011D30],
        [HOOK_BASE + hook_size],
        "ARM9 arenaLo",
    )

    # Hook 1: DrawText fetch
    _patch_words(
        buf, ARM9_BASE, 0x0201E068,
        ORIG_ARM9[0x0201E068],
        [encode_b(0x0201E068, entries["hook_draw_fetch"], link=True)],
        "ARM9 DrawText fetch",
    )

    # Hook 2: DrawText \P cursor advance
    _patch_words(
        buf, ARM9_BASE, 0x0201E1C0,
        ORIG_ARM9[0x0201E1C0],
        [
            encode_b(0x0201E1C0, entries["hook_p_advance"], link=True),
            encode_b(0x0201E1C4, ADDR_DRAW_P_DONE, link=False),
        ],
        "ARM9 DrawText P_adv",
    )

    # Hook 3: DrawText VWF width lookup + kinsoku bypass for VWF glyphs
    _patch_words(
        buf, ARM9_BASE, 0x0201E2EC,
        ORIG_ARM9[0x0201E2EC],
        [
            encode_b(0x0201E2EC, entries["hook_glyph_width"], link=True),
            0xE58D002C,  # str r0, [sp, #0x2c]
            0xE3510000,  # cmp r1, #0
            encode_b(0x0201E2F8, ADDR_DRAW_KINSOKU_SKIP, link=False, cond=0x1),  # bne 0x0201E340
            0xE3580000,  # cmp r8, #0 (original JP kinsoku check)
        ],
        "ARM9 DrawText width",
    )

    # Hook 4: MeasureLineWidth
    _patch_words(
        buf, ARM9_BASE, 0x0201E714,
        ORIG_ARM9[0x0201E714],
        [encode_b(0x0201E714, entries["hook_measure_line_width"], link=False)],
        "ARM9 MeasureLineWidth",
    )

    # Save/Load slot line-2 surname->given spacing: 12 px (JP) -> 5 px (EN), leaving 7 px before "7/ 1 8h" even for WWWWWW WWWWWW
    _patch_words(
        buf, ARM9_BASE, 0x0201F81C,
        ORIG_ARM9[0x0201F81C],
        [0xE2800005],
        "ARM9 Save/Load name gap",
    )

    return bytes(buf), entries


def patch_ov3(orig_ov3: bytes, entries: dict[str, int]) -> bytes:
    """Patch OV3: 26-tile choice box width + 32-bit op 0x29 relative jump support."""
    buf = bytearray(orig_ov3)
    _patch_words(buf, OV3_BASE, 0x021CC54C, ORIG_OV3[0x021CC54C], [0xE3A0701A], "OV3 choice_a w")  # mov r7, #0x1a
    _patch_words(buf, OV3_BASE, 0x021CC5B4, ORIG_OV3[0x021CC5B4], [0xE3A0701A], "OV3 choice_b w")  # mov r7, #0x1a
    _patch_words(buf, OV3_BASE, 0x021CC888, ORIG_OV3[0x021CC888], [0xE3A0C01A], "OV3 choice_c w")  # mov ip, #0x1a
    _patch_words(buf, OV3_BASE, 0x021CC8F0, ORIG_OV3[0x021CC8F0], [0xE3A0C01A], "OV3 choice_d w")  # mov ip, #0x1a
    _patch_words(buf, OV3_BASE, 0x021CCBD8, ORIG_OV3[0x021CCBD8], [0xE3A02F52], "OV3 orochi_cr x")  # mov r2, #0x148 (+32 px)

    _patch_words(
        buf, OV3_BASE, 0x021CDE64, ORIG_OV3[0x021CDE64],
        [encode_b(0x021CDE64, entries["hook_op29_r3"], link=True)],
        "OV3 op29 sw1",
    )
    _patch_words(
        buf, OV3_BASE, 0x021D0970, ORIG_OV3[0x021D0970],
        [encode_b(0x021D0970, entries["hook_op29_r0"], link=True)],
        "OV3 op29 sw2_a",
    )
    _patch_words(
        buf, OV3_BASE, 0x021D0988, ORIG_OV3[0x021D0988],
        [encode_b(0x021D0988, entries["hook_op29_r1"], link=True)],
        "OV3 op29 sw2_b",
    )
    return bytes(buf)


def patch_ov1(orig_ov1: bytes, entries: dict[str, int]) -> bytes:
    """Patch OV1 Name Entry: proportional display, default alphanumeric tab, 9-char ASCII editing."""
    buf = bytearray(orig_ov1)
    nop = 0xE1A00000

    # Display whole surname/given name in 1 DrawText call (max_chars=0, no 3x loop)
    _patch_words(buf, OV1_BASE, 0x021BFE90, ORIG_OV1[0x021BFE90], [0xE3A01000], "OV1 disp_a max0")
    _patch_words(buf, OV1_BASE, 0x021BFEB4, ORIG_OV1[0x021BFEB4], [nop], "OV1 disp_a once")
    _patch_words(buf, OV1_BASE, 0x021BFF18, ORIG_OV1[0x021BFF18], [0xE3A01000], "OV1 disp_b max0")
    _patch_words(buf, OV1_BASE, 0x021BFF3C, ORIG_OV1[0x021BFF3C], [nop], "OV1 disp_b once")

    # Default to tab 0 (English alphanumerics strindex@000) instead of tab 1 (kana/kanji)
    _patch_words(buf, OV1_BASE, 0x021C04E0, ORIG_OV1[0x021C04E0], [0xE3A00000], "OV1 default tab 0")

    # Cursor OAM X: dynamic pixel-end caret for 1-byte ASCII names (104 + MeasureLineWidth)
    _patch_words(
        buf, OV1_BASE, 0x021C0790, ORIG_OV1[0x021C0790],
        [
            0xE1A0200E,  # mov r2, lr
            encode_b(0x021C0794, entries["hook_ov1_cursor_x"], link=True),
            nop,
            nop,
        ],
        "OV1 cursor x",
    )

    # Empty checks accept NUL byte 0 as well as 0x6E5C
    for addr in (0x021C0DB0, 0x021C0F50, 0x021C10B4):
        _patch_words(
            buf, OV1_BASE, addr, ORIG_OV1[addr],
            [encode_b(addr, entries["hook_ov1_is_empty"], link=True)],
            f"OV1 empty {addr:#x}",
        )

    # Cursor scans stop safely on NUL or 0x6E5C
    _patch_words(
        buf, OV1_BASE, 0x021C0F80, ORIG_OV1[0x021C0F80],
        [
            encode_b(0x021C0F80, entries["hook_ov1_cursor_r1"], link=True),
            encode_b(0x021C0F84, 0x021C0FBC, link=False),
        ],
        "OV1 scan 1",
    )
    _patch_words(
        buf, OV1_BASE, 0x021C1108, ORIG_OV1[0x021C1108],
        [
            encode_b(0x021C1108, entries["hook_ov1_cursor_r0"], link=True),
            encode_b(0x021C110C, 0x021C114C, link=False),
        ],
        "OV1 scan 2",
    )
    _patch_words(
        buf, OV1_BASE, 0x021C1168, ORIG_OV1[0x021C1168],
        [
            encode_b(0x021C1168, entries["hook_ov1_cursor_r0"], link=True),
            encode_b(0x021C116C, 0x021C11AC, link=False),
        ],
        "OV1 scan 3",
    )
    _patch_words(
        buf, OV1_BASE, 0x021C1214, ORIG_OV1[0x021C1214],
        [
            encode_b(0x021C1214, entries["hook_ov1_cursor_r0"], link=True),
            encode_b(0x021C1218, 0x021C1258, link=False),
        ],
        "OV1 scan 4",
    )

    # Alphanumeric char insert (tab 0 -> 1-byte ASCII in 10-byte buffer, up to 9 chars / 48 px)
    _patch_words(
        buf, OV1_BASE, 0x021C0C70, ORIG_OV1[0x021C0C70],
        [
            encode_b(0x021C0C70, entries["hook_ov1_insert_sur"], link=True),
            encode_b(0x021C0C74, 0x021C0D2C, link=False),
            nop,
            nop,
        ],
        "OV1 insert sur",
    )
    _patch_words(
        buf, OV1_BASE, 0x021C0CD8, ORIG_OV1[0x021C0CD8],
        [
            encode_b(0x021C0CD8, entries["hook_ov1_insert_giv"], link=True),
            encode_b(0x021C0CDC, 0x021C0D2C, link=False),
            nop,
            nop,
        ],
        "OV1 insert giv",
    )

    # Delete button (1-byte ASCII pop or original 2-byte JP delete)
    _patch_words(
        buf, OV1_BASE, 0x021C1340, ORIG_OV1[0x021C1340],
        [
            encode_b(0x021C1340, entries["hook_ov1_delete"], link=False),
            nop,
        ],
        "OV1 delete",
    )
    return bytes(buf)


def apply_all(rom) -> dict[str, int]:
    """Apply ARM9, OV1, and OV3 patches in place on an ndspy NintendoDSRom."""
    arm9_patched, entries = patch_arm9(bytes(rom.arm9))
    rom.arm9 = arm9_patched

    # Overlays are stored uncompressed in rom.files[0..3] (fid 1 = OV1, fid 3 = OV3)
    rom.files[1] = patch_ov1(bytes(rom.files[1]), entries)
    rom.files[3] = patch_ov3(bytes(rom.files[3]), entries)
    return entries


def get_hook_spans() -> dict[str, list[tuple[int, int]]]:
    """Return (start_addr, end_addr) of every overwritten code span for branch-target verification."""
    return {
        "ARM9": [(addr, addr + 4 * len(words)) for addr, words in ORIG_ARM9.items() if addr >= 0x0201E000],
        "OV1": [(addr, addr + 4 * len(words)) for addr, words in ORIG_OV1.items()],
        "OV3": [(addr, addr + 4 * len(words)) for addr, words in ORIG_OV3.items()],
    }
