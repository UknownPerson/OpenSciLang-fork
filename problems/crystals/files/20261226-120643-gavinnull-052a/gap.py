"""Exact centre share of the five original configurations of record 9aae, and the
d = 0.9031 threshold question.  Reads the JSON only as data.
Points: free integer coords / den, plus fixed b*z (b = q[0]/q[1], z in Z^3, even sum,
fixed_r_gt < |b z| <= fixed_r_le).  S = sum V(|x|), V = r^-12 - 2 r^-6, exact Fractions.
Spacing: float64 brute force over all pairs, exact test of pairs with d^2 < dmin_float^2 + 1e-6.
usage: python gap.py cfg.json [cfg.json ...]
"""
import sys, json
from fractions import Fraction as F
import numpy as np

def load(path):
    c = json.load(open(path, encoding="utf-8"))
    den = c["den"]; b = F(c["q"][0], c["q"][1])
    lo2, hi2 = F(str(c["fixed_r_gt"])) ** 2, F(str(c["fixed_r_le"])) ** 2
    pts = [tuple(F(v, den) for v in p) for p in c["free"]]
    nfree = len(pts)
    R = int(float(c["fixed_r_le"]) / float(b)) + 2
    zs = []
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 1):
                if (x + y + z) % 2 == 0:
                    r2 = b * b * (x * x + y * y + z * z)
                    if lo2 < r2 <= hi2:
                        zs.append((x, y, z))
    pts += [tuple(b * t for t in z) for z in zs]
    return c, b, pts, nfree

def S_of(pts):
    g = {}
    for p in pts:
        r2 = p[0] ** 2 + p[1] ** 2 + p[2] ** 2
        g[r2] = g.get(r2, 0) + 1
    return sum(n * (r2 ** -6 - 2 * r2 ** -3) for r2, n in g.items()), min(g)

def min_spacing(pts):
    X = np.array([[float(v) for v in p] for p in pts] + [[0.0, 0.0, 0.0]])
    allp = pts + [(F(0), F(0), F(0))]
    n = len(X); best = np.inf; cand = []
    for i0 in range(0, n, 200):
        d2 = ((X[i0:i0 + 200, None, :] - X[None, :, :]) ** 2).sum(-1)
        d2[np.arange(d2.shape[0]), np.arange(i0, i0 + d2.shape[0])] = np.inf
        best = min(best, d2.min())
        ii, jj = np.nonzero(d2 < 1.0)  # keep a generous pool, filtered below
        cand += [(i + i0, j) for i, j in zip(ii, jj) if i + i0 < j]
    thr = best + 1e-6
    ex = min(sum((allp[i][k] - allp[j][k]) ** 2 for k in range(3)) for i, j in cand
             if ((X[i] - X[j]) ** 2).sum() < thr) if cand else None
    return best, ex

if __name__ == "__main__":
    for path in sys.argv[1:]:
        c, b, pts, nfree = load(path)
        S, rmin2 = S_of(pts)
        best, ex = min_spacing(pts)
        d = F(c["d"])
        print(f"{path.split('/')[-1]}: d={c['d']} neighbours={len(pts)} (free {nfree}) "
              f"S~{float(S):.12f} S/2~{float(S/2):.12f}  min r_centre^2~{float(rmin2):.6f}")
        print(f"   exact min pair d^2 = {float(ex) if ex is not None else None:.12f}  ratio to d = "
              f"{(float(ex) ** 0.5 / float(d)) if ex is not None else None:.9f}  feasible for d: {ex is not None and ex >= d * d}")
        if c["d"] == "0.9031":
            thr = F(-99877, 10000)
            print("   S/2 < -9.9877 ?", S / 2 < thr)
            shell = sorted(z for z in ((x, y, w) for x in range(-19, 20) for y in range(-19, 20) for w in range(-19, 20))
                           if (sum(z) % 2 == 0 and sum(t * t for t in z) == 360))
            s = 360 * b * b
            print(f"   shell |z|^2=360: {len(shell)} points, r={float(s) ** 0.5:.6f}, s={s}")
            # nearest even shell above 13 and all lattice points: same lattice -> spacing >= b*sqrt2
            print("   b*sqrt(2) =", float(b) * 2 ** 0.5, ">= d:", 2 * b * b >= d * d)
            for n in (65, 66):
                add = [tuple(b * t for t in z) for z in shell[:n]]
                S2, _ = S_of(pts + add)
                print(f"   +{n} points: S/2~{float(S2/2):.15f}  < -9.9877: {S2/2 < thr}")
