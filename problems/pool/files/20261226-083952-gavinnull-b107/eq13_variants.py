"""Try fitting conventions for Eq. 13 of Xiu et al. (2022). Usage: python eq13_variants.py table2.tsv"""
import sys
import numpy as np
from scipy.optimize import curve_fit
R = []
for l in open(sys.argv[1], encoding="utf-8"):
    if l.startswith("#"): continue
    n, t, u, r, s, e, d = l.split()
    if r != "-": R.append((int(n), float(u), float(r), float(e)))
n = np.array([x[0] for x in R]); u = np.array([x[1] for x in R]); r = np.array([x[2] for x in R]); E = np.array([x[3] for x in R])
f = lambda X, a, b, c: a * np.exp(b * X[0]) * X[1]**c
def r2(y, yh): return 1 - np.sum((y - yh)**2) / np.sum((y - y.mean())**2)
def report(name, m, sigma=None):
    p, _ = curve_fit(f, (u[m], r[m]), E[m], p0=(33, -0.011, 0.17), sigma=None if sigma is None else sigma[m], maxfev=20000)
    q = np.linalg.lstsq(np.column_stack([np.ones(m.sum()), u[m], np.log(r[m])]), np.log(E[m]), rcond=None)[0]
    lhat = q[0] + q[1] * u[m] + q[2] * np.log(r[m])
    print("%-28s n=%2d NLS a=%6.2f b=%.5f c=%.3f R2=%.3f | loglin a=%6.2f b=%.5f c=%.3f R2(log)=%.3f R2(lin)=%.3f | published R2=%.3f" % (
        name, m.sum(), *p, r2(E[m], f((u[m], r[m]), *p)), np.exp(q[0]), q[1], q[2],
        r2(np.log(E[m]), lhat), r2(E[m], np.exp(lhat)), r2(E[m], f((u[m], r[m]), 33.31, -0.0114, 0.17))))
    print("%-28s u* with A=4.53: NLS b -> %.1f, loglin b -> %.1f permille" % ("", 4.53**2 / (4000 * p[1]**2), 4.53**2 / (4000 * q[1]**2)))
allm = np.ones(len(n), bool)
report("all 36", allm)
report("drop E<0.5 GPa (8,31,33,38)", E >= 0.5)
report("drop vT>90 (32,38)", u < 90)
