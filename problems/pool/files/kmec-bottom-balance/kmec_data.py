"""Read a small fixed subset of Kmec et al., Zenodo 7657002 v4 (2023-02-20).
Jakub Kmec, Miloslav Šír, Tomáš Fürst and Rostislav Vodák, CC BY 4.0.
https://doi.org/10.5281/zenodo.7657002  https://creativecommons.org/licenses/by/4.0/
Python 3.9+. No MATLAB interpreter. Networking is opt-in via --fetch.
No paths from remote files are ever used as filesystem paths.
"""
import argparse
import array
import hashlib
import math
from pathlib import Path
import struct
import sys
from urllib.request import Request, urlopen
import zlib

BASE = Path(__file__).resolve().parent
URL = "https://zenodo.org/api/records/7657002/files/simulation%20data.zip/content"
TOTAL = 661728748
PRIMARY = ("field", "fig9a", "f403", "f404", "f405")
# Inclusive HTTP byte ranges in the v2023-02-20 dataset. Digests cover
# the ZIP local headers and compressed payloads, not the whole archive.
RANGES = {
    "field": (7969139, 8169199, "baa8e6ccc6d10970cb3d5dd51b837f4a54329c80e13a9117147a83382c5c487e"),
    "fig2": (0, 242663, "a72ff826f527ef927122985556f6f8e3bfc11d5752c92c98465d3c7155f1e299"),
    "q2": (9953210, 10043229, "5d0ccda1776f20d1999576ccb04adc8e70181d190daa6add7d2948671aa6126a"),
    "q4": (12313733, 12402656, "665eba6c2558ca77bc6032aa148ceaa287ab9e39e24bb13da63d346c077c7bfe"),
    "q8": (14619413, 14706826, "116e55e579114e90529e6f69fc2034606a82a3183732e4ff8d6ca8d079336e92"),
    "q16": (16858586, 16944330, "77cd773a82cdd4707b010576a7aaa10db1b50c656deced7e20a60f65fca0ee5d"),
    "q32": (19016220, 19100024, "9fefae5ef63a2e2ff2f9cebb5843f98699865b744cfe2758e0f71170344921fa"),
    "fig9a": (242729, 3030528, "3df9b81ab15f1b7b261eef20de62f82b4f3c543032baa2a0a52fc72ca1af5540"),
    "q8dry": (14415138, 14461546, "2283c6e7e5a564ff7ef12b2e05a6ffe159003a74f011904c93d4e4595e4eee45"),
    "alpha70": (43423772, 43463342, "e6f7c51654a1ca97384ba5c0b81ca57f26b8ad7a24744860c93aefd390729102"),
    "q2wet": (10227498, 10319775, "cb89af62774f82e32390bb272964dc6808ae9a346ad2bfeb267f09cedb342112"),
    "q8wet": (14888751, 14980287, "3188989b332e12f0af26d3674756c9899418ca5a54d0761f7340c885f23f3a67"),
    "f403": (323590032, 332509060, "26c8f9829653f86fcd47aceca48fb22ca9a91bf958209059623979c9727eca51"),
    "f405": (341423094, 350384984, "4f1f616da87edd07f39d4946c519a9647cf38c434770ea528e5f883797edbcde"),
    "f404": (332509061, 341423093, "c33f1429a714cb37b3d8f6cb132d0e153dfa950f8a60ece572a364fe45e37e99"),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def checked(data, tag):
    start, end, sha = RANGES[tag]
    check(len(data) == end + 1 - start, "length mismatch: " + tag)
    check(hashlib.sha256(data).hexdigest() == sha, "SHA-256 mismatch: " + tag)
    return data


def fetch(tag):
    start, end, _ = RANGES[tag]
    req = Request(URL, headers={"Range": "bytes=%s-%s" % (start, end),
                               "Accept-Encoding": "identity"})
    with urlopen(req, timeout=60) as res:
        expected = f"bytes {start}-{end}/{TOTAL}"
        check(res.status == 206 and res.headers.get("Content-Range") == expected,
              "Exact ranges required. Refusing full archive or wrong range.")
        return checked(res.read(end + 2 - start), tag)


def members(tag):
    """Parse only pre-hashed local entries with regular sizes, no data descriptors."""
    buf = checked((BASE / (tag + ".bin")).read_bytes(), tag)
    pos = 0
    while pos < len(buf):
        sig, _, flags, method, _, _, crc, size, usize, n, x = struct.unpack_from(
            "<4s5H3I2H", buf, pos)
        check(sig == b"PK\x03\x04" and flags & 9 == 0 and method in (0, 8),
              "Unexpected ZIP entry")
        name = buf[pos + 30:pos + 30 + n].decode("ascii")
        pos += 30 + n + x
        payload = buf[pos:pos + size]
        pos += size
        raw = zlib.decompress(payload, -15) if method == 8 else payload
        check(len(raw) == usize and zlib.crc32(raw) == crc, "CRC32 error")
        if not name.endswith("/"):
            yield name, raw
    check(pos == len(buf), "Bad ZIP boundary")


def matrices(raw):
    """The sampled MAT-v5 files have real double matrices, little-endian,
    compressed individually. Arrays retain MATLAB column-major order."""
    check(raw.startswith(b"MATLAB 5.0") and raw[124:128] == b"\0\1IM", "MAT header")
    result = {}
    shapes = set()
    offset = 128
    while offset < len(raw):
        kind, length = struct.unpack_from("<II", raw, offset)
        check(kind == 15, "miCOMPRESSED expected")
        block = zlib.decompress(raw[offset+8:offset+8+length])
        offset += 8 + length
        header = struct.unpack_from("<8I", block)
        check(header[:7] == (14, len(block)-8, 6, 8, 6, 0, 5), "Real mxDOUBLE required")
        check(header[7] in (8, 12), "Expected 2D or 3D MAT data")
        shape = struct.unpack_from("<%dI" % (header[7] // 4), block, 32)
        shapes.add(shape)
        i = 32 + 8 * ((header[7] + 7) // 8)
        typ, count = struct.unpack_from("<II", block, i)
        key = block[i+8:i+8+count].decode("ascii")
        check(typ == 1 and key in ("Saturation", "Pressure", "randomPerm")
              and key not in result, "Unexpected variable")
        i += 8 + 8 * ((count + 7) // 8)
        size = math.prod(shape) * 8
        check(struct.unpack_from("<II", block, i) == (9, size)
              and len(block) == i + 8 + size, "Bad matrix size")
        values = array.array("d")
        values.frombytes(block[i+8:])
        if sys.byteorder != "little":
            values.byteswap()
        check(all(map(math.isfinite, values)), "Non-finite value")
        result[key] = values
    check(offset == len(raw) and len(shapes) == 1, "Inconsistent matrices")
    return shapes.pop(), result


def sample(tag):
    (name, raw), = members(tag)
    shape, data = matrices(raw)
    return shape, data["Saturation"], data["Pressure"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch", action="store_true", help="download only missing byte ranges")
    ap.add_argument("--all", action="store_true", help="include inputs for Table 2 and pressure controls")
    ap.add_argument("--supplement", action="store_true", help="supplement only")
    ap.add_argument("--dir", required=True, type=Path, help="directory for private raw chunks")
    args = ap.parse_args()
    BASE = args.dir.resolve()
    if BASE == Path(__file__).resolve().parent:
        ap.error("Use a separate directory for raw archive chunks.")
    if args.fetch:
        BASE.mkdir(parents=True, exist_ok=True)
    for tag in RANGES:
        if not args.all and (tag in PRIMARY) == args.supplement:
            continue
        f = BASE / (tag + ".bin")
        if args.fetch and not f.exists():
            content = fetch(tag)
            with f.open("xb") as out:
                out.write(content)
        for name, raw in members(tag):
            dims, _ = matrices(raw)
            print(tag, dims, hashlib.sha256(raw).hexdigest(), name)
