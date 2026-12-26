"""Rebuild profiles.csv from the CC BY 4.0 sources listed in sources.json.

By dainuofei, CC BY 4.0. See the entry and README for attribution and units.
--online checks the exact byte ranges before decoding any ZIP payload.
--local DIR checks already extracted files in DIR/{rome,yao}. No execution,
disk extraction or remote code. Without --emit, compare to the offline CSV.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen
import zlib

BASE = Path(__file__).resolve().parent
LIMIT = 300_000


def checked(data, info, name):
    if hashlib.sha256(data).hexdigest() != info["sha256"]:
        raise ValueError(f"{name}: wrong SHA-256, check release and line endings")
    return data


def download(info):
    bounds = info.get("range_inclusive")
    headers = {"Accept-Encoding": "identity"}
    if bounds:
        lo, hi = bounds
        headers["Range"] = f"bytes={lo}-{hi}"
    with urlopen(Request(info["url"], headers=headers), timeout=45) as response:
        if bounds and (response.status != 206 or not response.headers.get(
                "Content-Range", "").startswith(f"bytes {lo}-{hi}/")):
            raise ValueError("byte range not returned, aborting before reading body")
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("unexpected response length")
        return checked(data, info, info["url"])


def rows(data, n):
    result = [line.split() for line in data.decode("ascii").splitlines()
              if line.strip() and not line.lstrip().startswith(("#", "%"))]
    if not result or any(len(row) != n for row in result):
        raise ValueError("unexpected column count")
    return result


def build(local):
    output = io.StringIO()
    write = csv.writer(output, lineterminator="\n").writerow
    write(["case", "y_plus", "uzuz_plus", "r_over_R", "wall_distance_over_R",
           "Uz_plus", "stdev_y_plus", "stdev_uzuz_plus",
           "urur", "utut", "urut", "uruz", "utuz"])
    for case, info in json.loads((BASE / "sources.json").read_text()).items():
        if "members" not in info:
            name = info["url"].split("/")[-1]
            data = (checked((local / "rome" / name).read_bytes(), info, name)
                    if local else download(info))
            for row in rows(data, 8):
                write([case, row[0], row[3]] + [""] * 10)
            continue
        # Fixed slices of raw deflate data, NOT arbitrary files named in a ZIP.
        raw = None if local else download(info)
        files = {}
        for name, member in info["members"].items():
            if local:
                data = (local / "yao" / name).read_bytes()
            else:
                i = member["byte_offset_in_range"]
                z = zlib.decompressobj(-15)
                data = z.decompress(raw[i:i + member["deflate_bytes"]], LIMIT)
                if not z.eof or z.unused_data:
                    raise ValueError("incomplete or oversized ZIP member")
            files[name.split("_", 2)[-1]] = checked(data, member, name)
        m = rows(files["MEAN.dat"], 8)
        p = rows(files["RMS.dat"], 9)
        s = rows(files["RMS_stdev.dat"], 9)
        if not len(m) == len(p) == len(s):
            raise ValueError("different grid sizes")
        for u, v, sig in zip(m, p, s):
            # stdev coordinates are less precise and y+ may be scaled differently.
            if (float(u[0]) != float(v[0]) or abs(float(v[0]) - float(sig[0])) > 6e-7):
                raise ValueError("different physical radii")
            write([case, v[2], v[5], v[0], v[1], u[5], sig[2], sig[5],
                   v[3], v[4], v[6], v[7], v[8]])
    return output.getvalue().encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--online", action="store_true")
    source.add_argument("--local", type=Path)
    parser.add_argument("--emit", action="store_true")
    args = parser.parse_args()
    result = build(args.local)
    if args.emit:
        sys.stdout.buffer.write(result)
    elif (BASE / "profiles.csv").read_bytes() != result:
        raise ValueError("profiles.csv mismatch")
    else:
        print("profiles.csv reproduced byte for byte:", hashlib.sha256(result).hexdigest())
