"""Show the non-empty runs of a DeSmuME .dsv save (raw 32 KB before the footer), or diff two.

    python -X utf8 tools/debug/savview.py A.dsv [B.dsv]
"""
import sys


def raw(p):
    d = open(p, 'rb').read()
    i = d.find(b'|<--Snip above here')
    return d[:i] if i > 0 else d


a = raw(sys.argv[1])
b = raw(sys.argv[2]) if len(sys.argv) > 2 else None
if b is None:
    runs, start = [], None
    for i, x in enumerate(a + b'\0'):
        if x not in (0, 0xFF) and start is None:
            start = i
        elif x in (0, 0xFF) and start is not None:
            if runs and start - runs[-1][1] < 16:
                runs[-1][1] = i
            else:
                runs.append([start, i])
            start = None
    for s, e in runs:
        print(f'{s:05X}..{e:05X} ({e - s}) {a[s:min(e, s + 48)].hex(" ")}')
else:
    diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    print(len(diff), 'bytes differ')
    for i in diff[:200]:
        print(f'{i:05X} {a[i]:02X} -> {b[i]:02X}')
