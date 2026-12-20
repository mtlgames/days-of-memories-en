"""List the records of a /Script/*.mes file (docs/re/text.md): offset, op, size, and for text/choice the speaker.

    python -X utf8 tools/debug/mes_records.py dom1OP_0701_1 [--rom ROM] [--text]

--text lists only text (op 0) and choice (op 1) records, the ones the string viewer (warp.lua VIEW=1) shows.
"""
import argparse
import struct

import ndspy.lz10
import ndspy.rom


def records(data):
    """Yield (offset, op, size) walking the bytecode; text/choice sizes come from their s16 at +2."""
    off = 0
    while off + 12 <= len(data):
        op = struct.unpack_from('<H', data, off)[0]
        if op > 0x2C:
            raise ValueError(f'bad op {op:#x} at {off:#x}')
        size = struct.unpack_from('<h', data, off + 2)[0] if op in (0, 1) else 12
        if size <= 0:
            raise ValueError(f'bad size {size} at {off:#x}')
        yield off, op, size
        off += size


def load(rom, name):
    return ndspy.lz10.decompress(rom.getFileByName(f'Script/{name}.mes'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--rom', default='rom/Days of Memories (Japan).nds')
    ap.add_argument('--text', action='store_true')
    a = ap.parse_args()
    data = load(ndspy.rom.NintendoDSRom.fromFile(a.rom), a.script)
    print(f'# {a.script}: {len(data)} bytes')
    for off, op, size in records(data):
        if a.text and op > 1:
            continue
        extra = ''
        if op == 0:
            extra = f' len={struct.unpack_from("<H", data, off + 4)[0]} spk={struct.unpack_from("<h", data, off + 6)[0]}'
        print(f'{off:06X} op={op:02X} size={size}{extra}')
