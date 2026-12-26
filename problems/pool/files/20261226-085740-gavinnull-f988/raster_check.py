"""Independent check of selected SMC rasters (Meng et al. 2021, Zenodo 10.5281/zenodo.4922393).

Reads ZIP members by HTTP range requests (no full archive download), verifies CRC via zipfile,
decodes the rasters with numpy/tifffile and prints summary statistics.
Usage: python raster_check.py   (needs numpy, tifffile, requests; ~25 MB of range reads)
"""
import hashlib
import io
import re
import sys
import zipfile

import numpy as np
import requests
import tifffile

BASE = "https://zenodo.org/api/records/4922393/files/{}/content"
NR, NC = 709, 1234


class RangeFile:
    """Minimal seekable read-only file over HTTP range requests, with a small read-ahead cache."""

    def __init__(self, url):
        self.s = requests.Session()
        r = self.s.head(url, allow_redirects=True, timeout=60)
        self.url = r.url
        self.size = int(r.headers["Content-Length"])
        self.pos = 0
        self.cache = (0, b"")

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = [off, self.pos + off, self.size + off][whence]
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0:
            return b""
        c0, cb = self.cache
        if c0 <= self.pos and self.pos + n <= c0 + len(cb):
            data = cb[self.pos - c0:self.pos - c0 + n]
            self.pos += n
            return data
        want = min(max(n, 1 << 16), self.size - self.pos)
        for _ in range(5):
            try:
                r = self.s.get(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + want - 1}"}, timeout=300)
                if r.status_code == 206 and len(r.content) == want:
                    break
            except requests.RequestException:
                pass
        else:
            raise IOError("range read failed")
        self.cache = (self.pos, r.content)
        data = r.content[:n]
        self.pos += n
        return data


def col_groups(a):
    """Mean |a[r,c+1]-a[r,c]| over finite pairs, grouped by left column c mod 10."""
    d = np.abs(a[:, 1:] - a[:, :-1])
    c = np.arange(a.shape[1] - 1)
    return [float(np.nanmean(d[:, c % 10 == g])) for g in range(10)]


def summary(name, a):
    f = np.isfinite(a)
    v = a[f]
    g = col_groups(a)
    ev, od = np.mean(g[0::2]), np.mean(g[1::2])
    g05 = (g[0] + g[5]) / 2
    rest = np.mean([g[k] for k in range(10) if k not in (0, 5)])
    print(f"{name}: shape={a.shape} finite={f.sum()} mean={v.mean():.6f} min={v.min():.6f} "
          f"max={v.max():.6f} n>0.60={(v > 0.6).sum()} n<=0={(v <= 0).sum()}")
    print("   col-diff groups c%10:", [round(x, 5) for x in g])
    print(f"   even/odd={ev / od:.3f} (unrounded)  groups0+5/rest={g05 / rest:.3f}")
    return f


def load(z, member):
    raw = z.read(member)  # zipfile checks CRC-32
    sha = hashlib.sha256(raw).hexdigest()
    return raw, sha


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = {}
    for zname in ["SMC_V3.0.zip", "SMC_V2.0.zip"]:
        rf = RangeFile(BASE.format(zname))
        z = zipfile.ZipFile(rf)
        names = z.namelist()
        monthly = sorted(n for n in names if re.search(r"SM_\d{4}_\d{2}\.(tif|dat)$", n))
        print(f"{zname}: size={rf.size} entries={len(names)} monthly-name entries={len(monthly)} "
              f"first={monthly[0]} last={monthly[-1]}")
        out[zname] = (z, names)

    z3, n3 = out["SMC_V3.0.zip"]
    z2, n2 = out["SMC_V2.0.zip"]
    arrs = {}
    for m in ["SM_V3.0/SM_2012_06.tif", "SM_V3.0/SM_2012_07.tif", "SM_V3.0/SM_2015_07.tif"]:
        raw, sha = load(z3, m)
        with tifffile.TiffFile(io.BytesIO(raw)) as t:
            p = t.pages[0]
            print(f"{m}: bytes={len(raw)} sha256={sha} dtype={p.dtype} compression={p.compression.name} "
                  f"tiled={p.is_tiled} gdal_nodata={'GDAL_NODATA' in p.tags}")
            tp = p.tags.get("ModelTiepointTag")
            ps = p.tags.get("ModelPixelScaleTag")
            print("   tiepoint", tp.value if tp else None, "scale", ps.value if ps else None)
            a = p.asarray().astype(np.float64)
        arrs[m] = a
    f6 = summary("V3 2012-06", arrs["SM_V3.0/SM_2012_06.tif"])
    f7 = summary("V3 2012-07", arrs["SM_V3.0/SM_2012_07.tif"])
    lost = f6 & ~f7
    gained = f7 & ~f6
    fp = np.pad(f6, 1, constant_values=False)
    interior = fp[:-2, 1:-1] & fp[2:, 1:-1] & fp[1:-1, :-2] & fp[1:-1, 2:]
    both = f6 & f7
    a6, a7 = arrs["SM_V3.0/SM_2012_06.tif"], arrs["SM_V3.0/SM_2012_07.tif"]
    print(f"   Jun->Jul 2012: lost={lost.sum()} gained={gained.sum()} lost&June-interior={(lost & interior).sum()}"
          f"  common-mask n={both.sum()} mean Jun={a6[both].mean():.6f} Jul={a7[both].mean():.6f}")
    summary("V3 2015-07", arrs["SM_V3.0/SM_2015_07.tif"])

    hdr = [n for n in n2 if n.endswith("SM_2015_07.hdr")]
    dat = [n for n in n2 if re.search(r"SM_2015_07\.(tif|dat)$", n)]
    print("V2 2015-07 members:", hdr, dat)
    h = z2.read(hdr[0]).decode("ascii", "replace")
    print("   hdr sha256", hashlib.sha256(z2.read(hdr[0])).hexdigest(), "bytes", len(z2.read(hdr[0])))
    print("   hdr:", " | ".join(l.strip() for l in h.splitlines() if l.strip()))
    raw, sha = load(z2, dat[0])
    print(f"   data bytes={len(raw)} sha256={sha} first4={raw[:4].hex()}")
    b = np.frombuffer(raw, "<f4").reshape(NR, NC).astype(np.float64)
    print(f"   zeros={(b == 0).sum()} -999={(b == -999).sum()} pos={(b > 0).sum()} neg={(b < 0).sum()} "
          f"nan={np.isnan(b).sum()} mean(pos)={b[b > 0].mean():.6f}")
    bz = np.where(b > 0, b, np.nan)
    summary("V2 2015-07 (zeros as missing)", bz)
    summary("V2 2015-07 (zeros kept)", b)
    v3 = arrs["SM_V3.0/SM_2015_07.tif"]
    common = np.isfinite(v3) & (b > 0)
    print(f"   V2>0 vs V3 finite 2015-07: n_common={common.sum()} V2-only={((b > 0) & ~np.isfinite(v3)).sum()} "
          f"V3-only={(np.isfinite(v3) & ~(b > 0)).sum()} max|diff| on common={np.abs(v3[common] - b[common]).max():.6f}")
    print(f"   V2 2015-07 cells equal to float32(0.6): {(b == np.float32(0.6)).sum()}; "
          f"V3 2015-07 cells in (0.6,0.7]: {((v3 > 0.6) & (v3 <= 0.7)).sum()}, >0.7: {(v3 > 0.7).sum()}")

if __name__ == "__main__":
    main()
