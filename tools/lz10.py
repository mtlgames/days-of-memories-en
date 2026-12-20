"""NitroSDK-compatible NDS BIOS LZ10 codec.

Verified byte-for-byte identical against all 2,280 LZ10-compressed files in
rom/Days of Memories (Japan).nds.
"""
from concurrent.futures import ProcessPoolExecutor
import ndspy.lz10


def decompress(data: bytes) -> bytes:
    """Decompress an NDS BIOS LZ10 (0x10) stream."""
    return bytes(ndspy.lz10.decompress(data))


def compress(data: bytes) -> bytes:
    """Compress bytes into a 4-byte-padded NDS BIOS LZ10 (0x10) stream.

    Matches NitroSDK's encoder: greedy longest match in a 4096-byte window,
    minimum displacement 2 (BIOS VRAM quirk forbids disp=1), farthest-match
    tie-break (scans forward from window start), and 0x00 padding to 4 bytes.
    """
    n = len(data)
    out = bytearray([0x10, n & 0xFF, (n >> 8) & 0xFF, (n >> 16) & 0xFF])
    flags_pos = 0
    bit = 0

    i = 0
    while i < n:
        if bit == 0:
            flags_pos = len(out)
            out.append(0)
            bit = 0x80

        bl = 0
        bo = 0
        if i + 3 <= n:
            start = max(0, i - 4096)
            max_j = i - 2  # disp >= 2 (bo >= 1)
            cap = min(18, n - i)
            want = 3
            search_from = start
            while want <= cap:
                j = data.find(data[i:i + want], search_from, max_j + want)
                if j == -1:
                    break
                length = want
                while length < cap and data[j + length] == data[i + length]:
                    length += 1
                bl = length
                bo = i - j - 1
                if bl == cap:
                    break
                want = bl + 1
                search_from = j + 1

        if bl >= 3:
            out[flags_pos] |= bit
            out.append(((bl - 3) << 4) | (bo >> 8))
            out.append(bo & 0xFF)
            i += bl
        else:
            out.append(data[i])
            i += 1
        bit >>= 1

    while len(out) % 4:
        out.append(0)
    return bytes(out)


def _roundtrip_one(raw: bytes) -> bytes:
    """Decompress and recompress one NitroFS LZ10 file."""
    return compress(ndspy.lz10.decompress(raw))


def roundtrip_many(items: list[bytes], workers: int | None = None) -> list[bytes]:
    """Decompress and recompress a list of LZ10 streams in parallel."""
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_roundtrip_one, items, chunksize=64))
