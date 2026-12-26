"""Independent recomputation of Table 1 (HVG lambda) of Koikkalainen et al. (2025, NPG 32, 309-327)
from the WIND MFI CSVs in Zenodo record 15688614 (NPG_Paper_v2.zip). Author code is not imported or run.

Usage: python -P hvg_lambda.py <path-to-NPG_Paper/solarwind_data>
"""
import csv
import math
import os
import random
import statistics
import sys

import numpy as np

COLS = {"B": "B__nT_(3sec)", "Bx": "BX_(GSE)_(@_x-component_)_nT_(3sec)",
        "By": "BY_(GSE)_(@_y-component_)_nT_(3sec)", "Bz": "BZ_(GSE)_(@_z-component_)_nT_(3sec)"}
SERIES = [("fast1", "fast/fast1/WI_H0_MFI_202381.csv"), ("fast2", "fast/fast2/WI_H0_MFI_169281.csv"),
          ("fast3", "fast/fast3/WI_H0_MFI_169836.csv"), ("slow1", "slow/slow1/WI_H0_MFI_163551.csv"),
          ("slow2", "slow/slow2/WI_H0_MFI_166070.csv"), ("slow3", "slow/slow3/WI_H0_MFI_166897.csv"),
          ("sheath1", "sheath/sheath1/WI_H0_MFI_171155.csv"), ("sheath2", "sheath/sheath2/WI_H0_MFI_172112.csv"),
          ("sheath3", "sheath/sheath3/WI_H0_MFI_185674.csv"), ("MC1", "mc/mc1/WI_H0_MFI_69501.csv"),
          ("MC2", "mc/mc2/WI_H0_MFI_67301.csv"), ("MC3", "mc/mc3/WI_H0_MFI_65025.csv")]
# Table 1, p. 316 (lambda, SD), transcribed from the Version of Record PDF
TABLE1 = {
    "B": [(.433, .008), (.444, .01), (.435, .015), (.485, .009), (.498, .009), (.446, .009),
          (.48, .012), (.479, .009), (.477, .009), (.617, .024), (.525, .014), (.5, .018)],
    "Bx": [(.477, .005), (.517, .014), (.486, .008), (.486, .004), (.505, .008), (.486, .007),
           (.467, .015), (.489, .01), (.469, .02), (.465, .013), (.477, .012), (.508, .012)],
    "By": [(.474, .009), (.479, .008), (.475, .005), (.478, .009), (.481, .005), (.464, .01),
           (.479, .013), (.469, .011), (.47, .008), (.479, .011), (.484, .014), (.476, .005)],
    "Bz": [(.486, .006), (.492, .008), (.487, .009), (.479, .005), (.473, .009), (.484, .01),
           (.47, .01), (.506, .009), (.465, .007), (.44, .014), (.466, .017), (.507, .018)],
}


def hvg_degrees(x, strict):
    """Stack algorithm. strict=True: Eq. (1), intermediates < min(xa, xb).
    strict=False: intermediates <= min(xa, xb) (the rule written in HVG_fortran.f90)."""
    n = len(x)
    deg = [0] * n
    st = []
    for j in range(n):
        xj = x[j]
        while st and x[st[-1]] < xj:
            i = st.pop()
            deg[i] += 1
            deg[j] += 1
        if strict:
            if st:
                i = st[-1]
                deg[i] += 1
                deg[j] += 1
                if x[i] == xj:
                    st.pop()
        else:
            m = len(st) - 1
            while m >= 0 and x[st[m]] == xj:
                deg[st[m]] += 1
                deg[j] += 1
                m -= 1
            if m >= 0:
                deg[st[m]] += 1
                deg[j] += 1
        st.append(j)
    return deg


def hvg_brute(x, strict):
    n = len(x)
    deg = [0] * n
    for i in range(n - 1):
        for j in range(i + 1, n):
            lo = min(x[i], x[j])
            mid = x[i + 1:j]
            ok = all(v < lo for v in mid) if strict else all(v <= lo for v in mid)
            if ok:
                deg[i] += 1
                deg[j] += 1
    return deg


def ols(xs, ys):
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    m = len(xs)
    sxx = ((xs - xs.mean()) ** 2).sum()
    b = ((xs - xs.mean()) * (ys - ys.mean())).sum() / sxx
    a = ys.mean() - b * xs.mean()
    sse = ((ys - a - b * xs) ** 2).sum()
    return -b, math.sqrt(sse / (m - 2) / sxx)


def load(path, col):
    out = []
    with open(path, newline="") as fh:
        rows = (r for r in fh if not r.startswith("#"))
        rd = csv.DictReader(rows)
        for r in rd:
            v = float(r[COLS[col]])
            if abs(v) <= 1e10:
                out.append(v)
    return out


def main(root):
    # control: stack algorithm == brute force, with and without ties
    rng = random.Random(1)
    n_tied = 0
    for _ in range(300):
        n = rng.randint(2, 40)
        x = [rng.randint(0, 6) for _ in range(n)] if rng.random() < 0.5 else [rng.random() for _ in range(n)]
        n_tied += len(set(x)) < len(x)
        for s in (True, False):
            assert hvg_degrees(x, s) == hvg_brute(x, s)
    print(f"control: stack HVG == brute force (300 random series, {n_tied} with ties): OK")
    # control: iid uniform noise, strict HVG, lambda should be near ln(3/2)
    xr = [rng.random() for _ in range(200000)]
    c = np.bincount(hvg_degrees(xr, True))
    lam_iid, se_iid = ols(range(4, 14), np.log(c[4:14]))
    print(f"control: iid noise N=200000, k=4..13: lambda={lam_iid:.4f}+-{se_iid:.4f} (ln1.5={math.log(1.5):.4f})")

    xs_lin = np.linspace(4, 14, 10)
    k413 = np.arange(4, 14)
    n_rep = n_rep_sd = 0
    ratios = []
    extra_edges = extra64 = 0
    d_over_t = []
    print("\nseries comp | Table1 | A: <=,f32,[4:14] vs linspace | B: <=, k=4..13 | C: strict, k=4..13 | D: strict, k=4..14 | N | n(4..14) <=")
    for col in ("B", "Bx", "By", "Bz"):
        for (name, rel), (pl, ps) in zip(SERIES, TABLE1[col]):
            v = load(os.path.join(root, rel), col)
            v32 = [float(t) for t in np.asarray(v, dtype=np.float32)]
            d_ns = hvg_degrees(v32, False)
            d_st = hvg_degrees(v, True)
            extra_edges += (sum(d_ns) - sum(d_st)) // 2
            extra64 += (sum(hvg_degrees(v, False)) - sum(d_st)) // 2
            c_ns = np.bincount(d_ns, minlength=16)
            c_st = np.bincount(d_st, minlength=16)
            y_ns = c_ns[4:14].astype(float)
            ylog = np.where(y_ns > 0, np.log(np.where(y_ns > 0, y_ns, 1)), 0.0)  # zero bins kept as 0, as in L_fitting.py
            la, sa = ols(xs_lin, ylog)
            lb, sb = ols(k413, ylog)
            ratios.append(la / lb)
            y_st = c_st[4:14].astype(float)
            lc, sc = ols(k413, np.log(y_st))
            kk = np.arange(4, 15)
            msk = c_st[4:15] > 0
            ld, sd = ols(kk[msk], np.log(c_st[4:15][msk]))
            d_over_t.append(ld / pl)
            ok = round(la, 3) == round(pl, 3)
            oks = round(sa, 3) == round(ps, 3)
            n_rep += ok
            n_rep_sd += oks
            print(f"{name:7s} {col:2s} | {pl:.3f}+-{ps:.3f} | {la:.4f}+-{sa:.4f} {'=' if ok else 'X'}{'=' if oks else 'X'} | "
                  f"{lb:.4f}+-{sb:.4f} | {lc:.4f}+-{sc:.4f} | {ld:.4f}+-{sd:.4f} | {len(v)} | {[int(t) for t in c_ns[4:15]]}")
    print(f"\nlambda reproduced (3 dp): {n_rep}/48; SD reproduced (3 dp): {n_rep_sd}/48")
    print(f"A/B ratio: min={min(ratios):.12f} max={max(ratios):.12f}")
    print(f"edges added by '<=' (float32) relative to strict '<' (float64), all 48 series: {extra_edges}; "
          f"'<=' on float64: {extra64}")
    print(f"D/Table1 (strict, k=4..14): min {min(d_over_t):.4f} median {statistics.median(d_over_t):.4f} max {max(d_over_t):.4f}")
    allB = [t[0] for col in TABLE1 for t in TABLE1[col]]
    print(f"Table 1 lambda range [{min(allB):.3f}, {max(allB):.3f}] -> x10/9 [{min(allB)*10/9:.3f}, {max(allB)*10/9:.3f}]")


if __name__ == "__main__":
    main(sys.argv[1])
