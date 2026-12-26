"""Seasonal control for the V3 June->July 2012 change: same statistics for other years.
Uses RangeFile/load from raster_check.py.  Usage: python -u seasonal_check.py [years...]"""
import io
import sys
import zipfile

import numpy as np
import tifffile

from raster_check import BASE, RangeFile, load


def main():
    years = [int(y) for y in sys.argv[1:]] or [2003, 2010, 2012, 2013, 2015, 2017]
    z3 = zipfile.ZipFile(RangeFile(BASE.format("SMC_V3.0.zip")))
    for y in years:
        a = {}
        for mo in ("06", "07"):
            raw, _ = load(z3, f"SM_V3.0/SM_{y}_{mo}.tif")
            with tifffile.TiffFile(io.BytesIO(raw)) as t:
                a[mo] = t.pages[0].asarray().astype(np.float64)
        fa, fb = np.isfinite(a["06"]), np.isfinite(a["07"])
        cm = fa & fb
        sj, sl = a["06"][fa].mean(), a["07"][fb].mean()
        cj, cl = a["06"][cm].mean(), a["07"][cm].mean()
        print(f"V3 {y} Jun->Jul: finite {fa.sum()} -> {fb.sum()} (lost {(fa & ~fb).sum()}, gained {(fb & ~fa).sum()}); "
              f"separate-mask means {sj:.6f} -> {sl:.6f} ({100 * (sl / sj - 1):+.2f}%); "
              f"common-mask {cj:.6f} -> {cl:.6f} ({100 * (cl / cj - 1):+.2f}%); "
              f"n>0.60 {(a['06'][fa] > 0.6).sum()} -> {(a['07'][fb] > 0.6).sum()}", flush=True)


if __name__ == "__main__":
    main()
