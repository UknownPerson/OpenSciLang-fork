#!/usr/bin/env python3
"""Solve the a = 2 LP of lp2.py with a safety margin and write the result in the format of crystal.py bound.
The Laguerre coefficients (floats) are converted to monomial coefficients with exact fractions, so the file
describes exactly the polynomial found; crystal.py then decides whether it is a valid bound.
Usage: make_primal.py d s marginA out.json [lam_floor]   (record: make_primal.py 26 1.5 1e-5 primal-d26.json 1e-5)"""
import json, sys
from fractions import Fraction as Fr
from math import comb, factorial
import lp2

d, s, margin, out = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
assert lp2.ALPHA == 0
import numpy as np
r = lp2.solve(2, d, s, margin=0.0, marginA=margin, refine=2)
c = np.array(r["coef"])
# H(r) <= V(s r) holds only up to the LP accuracy.  Multiply p by lam >= 1: where V(s r) < 0 this needs
# (lam - 1)|V| >= lam (H - V); lam is chosen from the largest relative violation on a fine grid.
rf = np.unique(np.concatenate([np.linspace(0.3 / s, 4, 400000), np.geomspace(4, 5000, 100000)]))
Hr, Vr = lp2.h_matrix(rf, d, 3) @ c, lp2.V(s * rf)
neg = Vr < 0
rel = max(0.0, float(((Hr - Vr)[neg] / -Vr[neg]).max()))
lam = 1 + 2 * rel + float(sys.argv[5] if len(sys.argv) > 5 else 1e-7)
print(f"LP (A margin {margin}): bound {r['bound']:.6f}; largest relative violation of (B) {rel:.2e}; lam = {lam:.7f}; "
      f"check H <= V where V > 0: {bool((lam * Hr[~neg] <= Vr[~neg]).all())}")
r["coef"] = list(lam * c)
mono = [Fr(0)] * (d + 1)
for n, c in enumerate(r["coef"]):  # normalised L_n^{(0)} = L_n^{(0)}, sum_m C(n, m) (-k)^m / m!
    c = Fr(c)
    for m in range(n + 1):
        mono[m] += c * comb(n, m) * Fr((-1) ** m, factorial(m))
sf = Fr(str(s))
json.dump({"comment": f"two-point LP, degree {d}, s = {s}, margin {margin}; floating-point LP, exact conversion",
           "s": str(sf), "p": [str(x) for x in mono]}, open(out, "w"), indent=0)
print("written", out, "H(0)/2 =", float(sum(c * factorial(n + 4) for n, c in enumerate(mono)) / 2))
