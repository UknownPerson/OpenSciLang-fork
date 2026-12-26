"""Exact check of a finite configuration Q (integer coordinates in units 1/den).

Checks with integer arithmetic  |x|^2 >= d^2  and  |x - y|^2 >= d^2  for all x != y in Q.
Pairs are first screened in floating point with a k-d tree at radius 1.001 d (coordinates are
integers below 2^53, so a pair closer than d is never missed); every screened pair is then
checked exactly.  E0 = sum_{x in Q} V(|x|), V = r^-12 - 2 r^-6, is a rational number (|x|^2 is
rational); each term is rounded down and up to a multiple of 2^-200, so E0 lies in the printed
interval.  If the spacing holds, L(d) <= E0, where
L(d) = inf { sum_{x in Q} V(|x|) : Q finite, |x| >= d, |x - y| >= d }.

Usage: python check_cfg.py CFG.json [--d D]   (--d overrides d; used for the negative control)
"""
import json
import sys
from fractions import Fraction

import numpy as np
from scipy.spatial import cKDTree

K = 200
TWO_E_HCP = Fraction(-17222140918, 10 ** 9)   # 2 x (-8.611070459), crystal-baseline (numerical)


def dec(x, k=9, up=False):
    """Exact x rounded down (or up) to k decimals, as a string."""
    m = x * 10 ** k
    n = -((-m.numerator) // m.denominator) if up else m.numerator // m.denominator
    return f"{'-' if n < 0 else ''}{abs(n) // 10 ** k}.{abs(n) % 10 ** k:0{k}d}"


def main():
    cfg = json.load(open(sys.argv[1]))
    d = Fraction(sys.argv[sys.argv.index("--d") + 1]) if "--d" in sys.argv else Fraction(cfg["d"])
    L = cfg["den"]
    pts = [tuple(p) for p in cfg["points"]]
    assert len(set(pts)) == len(pts)
    d2 = d * d * L * L                                   # compare with integer squared distances
    assert max(abs(c) for p in pts for c in p) < 2 ** 50
    min_c = min(p[0] ** 2 + p[1] ** 2 + p[2] ** 2 for p in pts)
    A = np.array(pts, dtype=float)
    cand = cKDTree(A).query_pairs(float(d) * L * 1.001)
    min_p = None
    for i, j in cand:
        x, y = pts[i], pts[j]
        s = (x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 + (x[2] - y[2]) ** 2
        if min_p is None or s < min_p:
            min_p = s
    ok = min_c >= d2 and (min_p is None or min_p >= d2)
    a, b = (2 ** K) * L ** 12, (2 ** K) * 2 * L ** 6
    lo = hi = 0
    for p in pts:
        S = p[0] ** 2 + p[1] ** 2 + p[2] ** 2
        lo += a // S ** 6 + (-b) // S ** 3              # floor(a/S^6) + floor(-b/S^3)
        hi += -((-a) // S ** 6) - b // S ** 3            # ceil(a/S^6) + ceil(-b/S^3)
    lo, hi = Fraction(lo, 2 ** K), Fraction(hi, 2 ** K)
    rmax = max(p[0] ** 2 + p[1] ** 2 + p[2] ** 2 for p in pts) ** 0.5 / L
    print(f"{sys.argv[1]}: d = {d}, |Q| = {len(pts)}, max |x| = {rmax:.4f}, screened pairs {len(cand)}")
    print(f"  min |x|/d = {(Fraction(min_c) / d2) ** 0.5:.9f}, "
          f"min pair distance/d = {(Fraction(min_p) / d2) ** 0.5:.9f}, spacing ok: {ok}")
    if ok:
        print(f"  E0 in [{dec(lo)}, {dec(hi, up=True)}]  =>  L(d) <= {dec(hi, up=True)}, "
              f"L(d)/2 <= {dec(hi / 2, up=True)};  below 2 x (-8.611070459): {hi < TWO_E_HCP}")
    else:
        print(f"  E0 in [{dec(lo)}, {dec(hi, up=True)}]  (spacing fails: no bound on L(d))")


if __name__ == "__main__":
    main()
