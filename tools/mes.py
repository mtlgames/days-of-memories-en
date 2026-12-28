"""Parser and builder for Days of Memories (NDS) root and scenario .mes files (docs/re/text.md)."""
import struct

from tbl import Table

CTRL_P = b"\x5c\x50"
CTRL_NL = b"\x5c\x6e"
NL_PAIR = b"\x5c\x6e\x5c\x6e"

ROOT_BOXES = {
    "common": "system_data",
    "strindex": "name_grid",
    "playername": "player_name",
    "namelist1": "speaker_name",
    "extraopen": "prompt",
    "mapmove": "prompt",
    "nameinput": "prompt",
    "saveload": "saveload",
    "dom1chara": "chara_profile",
    "dom2chara": "chara_profile",
    "dom3chara": "chara_profile",
    "endtitledom1": "ending_title",
    "endtitledom2": "ending_title",
    "endtitledom3": "ending_title",
    "soundnamedom1": "sound_title",
    "soundnamedom2": "sound_title",
    "soundnamedom3": "sound_title",
    "orochiendroll": "credits",
}


def walk_nitrofs(folder, prefix: str = "") -> list[tuple[str, int]]:
    """Return sorted list of (nitrofs_path, file_id) for all named files."""
    out = []
    for name in folder.files:
        out.append((prefix + name, folder.firstID + folder.files.index(name)))
    for name, sub in folder.folders:
        out.extend(walk_nitrofs(sub, prefix + name + "/"))
    return sorted(out)


def _split_root_tokens(body: bytes) -> list[tuple[bytes, int]]:
    """Split a plain root .mes body into (text_bytes, sep_nl_count) chunks at 2-byte/token boundaries."""
    if len(body) % 2 != 0:
        raise ValueError(f"root .mes body length {len(body)} is not even")
    chunks: list[tuple[bytes, int]] = []
    cur = bytearray()
    i = 0
    n = len(body)
    while i < n:
        pair = body[i : i + 2]
        if pair == b"\x00\x00":
            raise ValueError(f"unexpected 0x0000 inside root .mes body at {i:#x}")
        if pair == CTRL_NL and i + 2 < n and body[i + 2 : i + 4] == CTRL_NL:
            sep_n = 0
            while i < n and body[i : i + 2] == CTRL_NL:
                sep_n += 1
                i += 2
            chunks.append((bytes(cur), sep_n))
            cur.clear()
            continue
        if pair == CTRL_P and body[i + 2 : i + 4] in (b"11", b"22"):
            cur += body[i : i + 4]
            i += 4
        else:
            cur += pair
            i += 2
    if cur:
        raise ValueError(f"unterminated trailing bytes ({len(cur)} B) in root .mes")
    return chunks


def parse_root_mes(data: bytes, tbl: Table, stem: str) -> dict:
    """Decode a plain root .mes file into a JSON-serializable dict."""
    pad_null = data.endswith(b"\x00\x00")
    body = data[:-2] if pad_null else data
    chunks = _split_root_tokens(body)
    box = ROOT_BOXES.get(stem, "root")
    entries = []
    for idx, (chunk, sep_n) in enumerate(chunks):
        jp, used = tbl.decode(chunk, length=len(chunk))
        if used != len(chunk):
            raise ValueError(f"{stem}@{idx:03d}: consumed {used} != {len(chunk)}")
        entry = {
            "id": f"{stem}@{idx:03d}",
            "index": idx,
            "box": box,
            "jp": jp,
            "en": "",
            "sep_n": sep_n,
        }
        if stem == "common":
            entry["data"] = True
        entries.append(entry)
    return {
        "file": f"{stem}.mes",
        "format": "root",
        "pad_null": pad_null,
        "entries": entries,
    }


def encode_player_name_1byte(text: str) -> bytes:
    """Encode an English player name (1..9 printable ASCII chars, no '\\') into a 10-byte 0xFF-terminated slot."""
    raw = text.encode("ascii")
    if not (1 <= len(raw) <= 9):
        raise ValueError(f"player name {text!r} must be 1..9 ASCII bytes, got {len(raw)}")
    if b"\\" in raw or any(b < 0x20 or b > 0x7E for b in raw):
        raise ValueError(f"player name {text!r} contains invalid ASCII byte")
    return raw.ljust(10, b"\xff")


def build_root_mes(doc: dict, tbl: Table, use_en: bool = False, align4: bool = False) -> bytes:
    """Encode a parsed root .mes dict back to decompressed bytes."""
    is_playername = doc.get("file") == "playername.mes"
    out = bytearray()
    for e in doc["entries"]:
        if use_en and e.get("en"):
            if is_playername:
                out += encode_player_name_1byte(e["en"])
                out += CTRL_NL * 2
                continue
            text = e["en"]
        else:
            text = e["jp"]
        out += tbl.encode(text)
        out += CTRL_NL * e["sep_n"]
    if align4:
        out += b"\x00" * ((-len(out)) % 4)
    elif doc.get("pad_null"):
        out += b"\x00\x00"
    return bytes(out)


def parse_script_mes(data: bytes, tbl: Table, stem: str, speakers: list[str] | None = None) -> dict:
    """Decode a scenario /Script/*.mes file into a JSON-serializable dict."""
    entries = []
    off = 0
    n = len(data)
    while off + 12 <= n:
        op = struct.unpack_from("<H", data, off)[0]
        if op > 0x2C:
            raise ValueError(f"{stem}: bad opcode {op:#x} at {off:#x}")
        size = struct.unpack_from("<h", data, off + 2)[0] if op in (0, 1) else 12
        if size <= 0 or off + size > n:
            raise ValueError(f"{stem}: bad record size {size} at {off:#x}")

        if op == 0:
            tlen, spk = struct.unpack_from("<Hh", data, off + 4)
            text_bytes = data[off + 8 : off + 8 + tlen]
            tail = data[off + 8 + tlen : off + size]
            if tail not in (NL_PAIR, NL_PAIR + b"\x00\x00"):
                raise ValueError(f"{stem}@{off:06X}: unexpected tail {tail.hex()}")
            jp, used = tbl.decode(text_bytes, length=len(text_bytes))
            if used != len(text_bytes):
                raise ValueError(f"{stem}@{off:06X}: consumed {used} != {len(text_bytes)}")
            if spk == -1:
                speaker = ""
            elif speakers is not None and 0 <= spk < len(speakers):
                speaker = speakers[spk]
            else:
                speaker = f"#{spk}"
            entries.append({
                "id": f"{stem}@{off:06X}",
                "addr": f"0x{off:06X}",
                "op": 0,
                "speaker_id": spk,
                "speaker": speaker,
                "box": "dialogue",
                "jp": jp,
                "en": "",
            })
        elif op == 1:
            lens = struct.unpack_from("<6H", data, off + 4)
            pos = off + 16
            seen_zero = False
            for cidx, opt_len in enumerate(lens):
                if opt_len == 0:
                    seen_zero = True
                    continue
                if seen_zero:
                    raise ValueError(f"{stem}@{off:06X}: non-contiguous choice lengths {lens}")
                opt_bytes = data[pos : pos + opt_len]
                jp, used = tbl.decode(opt_bytes, length=opt_len)
                if used != opt_len:
                    raise ValueError(f"{stem}@{off:06X}_{cidx}: consumed {used} != {opt_len}")
                entries.append({
                    "id": f"{stem}@{off:06X}_{cidx}",
                    "addr": f"0x{off:06X}",
                    "op": 1,
                    "choice_idx": cidx,
                    "box": "choice",
                    "jp": jp,
                    "en": "",
                })
                pos += opt_len
            tail = data[pos : off + size]
            if tail not in (NL_PAIR, NL_PAIR + b"\x00\x00"):
                raise ValueError(f"{stem}@{off:06X}: unexpected op=1 tail {tail.hex()}")
        off += size

    if off != n:
        raise ValueError(f"{stem}: bytecode ended at {off} != {n}")

    return {
        "file": f"Script/{stem}.mes",
        "format": "scenario",
        "entries": entries,
    }


def _iter_instructions(data: bytes):
    off = 0
    n = len(data)
    while off + 12 <= n:
        op = struct.unpack_from("<H", data, off)[0]
        if op > 0x2C:
            raise ValueError(f"bad opcode {op:#x} at {off:#x}")
        size = struct.unpack_from("<h", data, off + 2)[0] if op in (0, 1) else 12
        if size <= 0 or off + size > n:
            raise ValueError(f"bad record size {size} at {off:#x}")
        yield off, op, data[off : off + size]
        off += size
    if off != n:
        raise ValueError(f"trailing bytes at {off} != {n}")


# op -> position of its u16 absolute script offset: 0x1F open the city map, 0x23 ending (its copy is never read)
ABS_OFFSET_OPS = {0x1F: 2, 0x23: 4}


def build_script_mes(orig_data: bytes, doc: dict, tbl: Table, use_en: bool = False) -> bytes:
    """Repack a scenario /Script/*.mes file from orig_data + doc entries, recalculating every script offset."""
    by_op0: dict[int, dict] = {}
    by_op1: dict[int, list[dict]] = {}
    for e in doc["entries"]:
        addr = int(e["addr"], 16)
        if e["op"] == 0:
            by_op0[addr] = e
        elif e["op"] == 1:
            by_op1.setdefault(addr, []).append(e)
    for lst in by_op1.values():
        lst.sort(key=lambda x: x["choice_idx"])

    insts = list(_iter_instructions(orig_data))
    orig_off_to_idx = {orig_off: idx for idx, (orig_off, _, _) in enumerate(insts)}
    orig_off_to_idx[len(orig_data)] = len(insts)

    out = bytearray()
    new_offs: list[int] = []

    for orig_off, op, raw in insts:
        new_offs.append(len(out))
        if op == 0:
            e = by_op0[orig_off]
            text = e["en"] if (use_en and e.get("en")) else e["jp"]
            text_bytes = tbl.encode(text)
            body = struct.pack("<Hh", len(text_bytes), e["speaker_id"]) + text_bytes + NL_PAIR
            pad_len = (-(4 + len(body))) % 4
            total_size = 4 + len(body) + pad_len
            out += struct.pack("<Hh", 0, total_size) + body + (b"\x00" * pad_len)
        elif op == 1:
            opts = by_op1[orig_off]
            opt_bytes = [tbl.encode(e["en"] if (use_en and e.get("en")) else e["jp"]) for e in opts]
            if len(opt_bytes) > 6:
                raise ValueError(f"op=1 at {orig_off:#x} has {len(opt_bytes)} options (>6)")
            lens = [len(b) for b in opt_bytes] + [0] * (6 - len(opt_bytes))
            body = struct.pack("<6H", *lens) + b"".join(opt_bytes) + NL_PAIR
            pad_len = (-(4 + len(body))) % 4
            total_size = 4 + len(body) + pad_len
            out += struct.pack("<Hh", 1, total_size) + body + (b"\x00" * pad_len)
        else:
            out += raw

    new_offs.append(len(out))

    # Recalculate every signed 16-bit relative jump offset (op 0x02/0x03 at +8, op 0x29 at +2).
    for idx, (orig_off, op, raw) in enumerate(insts):
        if op in (2, 3):
            rel_off = 8
        elif op == 0x29:
            rel_off = 2
        else:
            continue
        orig_rel = struct.unpack_from("<h", raw, rel_off)[0]
        target_orig = orig_off + orig_rel
        if target_orig not in orig_off_to_idx:
            raise ValueError(f"op {op:#x} at {orig_off:#x} jumps to non-instruction {target_orig:#x}")
        target_idx = orig_off_to_idx[target_orig]
        new_rel = new_offs[target_idx] - new_offs[idx]
        if -32768 <= new_rel <= 32767 and (op != 0x29 or new_rel != 0):
            struct.pack_into("<h", out, new_offs[idx] + rel_off, new_rel)
        elif op == 0x29:
            # Extended 32-bit jump handled by OV3 hook (s16 at +2 == 0, s32 at +4)
            struct.pack_into("<h", out, new_offs[idx] + 2, 0)
            struct.pack_into("<i", out, new_offs[idx] + 4, new_rel)
        else:
            raise ValueError(
                f"{doc['file']} op {op:#x} at {orig_off:#x}->{new_offs[idx]:#x}: "
                f"relative jump {new_rel} overflows s16"
            )

    # Absolute u16 offsets: the VM reloads the script after the map screen and resumes at op 0x1F's (issue #1).
    for idx, (orig_off, op, raw) in enumerate(insts):
        if op in ABS_OFFSET_OPS:
            at = ABS_OFFSET_OPS[op]
            target = struct.unpack_from("<H", raw, at)[0]
            if target not in orig_off_to_idx:
                raise ValueError(f"op {op:#x} at {orig_off:#x} resumes at non-instruction {target:#x}")
            struct.pack_into("<H", out, new_offs[idx] + at, new_offs[orig_off_to_idx[target]])

    return bytes(out)
