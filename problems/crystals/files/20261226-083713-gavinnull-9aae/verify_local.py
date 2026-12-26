"""Exact check of a configuration written by local_search.py (my own checker).

The configuration is Q = free points (integers / den) together with the fixed FCC points
q*(i,j,k), i+j+k even, RF < |p| <= RM.  All coordinates are rational, so every squared
distance is an exact rational number.  The script checks with integer arithmetic
  |x|^2 >= d^2 for x in Q   and   |x - y|^2 >= d^2 for x != y in Q,
and encloses E0 = sum_{x in Q} V(|x|), V = r^-12 - 2 r^-6, by rounding every term
down and up to a multiple of 2^-200.  Since Q is a finite admissible set,
  L(d) := inf { sum_{x in Q} V(|x|) : Q admissible }  <=  E0  <=  printed upper value.

Usage: python verify_local.py CFG.json [CFG.json ...]
"""
import json
import sys
from fractions import Fraction

K = 200
TWO_E_HCP = Fraction(-17222140918, 10 ** 9)    # 2 x (-8.611070459), numerical HCP value


def dn(x, k=9):
    """x rounded down to k decimals (exact), as a string."""
    m = (x * 10 ** k).numerator // (x * 10 ** k).denominator
    return f"{'-' if m < 0 else ''}{abs(m) // 10 ** k}.{abs(m) % 10 ** k:0{k}d}"


def up(x, k=9):
    """x rounded up to k decimals (exact), as a string."""
    s = dn(-x, k)
    return s[1:] if s.startswith("-") else "-" + s


def check(path):
    cfg = json.load(open(path))
    d = Fraction(cfg["d"])
    den = cfg["den"]
    q = Fraction(*cfg["q"])
    RF, RM = Fraction(str(cfg["fixed_r_gt"])), Fraction(str(cfg["fixed_r_le"]))
    L = den * q.denominator                     # common unit 1/L: all coordinates integers
    qn = q.numerator * den
    free = [tuple(c * q.denominator for c in p) for p in cfg["free"]]
    n = int(RM / q) + 1
    fixed = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                if (i + j + k) % 2 == 0:
                    n2 = i * i + j * j + k * k
                    if RF ** 2 < q * q * n2 <= RM ** 2:
                        fixed.append((i * qn, j * qn, k * qn))
    pts = free + fixed                          # every pair involving a free point is checked below
    d2L = d * d * L * L                         # compare integer squared distances with d^2 L^2
    assert 2 * q * q >= d * d                   # fixed-fixed: distinct FCC points, distance >= q sqrt2
    min_c = min(sum(c * c for c in p) for p in pts)
    min_p = None
    for a, x in enumerate(free):
        for y in pts[a + 1:]:
            s = (x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 + (x[2] - y[2]) ** 2
            if min_p is None or s < min_p:
                min_p = s
    ok = min_c >= d2L and min_p >= d2L
    A, B = (2 ** K) * L ** 12, (2 ** K) * 2 * L ** 6
    lo = hi = 0
    for p in pts:
        S = p[0] ** 2 + p[1] ** 2 + p[2] ** 2
        lo += A // S ** 6 - (-((-B) // S ** 3))
        hi += -((-A) // S ** 6) - B // S ** 3
    lo, hi = Fraction(lo, 2 ** K), Fraction(hi, 2 ** K)
    n_close = sum(1 for p in pts if sum(c * c for c in p) < Fraction(13, 10) ** 2 * L * L)
    print(f"{path}: d = {cfg['d']}, |Q| = {len(pts)} ({len(free)} free), points with |x| < 1.3: {n_close}")
    print(f"  min |x| / d = {float(Fraction(min_c) / d2L) ** 0.5:.9f}, "
          f"min pair distance / d = {float(Fraction(min_p) / d2L) ** 0.5:.9f}, spacing ok: {ok}")
    # endpoints rounded outward with exact arithmetic
    if ok:
        print(f"  E0 in [{dn(lo)}, {up(hi)}]   =>  L(d) <= {up(hi)}, "
              f"L(d)/2 <= {up(hi / 2)};  below 2 e_HCP (numerical): {hi < TWO_E_HCP}")
    else:
        print(f"  E0 in [{dn(lo)}, {up(hi)}]   (spacing fails: no bound on L(d))")
    return ok, hi


if __name__ == "__main__":
    res = [check(f) for f in sys.argv[1:]]
    print("all spacing checks passed:", all(r[0] for r in res))
