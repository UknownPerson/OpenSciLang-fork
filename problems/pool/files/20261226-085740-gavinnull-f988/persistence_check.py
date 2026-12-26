"""Track the V3 cells that were finite in June 2012 but missing in July 2012 through other months.
Uses RangeFile/load from raster_check.py.  Usage: python -u persistence_check.py [YYYY_MM ...]"""
import io
import sys
import zipfile

import numpy as np
import tifffile

from raster_check import BASE, RangeFile, load


def finite(z3, ym):
    raw, _ = load(z3, f"SM_V3.0/SM_{ym}.tif")
    with tifffile.TiffFile(io.BytesIO(raw)) as t:
        return np.isfinite(t.pages[0].asarray())


def main():
    months = sys.argv[1:] or ["2010_06", "2011_06", "2011_09", "2011_10", "2012_01", "2012_08",
                              "2012_12", "2013_06", "2014_01", "2015_07", "2016_06", "2017_07", "2018_12"]
    z3 = zipfile.ZipFile(RangeFile(BASE.format("SMC_V3.0.zip")))
    jun, jul = finite(z3, "2012_06"), finite(z3, "2012_07")
    lost = jun & ~jul
    print(f"lost set (finite 2012-06, missing 2012-07): {lost.sum()}", flush=True)
    for ym in months:
        f = finite(z3, ym)
        print(f"V3 {ym}: finite {f.sum()}; of lost set finite {(f & lost).sum()}, missing {(~f & lost).sum()}; "
              f"finite outside lost set and outside 2012-07 mask {(f & ~lost & ~jul).sum()}", flush=True)


if __name__ == "__main__":
    main()
