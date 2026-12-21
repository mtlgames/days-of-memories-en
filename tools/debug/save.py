"""Days of Memories save editor (DeSmuME .dsv: raw 32 KB backup + footer). Layout: docs/re/debug.md §Saves.

    python -X utf8 tools/debug/save.py info SAVE.dsv
    python -X utf8 tools/debug/save.py edit SAVE.dsv OUT.dsv [--game 1] [--slot 9] [--set OFF=HEX..] [--pc HEX]
                                       [--surname HEX] [--given HEX] [--unlock]
    python -X utf8 tools/debug/save.py selftest

Every record is u16 CRC-16/X-25 (poly 0x8408 reflected, init and xorout 0xFFFF; ARM9 0x02019AEC) over the u16 magic
0x49AC and the body, then the magic, then the body. Per game 10 slots (slot 9 is the autosave that Continue resumes);
the system block holds the clear flags (non-zero shows Extra and unlocks that game in it). Edits start from a
game-written save and rewrite the CRC of each record they touch.
--set OFF=HEX writes bytes at body offset OFF (hex), e.g. --set 1C=F41C0000.
--pc sets the resume PC (body +0x1C, u32); --surname/--given write a name field (10 bytes: 2-byte glyph codes then
5C6E padding, at most 4 glyphs); --unlock sets the three clear-flag words to FFFFFFFF.
"""
import argparse
import struct
import sys

MAGIC = 0x49AC
GAMES = {1: (0x0000, 0x244), 2: (0x16A8, 0x214), 3: (0x2B70, 0x18C)}  # base, record size (body = size - 4)
SYSTEM = (0x3AE8, 0x3C)
FOOTER = b'|<--Snip above here'
# body fields shared by all three games (verified on DoM1 saves; see docs/re/debug.md)
FIELDS = {'surname': (0x00, 10), 'given': (0x0A, 10), 'place': (0x18, 4), 'pc': (0x1C, 4)}


def crc16(data):
    c = 0xFFFF
    for x in data:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ 0x8408 if c & 1 else c >> 1
    return c ^ 0xFFFF


def split(path):
    d = open(path, 'rb').read()
    i = d.find(FOOTER)
    return bytearray(d[:i] if i > 0 else d), (d[i:] if i > 0 else b'')


def record(game, slot):
    if game == 0:
        return SYSTEM
    base, size = GAMES[game]
    return base + slot * size, size


def valid(raw, start, size):
    stored, magic = struct.unpack_from('<HH', raw, start)
    return magic == MAGIC and stored == crc16(raw[start + 2:start + size])


def fix(raw, start, size):
    struct.pack_into('<H', raw, start + 2, MAGIC)
    struct.pack_into('<H', raw, start, crc16(raw[start + 2:start + size]))


def info(path):
    raw, _ = split(path)
    s, n = SYSTEM
    flags = struct.unpack_from('<3I', raw, s + 4)
    print(f'system @{s:05X} {"ok" if valid(raw, s, n) else "empty/bad"} clear flags {" ".join(f"{f:08X}" for f in flags)}')
    for g in GAMES:
        for slot in range(10):
            start, size = record(g, slot)
            if raw[start:start + 4] in (b'\xff' * 4, b'\0' * 4):
                continue
            b = raw[start + 4:start + size]
            ok = 'ok' if valid(raw, start, size) else 'BAD CRC'
            print(f'dom{g} slot {slot} @{start:05X} {ok} surname {b[0:10].hex()} given {b[10:20].hex()} '
                  f'place {struct.unpack_from("<I", b, 0x18)[0]} pc {struct.unpack_from("<I", b, 0x1C)[0]:X}')


def name_bytes(h):
    b = bytes.fromhex(h)
    if len(b) % 2 or len(b) > 8:
        raise SystemExit('name: 1..4 two-byte glyph codes')
    return (b + b'\x5c\x6e' * 5)[:10]


def ascii_name_bytes(s):
    b = s.encode('ascii')
    if not (1 <= len(b) <= 9):
        raise SystemExit('ascii name: 1..9 printable ASCII bytes')
    return b + b'\xff' * (10 - len(b))


def edit(a):
    raw, footer = split(a.save)
    start, size = record(a.game, a.slot)
    if not valid(raw, start, size):
        raise SystemExit(f'dom{a.game} slot {a.slot}: no valid game-written record to start from')
    body = start + 4
    for kv in a.set or []:
        off, val = kv.split('=')
        b = bytes.fromhex(val)
        o = int(off, 16)
        if o + len(b) > size - 4:
            raise SystemExit(f'--set {kv}: past the body ({size - 4:#x} bytes)')
        raw[body + o:body + o + len(b)] = b
    if a.pc is not None:
        struct.pack_into('<I', raw, body + FIELDS['pc'][0], int(a.pc, 16))
    if a.surname:
        raw[body:body + 10] = name_bytes(a.surname)
    if a.given:
        raw[body + 10:body + 20] = name_bytes(a.given)
    if getattr(a, 'ascii_surname', None):
        raw[body:body + 10] = ascii_name_bytes(a.ascii_surname)
    if getattr(a, 'ascii_given', None):
        raw[body + 10:body + 20] = ascii_name_bytes(a.ascii_given)
    fix(raw, start, size)
    if getattr(a, 'fill_slots', False):
        rec = bytes(raw[start:start + size])
        for sl in range(9):
            s0, _ = record(a.game, sl)
            raw[s0:s0 + size] = rec
            if getattr(a, 'vary_times', False):
                b0 = s0 + 4
                if sl < 5:
                    struct.pack_into('<H', raw, b0 + 0x4C, sl)      # time-of-day 0..4 (8h..20h / feudal times)
                elif sl == 5:
                    struct.pack_into('<H', raw, b0 + 0x48, 0)       # day=0 -> saveload@001 "Afterward"
                fix(raw, s0, size)
    if getattr(a, 'unlock', False) or getattr(a, 'unlock_all', False):
        s, n = SYSTEM
        if getattr(a, 'unlock_all', False):
            # 0x00..0x0B clear flags, 0x0C..0x23 CG unlock bits, 0x24..0x2F sound track unlock bits (keep 0x30..0x37 config)
            raw[s + 4:s + 4 + 0x30] = b'\xff' * 0x30
        else:
            struct.pack_into('<3I', raw, s + 4, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF)
        fix(raw, s, n)
    open(a.out, 'wb').write(bytes(raw) + footer)
    print('wrote', a.out)


def selftest():
    # CRC-16/X-25 check value, and a zeroed system block as the game writes it (0x6023, read from a real save)
    assert crc16(b'123456789') == 0x906E
    sysblk = bytearray(0x3C)
    fix(sysblk, 0, 0x3C)
    assert sysblk[:4] == bytes.fromhex('2360ac49'), sysblk[:4].hex()
    print('selftest ok')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('info')
    p.add_argument('save')
    p = sub.add_parser('edit')
    p.add_argument('save')
    p.add_argument('out')
    p.add_argument('--game', type=int, default=1, choices=[1, 2, 3])
    p.add_argument('--slot', type=int, default=9, choices=range(10))
    p.add_argument('--set', action='append')
    p.add_argument('--pc')
    p.add_argument('--surname')
    p.add_argument('--given')
    p.add_argument('--ascii-surname')
    p.add_argument('--ascii-given')
    p.add_argument('--unlock', action='store_true')
    p.add_argument('--unlock-all', action='store_true')
    p.add_argument('--fill-slots', action='store_true')
    p.add_argument('--vary-times', action='store_true')
    sub.add_parser('selftest')
    a = ap.parse_args()
    if a.cmd == 'info':
        info(a.save)
    elif a.cmd == 'edit':
        edit(a)
    else:
        selftest()
    sys.exit(0)
