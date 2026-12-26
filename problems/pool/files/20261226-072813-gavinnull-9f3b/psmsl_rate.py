import sys
import numpy as np

for path in sys.argv[1:]:
    t, h = [], []
    for line in open(path):
        p = line.split(";")
        tt, hh = float(p[0]), int(p[1])
        if hh == -99999 or not (1900 <= tt < 2016):
            continue
        t.append(tt); h.append(hh)
    t, h = np.array(t), np.array(h, float)
    yi = np.floor(t)
    for lab, x in [("frac-year", t), ("int-year", yi)]:
        b = np.polyfit(x, h, 1)[0]
        print(f"{path.split(chr(92))[-1]}: n={len(t)} {t.min():.2f}-{t.max():.2f} {lab} slope={b:.3f} mm/yr")
    for a, z in [(1915.5, 2016)]:
        m = (t >= a) & (t < z)
        print(f"   1915.5-2015 frac slope={np.polyfit(t[m], h[m], 1)[0]:.3f}")
