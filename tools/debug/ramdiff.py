"""Find RAM bytes that label screens: groups of dumps (same screen) must agree inside, differ between groups.

    python -X utf8 tools/debug/ramdiff.py --lo 02028380 --hi 021BF120 "a=d1/ram_000700.bin" "b=d1/ram_001000.bin" "c=d1/ram_001500.bin,d1/ram_001700.bin"

Each arg is NAME=dump[,dump..] (4 MB main RAM dumps from tools/debug/dumpat.lua, base 0x02000000). Prints addresses
where every group is internally constant and all group values differ, with the value per group.
"""
import argparse

ap = argparse.ArgumentParser()
ap.add_argument('groups', nargs='+')
ap.add_argument('--lo', default='02028380')
ap.add_argument('--hi', default='021BF120')
ap.add_argument('--max', type=int, default=60)
ap.add_argument('--distinct', type=int, default=0, help='min distinct values across groups (default: all groups)')
a = ap.parse_args()
lo, hi = int(a.lo, 16) - 0x02000000, int(a.hi, 16) - 0x02000000
groups = []
for g in a.groups:
    name, files = g.split('=', 1)
    groups.append((name, [open(f, 'rb').read()[lo:hi] for f in files.split(',')]))
need = a.distinct or len(groups)
hits = 0
for i in range(hi - lo):
    vals = []
    for _, ds in groups:
        v = ds[0][i]
        if any(d[i] != v for d in ds[1:]):
            break
        vals.append(v)
    else:
        if len(set(vals)) >= need:
            print(f'{0x02000000 + lo + i:08X}', ' '.join(f'{n}={v:02X}' for (n, _), v in zip(groups, vals)))
            hits += 1
            if hits >= a.max:
                break
print('hits', hits)
