"""Brownian motion (fBm, Hurst=0.5), 100 paths of 14301 points (as in the archived fbm_curve_shannonjensen.py,
steps=14300), d=5 ordinal patterns at lag r. Population pattern probabilities are lag-invariant for BM, so any
mean shift between r values is a finite-sample effect. Usage: python -P bm_lag.py
"""
import math

import numpy as np

D, M = 5, 120
rng = np.random.default_rng(20261226)


def hc(x, r):
    n_p = len(x) - (D - 1) * r
    w = np.stack([x[k * r:k * r + n_p] for k in range(D)], axis=1)
    ranks = np.argsort(np.argsort(w, axis=1), axis=1)
    code = (ranks * (D ** np.arange(D - 1, -1, -1))).sum(axis=1)
    _, c = np.unique(code, return_counts=True)
    p = np.zeros(M)
    p[:len(c)] = c / c.sum()
    nz = p[p > 0]
    s = -(nz * np.log2(nz)).sum()
    h = s / math.log2(M)
    pe = np.full(M, 1.0 / M)
    mid = (p + pe) / 2
    js = -(mid * np.log2(mid)).sum() - s / 2 - math.log2(M) / 2
    q0 = -0.5 * ((M + 1) / M * math.log2(M + 1) - 2 * math.log2(2 * M) + math.log2(M))
    return h, js / q0 * h


res = {r: [] for r in (1, 20, 300)}
for _ in range(100):
    x = np.concatenate([[0.0], np.cumsum(rng.standard_normal(14300))])
    for r in res:
        res[r].append(hc(x, r))
for r, v in res.items():
    a = np.array(v)
    print(f"r={r:3d}: mean H={a[:, 0].mean():.4f} (sd {a[:, 0].std(ddof=1):.4f}), "
          f"mean C_js={a[:, 1].mean():.4f} (sd {a[:, 1].std(ddof=1):.4f})")
print("archived fbm_curve100_shannonjensen{20,300}.txt at Hurst 0.5: r=20 H=0.9128 C=0.1240; r=300 H=0.8734 C=0.1796")
