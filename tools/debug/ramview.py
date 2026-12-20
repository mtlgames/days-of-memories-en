"""Hex view of the same RAM range across dumps, as dwords side by side (base 0x02000000 dumps).

    python -X utf8 tools/debug/ramview.py 02028380 0x100 d1/ram_000700.bin d1/ram_001000.bin ..
"""
import struct
import sys

lo, n = int(sys.argv[1], 16), int(sys.argv[2], 0)
ds = [open(f, 'rb').read() for f in sys.argv[3:]]
for a in range(lo, lo + n, 4):
    o = a - 0x02000000
    vals = [struct.unpack_from('<I', d, o)[0] for d in ds]
    mark = '' if len(set(vals)) == 1 else ' *'
    print(f'{a:08X} ' + ' '.join(f'{v:08X}' for v in vals) + mark)
