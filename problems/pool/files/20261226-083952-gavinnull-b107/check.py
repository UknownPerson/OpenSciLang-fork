"""Independent check of legacy-eb1bc260bf81 against Xiu et al. (2022), Front. Energy Res. 10:970051.

Usage: python check.py table2.tsv
table2.tsv columns: No, T(degC), vT(permille), rate(1/s or '-'), sigma_f(MPa), E_f(GPa or '-'), depth
"""
import sys
from itertools import combinations
from math import exp, log, sqrt

import numpy as np
from scipy.optimize import brentq, curve_fit

rows = []
for line in open(sys.argv[1], encoding="utf-8"):
    if not line.strip() or line.startswith("#"):
        continue
    n, t, u, r, s, e, d = line.split()
    rows.append(dict(n=int(n), t=float(t), u=float(u), r=None if r == "-" else float(r),
                     s=float(s), e=None if e == "-" else float(e), d=d))
assert [x["n"] for x in rows] == list(range(1, 43))
full = [x for x in rows if x["r"] is not None and x["e"] is not None]
print("beams:", len(rows), "with rate and modulus:", len(full),
      "missing:", [x["n"] for x in rows if x["r"] is None or x["e"] is None])

# 1. Analytic minimum of sigma_hat/E_hat with published coefficients.
# ln(ratio) = const - A*sqrt(u/1000) - b*u - c*ln r ; d/du = -A/(2*sqrt(1000 u)) - b
def ustar(A, b):  # b < 0 (Eq. 13 coefficient per permille)
    return A**2 / (4000 * b**2)
A, B, C = 4.53, -0.0114, 0.17
print("u* (published coeffs) = %.4f permille" % ustar(A, B))
# numeric cross-check by root finding of the derivative
g = lambda u: -A / (2 * sqrt(1000 * u)) - B
print("u* by brentq          = %.4f" % brentq(g, 20, 80))
# rounding interval of printed coefficients (4.53 -> [4.525,4.535], 1.14e-2 -> [1.135e-2,1.145e-2])
us = [ustar(a, b) for a in (4.525, 4.535) for b in (-0.01135, -0.01145)]
print("u* over coefficient rounding box: %.2f .. %.2f" % (min(us), max(us)))

def ratio_ue(u, r, A=A, a0=2.99, a=33.31, b=B, c=C):  # microstrain
    return 1000 * a0 * exp(-A * sqrt(u / 1000)) / (a * exp(b * u) * r**c)

r0 = 1e-5
u0 = ustar(A, B)
print("ratio at u*, r=1e-5: %.2f ue; at 31.56: %.2f ue (+%.3f%%); at 25.25: %.2f; at 95: %.2f" % (
    ratio_ue(u0, r0), ratio_ue(31.56, r0), 100 * (ratio_ue(31.56, r0) / ratio_ue(u0, r0) - 1),
    ratio_ue(25.25, r0), ratio_ue(95, r0)))

# 2. Refit Eq. 10 and Eq. 13 from Table 2 (data version check)
u_all = np.array([x["u"] for x in rows]); s_all = np.array([x["s"] for x in rows])
f10 = lambda q, a0, A: a0 * np.exp(-A * q)
p10, _ = curve_fit(f10, np.sqrt(u_all / 1000), s_all, p0=(3, 4.5))
lin10 = np.polyfit(np.sqrt(u_all / 1000), np.log(s_all), 1)
def r2(y, yh): return 1 - np.sum((y - yh)**2) / np.sum((y - np.mean(y))**2)
print("Eq10 refit (42 beams) NLS: a0=%.3f A=%.3f R2=%.3f | log-linear: a0=%.3f A=%.3f" % (
    p10[0], p10[1], r2(s_all, f10(np.sqrt(u_all / 1000), *p10)), exp(lin10[1]), -lin10[0]))
u_f = np.array([x["u"] for x in full]); r_f = np.array([x["r"] for x in full])
e_f = np.array([x["e"] for x in full]); s_f = np.array([x["s"] for x in full])
f13 = lambda X, a, b, c: a * np.exp(b * X[0]) * X[1]**c
p13, _ = curve_fit(f13, (u_f, r_f), e_f, p0=(33, -0.011, 0.17), maxfev=20000)
M = np.column_stack([np.ones_like(u_f), u_f, np.log(r_f)])
l13 = np.linalg.lstsq(M, np.log(e_f), rcond=None)[0]
print("Eq13 refit (36 beams) NLS: a=%.2f b=%.5f c=%.3f R2=%.3f | log-linear: a=%.2f b=%.5f c=%.3f" % (
    p13[0], p13[1], p13[2], r2(e_f, f13((u_f, r_f), *p13)), exp(l13[0]), l13[1], l13[2]))
print("published Eq13 R2 on table: %.3f" % r2(e_f, f13((u_f, r_f), 33.31, -0.0114, 0.17)))
print("u* from NLS refits: %.2f ; from log-linear refits: %.2f" % (ustar(p10[1], p13[1]), ustar(-lin10[0], l13[1])))
p10b, _ = curve_fit(f10, np.sqrt(u_f / 1000), s_f, p0=(3, 4.5))
print("Eq10 refit on the same 36 beams: A=%.3f -> u* with NLS Eq13: %.2f" % (p10b[1], ustar(p10b[1], p13[1])))

# 3. Bootstrap over beams (pairs) of u* from NLS refits
rng = np.random.default_rng(20221226)
boot = []
for _ in range(2000):
    i = rng.integers(0, 42, 42); j = rng.integers(0, 36, 36)
    try:
        pa, _ = curve_fit(f10, np.sqrt(u_all[i] / 1000), s_all[i], p0=(3, 4.5), maxfev=5000)
        pb, _ = curve_fit(f13, (u_f[j], r_f[j]), e_f[j], p0=(33, -0.011, 0.17), maxfev=20000)
    except RuntimeError:
        continue
    boot.append(ustar(pa[1], pb[1]) if pb[1] < 0 else np.inf)
boot = np.array(boot)
fin = boot[np.isfinite(boot)]
print("bootstrap n=%d, b>=0 (no interior min) in %d; u* percentiles 2.5/50/97.5: %.1f / %.1f / %.1f; share inside 30-95: %.2f" % (
    len(boot), np.sum(~np.isfinite(boot)), *np.percentile(boot, [2.5, 50, 97.5]),
    np.mean((boot > 30) & (boot < 95))))

# 4. Per-beam ratios folded to r0 with exponent 0.17 (reproduces the record's descriptive numbers)
pts = sorted((x["u"], x["n"], (x["t"], x["d"]), x["r"], 1000 * x["s"] / x["e"] * (x["r"] / r0)**0.17) for x in full)
left = [p for p in pts if p[0] < u0]; right = [p for p in pts if p[0] > u0]
print("left beams:", [(p[1], round(p[4], 2)) for p in left], "right count:", len(right))
print("left range %.2f..%.2f ue" % (min(p[4] for p in left), max(p[4] for p in left)))
def score(side, sign, cap=None):
    ok = tot = 0
    for p, q in combinations(side, 2):
        if p[2] != q[2] or p[0] == q[0] or (cap and max(p[3], q[3]) > cap * min(p[3], q[3])):
            continue
        tot += 1; ok += sign * (q[4] - p[4]) > 0
    return ok, tot
for cap in (None, 2):
    print("cap", cap, "left(desc)", score(left, -1, cap), "right(asc)", score(right, 1, cap))
# Spearman correlation of folded per-beam ratio with porosity on each side
from scipy.stats import spearmanr
for name, side in (("left", left), ("right", right), ("all", pts)):
    rho, p = spearmanr([q[0] for q in side], [q[4] for q in side])
    print("Spearman %s: rho=%.3f p=%.3f n=%d" % (name, rho, p, len(side)))
