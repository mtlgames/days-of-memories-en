"""Graphics text: render NitroFS BG screens / OBJ tile sheets to PNG and re-import edited PNGs (docs/re/graphics.md).

    python -X utf8 tools/gfx.py render OUT.png CHAR --pal PAL [--screen SCREEN --w TILES] [--bpp 8|4] [--palidx N] [--cols N]
    python -X utf8 tools/gfx.py check            re-import every gfx/manifest.tsv row against the original ROM (no write)
    python -X utf8 tools/gfx.py check-rows FILE  the same for one group's rows (no header needed)
    python -X utf8 tools/gfx.py --selftest

CHAR/SCREEN/PAL are NitroFS paths (e.g. infodom1/eplace_01_bg_eplace_01c.bin); LZ10 files are decompressed.
BG (--screen): the PNG is the composed screen, W tiles wide; GBA text-BG entries (tile 10 bits, h/v flip, palette bank).
OBJ (no --screen): the PNG is the raw 1D tile sheet, --cols tiles per row (pick the sprite width so text reads).
Edit in the palette's exact colours only (8-bit RGB PNG, no antialiasing). Import keeps a pixel's original index
when its colour matches, writes a tile in place when every cell using it agrees, and gives a cell whose edit
disagrees with the tile's other users a new tile (a reused identical tile if one exists) by retargeting its screen
entry. gfx/manifest.tsv (group, png, char, screen, pal, w, bpp, palidx, cols) lists every redraw; build.py imports
them in order, each row seeing the earlier rows' output; tiles that another manifest row's screen uses are kept.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "gfx/manifest.tsv"
FIELDS = ["group", "png", "char", "screen", "pal", "w", "bpp", "palidx", "cols"]


def unlz(data):
    import lz10
    if data[:1] == b"\x10":
        try:
            return lz10.decompress(bytes(data)), True
        except Exception:
            pass
    return bytes(data), False


def relz(raw):
    import ndspy.lz10
    comp = ndspy.lz10.compress(raw)
    return comp + b"\x00" * (-len(comp) % 4)


def colours(pal, bpp, palidx):
    n = 256 if bpp == 8 else 16
    out = []
    for bank in range(len(pal) // (2 * n)):
        cols = []
        for i in range(n):
            v = int.from_bytes(pal[(bank * n + i) * 2:(bank * n + i) * 2 + 2], "little")
            cols.append(((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3))
        out.append(cols)
    return out if out else [[(0, 0, 0)] * n]


def tiles_of(char, bpp):
    size = 64 if bpp == 8 else 32
    out = []
    for t in range(len(char) // size):
        b = char[t * size:(t + 1) * size]
        out.append(list(b) if bpp == 8 else [x for byte in b for x in (byte & 15, byte >> 4)])
    return out


def pack(tiles, bpp):
    if bpp == 8:
        return bytes(p for t in tiles for p in t)
    return bytes(t[i] | t[i + 1] << 4 for t in tiles for i in range(0, 64, 2))


def flip(block, h, v):
    rows = [block[y * 8:(y + 1) * 8] for y in range(8)]
    if v:
        rows = rows[::-1]
    if h:
        rows = [r[::-1] for r in rows]
    return [p for r in rows for p in r]


def cells(screen, w, bpp):
    """(x, y, tile, hflip, vflip, bank) per screen entry."""
    ents = [int.from_bytes(screen[i:i + 2], "little") for i in range(0, len(screen) - 1, 2)]
    return [(i % w, i // w, e & 0x3FF, e >> 10 & 1, e >> 11 & 1, e >> 12 if bpp == 4 else 0) for i, e in enumerate(ents)]


def render(char, pal, bpp, palidx=0, screen=None, w=32, cols=16):
    tiles, pals = tiles_of(char, bpp), colours(pal, bpp, palidx)
    if screen is not None:
        cs = cells(screen, w, bpp)
        img = Image.new("RGB", (w * 8, (len(cs) + w - 1) // w * 8))
        for x, y, t, h, v, bank in cs:
            block = flip(tiles[t], h, v) if t < len(tiles) else [0] * 64
            p = pals[bank if bpp == 4 else palidx]
            for i, c in enumerate(block):
                img.putpixel((x * 8 + i % 8, y * 8 + i // 8), p[c])
        return img
    img = Image.new("RGB", (cols * 8, (len(tiles) + cols - 1) // cols * 8))
    for t, block in enumerate(tiles):
        for i, c in enumerate(block):
            img.putpixel((t % cols * 8 + i % 8, t // cols * 8 + i // 8), pals[palidx][c])
    return img


def to_index(rgb, orig_idx, p, where):
    if p[orig_idx] == rgb:
        return orig_idx
    try:
        return p.index(rgb)
    except ValueError:
        raise ValueError(f"{where}: colour {rgb} is not in the palette") from None


def import_png(img, char, pal, bpp, palidx=0, screen=None, w=32, cols=16, locked=()):
    """(new char, new screen or None, notes). locked: tile indices other screens use (never edited in place)."""
    img = img.convert("RGB")
    tiles, pals = tiles_of(char, bpp), colours(pal, bpp, palidx)
    notes = []
    if screen is None:
        if img.size != (cols * 8, (len(tiles) + cols - 1) // cols * 8):
            raise ValueError(f"sheet size {img.size} != render size for {len(tiles)} tiles at {cols} cols")
        for t, block in enumerate(tiles):
            ox, oy = t % cols * 8, t // cols * 8
            tiles[t] = [to_index(img.getpixel((ox + i % 8, oy + i // 8)), block[i], pals[palidx], f"tile {t} px {i}")
                        for i in range(64)]
        return pack(tiles, bpp), None, notes
    cs = cells(screen, w, bpp)
    if img.size != (w * 8, (len(cs) + w - 1) // w * 8):
        raise ValueError(f"image size {img.size} != screen {w}x{(len(cs) + w - 1) // w} tiles")
    ents = [int.from_bytes(screen[i:i + 2], "little") for i in range(0, len(screen) - 1, 2)]
    want = {}  # tile -> [(cell index, unflipped edited block)]
    for n, (x, y, t, h, v, bank) in enumerate(cs):
        if t >= len(tiles):
            continue
        p = pals[bank if bpp == 4 else palidx]
        orig = flip(tiles[t], h, v)
        block = [to_index(img.getpixel((x * 8 + i % 8, y * 8 + i // 8)), orig[i], p, f"cell ({x},{y}) px {i}")
                 for i in range(64)]
        want.setdefault(t, []).append((n, flip(block, h, v)))
    original = [list(t) for t in tiles]
    for t, uses in want.items():
        variants = []
        for n, block in uses:
            if block not in variants:
                variants.append(block)
        if len(variants) == 1 and t not in locked:
            tiles[t] = variants[0]
            continue
        keep = original[t] if t in locked or original[t] in variants else variants[0]
        for n, block in uses:
            if block == keep:
                continue
            new = tiles.index(block) if block in tiles else None
            if new is None:
                tiles.append(block)
                new = len(tiles) - 1
                notes.append(f"tile {t}: new tile {new} for cell {n} (shared tile edited differently)")
            ents[n] = (ents[n] & ~0x3FF) | new
        tiles[t] = keep
    if len(tiles) > 1024:
        raise ValueError("more than 1024 tiles")
    if len(tiles) > len(original):
        notes.append(f"tile count {len(original)} -> {len(tiles)}: check VRAM room in the emulator")
    return pack(tiles, bpp), b"".join(e.to_bytes(2, "little") for e in ents), notes


def rows(path=MANIFEST):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and not line.startswith("group\t"):
            r = dict(zip(FIELDS, line.split("\t")))
            out.append(r)
    return out


def apply(files, rs=None):
    """files: {nitro path: bytes} (getter/setter view, compressed as stored). Applies every manifest row in order."""
    rs = rows() if rs is None else rs
    by_char = {}
    for r in rs:
        by_char.setdefault(r["char"], []).append(r)
    screen_users = {}
    for r in rs:
        if r.get("screen"):
            screen_users.setdefault(r["screen"], set()).add(r["char"])
    log = []
    for r in rs:
        bpp, w = int(r.get("bpp") or 8), int(r.get("w") or 32)
        palidx, cols = int(r.get("palidx") or 0), int(r.get("cols") or 16)
        char, czip = unlz(files[r["char"]])
        pal, _ = unlz(files[r["pal"]])
        screen = szip = None
        if r.get("screen"):
            screen, szip = unlz(files[r["screen"]])
        locked = set()
        for other in by_char[r["char"]]:
            if other is not r and other.get("screen") and other["screen"] != r.get("screen"):
                locked |= {c[2] for c in cells(unlz(files[other["screen"]])[0], int(other.get("w") or 32), bpp)}
        img = Image.open(ROOT / r["png"])
        nchar, nscreen, notes = import_png(img, char, pal, bpp, palidx, screen, w, cols, locked)
        if nscreen is not None and nscreen != screen and len(screen_users.get(r["screen"], ())) > 1:
            raise ValueError(f"{r['png']}: needs new tiles but screen {r['screen']} is shared by other chars")
        files[r["char"]] = relz(nchar) if czip else nchar
        if nscreen is not None and nscreen != screen:
            files[r["screen"]] = relz(nscreen) if szip else nscreen
        log += [f"{r['png']}: {n}" for n in notes]
    return log


def rom_files(rom):
    import mes
    names = dict(mes.walk_nitrofs(rom.filenames))

    class View:
        def __getitem__(self, k):
            return rom.files[names[k]]

        def __setitem__(self, k, v):
            rom.files[names[k]] = v
    return View()


def main(argv):
    sys.path.insert(0, str(ROOT / "tools"))
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()
    import ndspy.rom
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/Days of Memories (Japan).nds"))
    files = rom_files(rom)
    if argv[0] == "render":
        args = argv[1:]
        opt = {a: args[i + 1] for i, a in enumerate(args) if a.startswith("--")}
        pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
        out, char = pos
        bpp = int(opt.get("--bpp", 8))
        img = render(unlz(files[char])[0], unlz(files[opt["--pal"]])[0], bpp, int(opt.get("--palidx", 0)),
                     unlz(files[opt["--screen"]])[0] if "--screen" in opt else None, int(opt.get("--w", 32)),
                     int(opt.get("--cols", 16)))
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
        print(f"wrote {out} {img.size}; manifest row: <group>\t<png>\t{char}\t{opt.get('--screen', '')}\t{opt['--pal']}"
              f"\t{opt.get('--w', '')}\t{bpp}\t{opt.get('--palidx', 0)}\t{opt.get('--cols', '')}")
        return 0
    if argv[0] == "check":
        rs = rows()
        for line in apply(files, rs):
            print(line)
        bad = verify_screens(files, rs)
        if bad:
            for line in bad:
                print("MISMATCH:", line)
            return 1
        print(f"{len(rs)} manifest rows import cleanly (post-apply render verified)")
        return 0
    if argv[0] == "check-rows":
        rs = rows(Path(argv[1]))
        bad = [r.get("png") for r in rs if len(r) != len(FIELDS) or not (ROOT / r["png"]).is_file()]
        if bad:
            print(f"rows with missing columns or png: {bad}")
            return 1
        for line in apply(files, rs):
            print(line)
        mism = verify_screens(files, rs)
        if mism:
            for line in mism:
                print("MISMATCH:", line)
            return 1
        print(f"OK: {len(rs)} rows import cleanly (post-apply render verified)")
        return 0
    print(__doc__)
    return 2


def verify_screens(files, rs):
    """Render every BG screen row after apply() and verify pixel-exact match against its source PNG."""
    bad = []
    for r in rs:
        if not r.get("screen"):
            continue
        bpp, w = int(r.get("bpp") or 8), int(r.get("w") or 32)
        palidx = int(r.get("palidx") or 0)
        got = render(unlz(files[r["char"]])[0], unlz(files[r["pal"]])[0], bpp, palidx,
                     unlz(files[r["screen"]])[0], w)
        want = Image.open(ROOT / r["png"]).convert("RGB")
        if got.size != want.size or got.tobytes() != want.tobytes():
            diff = sum(1 for a, b in zip(got.getdata(), want.getdata()) if a != b)
            bad.append(f"{r['png']}: {diff} mismatched pixels after apply()")
    return bad


def selftest():
    pal = b"".join(v.to_bytes(2, "little") for v in [0, 0x7FFF, 0x001F] + [0] * 253)
    t0, t1 = bytes([1] * 64), bytes([0] * 64)
    char = t0 + t1
    screen = (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little") + (1 | 0x400).to_bytes(2, "little")
    img = render(char, pal, 8, screen=screen, w=2)
    assert img.size == (16, 16) and img.getpixel((0, 0)) == (248, 248, 248)
    c2, s2, notes = import_png(img, char, pal, 8, screen=screen, w=2)
    assert (c2, s2) == (char, screen) and not notes
    img.putpixel((0, 0), (248, 0, 0))  # edit one of two cells sharing tile 0
    c3, s3, notes = import_png(img, char, pal, 8, screen=screen, w=2)
    assert len(c3) == 192 and s3[0:2] == (2).to_bytes(2, "little") and s3[2:4] == (0).to_bytes(2, "little"), notes
    assert render(c3, pal, 8, screen=s3, w=2).tobytes() == img.tobytes()
    # Edit a flipped cell sharing tile 1 (cell 3 has hflip=1): allocated tile must round-trip without mirroring
    img_f = render(char, pal, 8, screen=screen, w=2)
    img_f.putpixel((8, 8), (248, 0, 0))  # top-left pixel of flipped cell (1, 1)
    cf, sf, _ = import_png(img_f, char, pal, 8, screen=screen, w=2)
    assert render(cf, pal, 8, screen=sf, w=2).tobytes() == img_f.tobytes(), "flipped shared tile mirrored"
    # Also test when the flipped cell's tile is locked (another screen uses it)
    cf2, sf2, _ = import_png(img_f, char, pal, 8, screen=screen, w=2, locked={1})
    assert render(cf2, pal, 8, screen=sf2, w=2).tobytes() == img_f.tobytes(), "locked flipped tile mirrored"
    img2 = render(char, pal, 8, cols=2)
    img2.putpixel((8, 0), (248, 248, 248))
    c4, _, _ = import_png(img2, char, pal, 8, cols=2)
    assert c4[64] == 1 and c4[65] == 0
    try:
        img2.putpixel((1, 1), (1, 2, 3))
        import_png(img2, char, pal, 8, cols=2)
        raise AssertionError("bad colour accepted")
    except ValueError:
        pass
    print("gfx selftest ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
