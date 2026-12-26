"""Independent checks of Tam et al. (2026, ACP 26, 4289-4311), standard library only.

Inputs are numbers transcribed from the published PDF (Table F1, p. 4305; Sect. 3.1.3, p. 4293)
and pixel rows of red ensemble-mean diamonds measured on 300-dpi renders of Fig. 1 (p. 4294)
and Fig. A1 (p. 4299). Run: python -I check_tam2026.py
"""
from fractions import Fraction as F
from itertools import combinations
from statistics import mean, pstdev, stdev
import math

print("== 1. Eq. (1) with the paper's sign convention (stabilising lambda < 0)")
F2x, lam_hist, dlam = F("3.7"), F("-1.8"), F("0.6")
for name, f in [("printed  F/lam ", lambda l: F2x / l), ("energy  -F/lam ", lambda l: -F2x / l)]:
    a, b = f(lam_hist), f(lam_hist + dlam)
    print(f"  {name}: ECS(hist)={float(a):+.4f}  ECS(eq)={float(b):+.4f}  change={float(b - a):+.4f} K")

print("\n== 2. Eq. (4) residual vs archived code (CCF_project_calculations.ipynb cell 15)")
# toy ensemble: 4 models, 2 CCFs; K = kernel, C = dCCF/dTg at one grid point
K = [[1, 3, 2, 6], [2, 1, 4, 5]]
C = [[0, 1, 1, 3], [1, 0, 2, 2]]
n = 4
def var(x):  # population variance, as xarray .var() (ddof=0)
    m = sum(x) / len(x)
    return sum((v - m) ** 2 for v in x) / len(x)
def cov(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / len(x)
Kb = [F(sum(k), n) for k in K]
Cb = [F(sum(c), n) for c in C]
tot = [sum(K[i][m] * C[i][m] for i in range(2)) for m in range(n)]
A = [sum((K[i][m] - Kb[i]) * Cb[i] for i in range(2)) for m in range(n)]   # tot_kp_cm
B = [sum(Kb[i] * (C[i][m] - Cb[i]) for i in range(2)) for m in range(n)]   # tot_km_cp
caption = var(tot) - var(A) - var(B)                       # "a - (b + c)" (Fig. 4 caption, Eq. 4)
code = var(tot) - var([a + b for a, b in zip(A, B)])        # var_diff in cell 15
print(f"  Var(tot)={float(var(tot)):.4f} Var(A)={float(var(A)):.4f} Var(B)={float(var(B)):.4f}")
print(f"  caption residual a-(b+c) = {float(caption):.4f}; code var_diff = {float(code):.4f}; "
      f"difference = {float(caption - code):.4f}; 2Cov(A,B) = {float(2 * cov(A, B)):.4f}")
A1 = [(K[0][m] - Kb[0]) * Cb[0] for m in range(n)]
A2 = [(K[1][m] - Kb[1]) * Cb[1] for m in range(n)]
print(f"  inter-CCF kernel covariance 2Cov(A1,A2) = {float(2 * cov(A1, A2)):.4f}, "
      f"Var(A) - Var(A1) - Var(A2) = {float(var(A) - var(A1) - var(A2)):.4f}  (it sits inside Var(A))")

print("\n== 3. Table F1 bottom row vs the 7 method rows")
rows = {  # (AMIP, Hist, Fast, Slow) means, then SDs
    "mod x mod":      ((-0.37, -0.04, 0.13, 0.29), (0.39, 0.44, 0.36, 0.34)),
    "mod x modelavg": ((-0.34, -0.01, 0.13, 0.28), (0.42, 0.46, 0.38, 0.36)),
    "modelavg x mod": ((-0.35, 0.01, 0.13, 0.29), (0.08, 0.21, 0.09, 0.09)),
    "CERES x mod":    ((-0.60, -0.07, 0.13, 0.38), (0.08, 0.28, 0.10, 0.10)),
    "MODIS x mod":    ((-0.95, -0.27, 0.02, 0.35), (0.13, 0.42, 0.15, 0.13)),
    "ISCCP x mod":    ((-0.61, -0.01, 0.19, 0.44), (0.13, 0.30, 0.13, 0.13)),
    "PATMOS x mod":   ((-0.23, 0.23, 0.33, 0.58), (0.12, 0.26, 0.12, 0.18)),
}
printed_mean, printed_sd = (-0.51, -0.02, 0.15, 0.39), (0.24, 0.14, 0.09, 0.10)
exps = ("AMIP", "Hist", "Fast", "Slow")
names = list(rows)
for j, e in enumerate(exps):
    v = [rows[k][0][j] for k in names]
    m = mean(v)
    lo, hi = m - 0.005, m + 0.005  # every input may be off by up to 0.005
    ok = not (hi < printed_mean[j] - 0.005 or lo > printed_mean[j] + 0.005)
    print(f"  {e}: 7-row mean {m:+.4f} (true value in [{lo:+.4f},{hi:+.4f}]) printed {printed_mean[j]:+.2f}"
          f" -> {'compatible' if ok else 'INCOMPATIBLE'}; SD of row means ddof0={pstdev(v):.3f} ddof1={stdev(v):.3f}"
          f" printed {printed_sd[j]:.2f}; mean of row SDs={mean(rows[k][1][j] for k in names):.3f}")

def compatible(sub, sdfun):
    for j in range(4):
        v = [rows[k][0][j] for k in sub]
        if abs(mean(v) - printed_mean[j]) > 0.010 + 1e-12:   # 0.005 input + 0.005 output rounding
            return False
        if abs(sdfun(v) - printed_sd[j]) > 0.010 + 1e-12:     # loose tolerance for SD
            return False
    return True
for label, fn in (("ddof=0", pstdev), ("ddof=1", stdev)):
    hits = [s for r in range(2, 8) for s in combinations(names, r) if compatible(s, fn)]
    print(f"  subsets (size 2-7) matching all 8 bottom-row cells within loose tolerance, SD {label}: {len(hits)}")
    for s in hits:
        print("    omit:", sorted(set(names) - set(s)))

print("  rows 2 vs 3 (ensemble means must coincide if the same models and grid cells are used):")
for j, e in enumerate(exps):
    a, b = rows["mod x modelavg"][0][j], rows["modelavg x mod"][0][j]
    print(f"    {e}: {a:+.2f} vs {b:+.2f}; minimum true difference {max(0.0, abs(a - b) - 0.01):.3f}")

print("\n== 4. EIS pattern effect (4xCO2-slow minus experiment) read from the figures")
# (pixel row of y=0 gridline, pixels per 1 W m-2 K-1, EIS diamond rows AMIP/Hist/Fast/Slow)
panels = {
    "Fig.1a models":   (287.0, (553.0 - 24.0) / 3, (412.0, 367.8, 317.5, 288.7)),
    "Fig.1b CERES":    (288.5, (554.0 - 25.0) / 3, (427.4, 365.3, 316.0, 277.3)),
    "Fig.A1a MODIS":   (244.5, (444.0 - 47.0) / 3, (390.0, 333.9, 281.5, 240.5)),
    "Fig.A1b ISCCP":   (237.5, (438.0 - 40.0) / 3, (360.8, 309.0, 264.5, 230.7)),
    "Fig.A1c PATMOS-x": (229.5, (428.5 - 30.0) / 3, (319.0, 283.9, 252.0, 227.9)),
}
for k, (y0, s, px) in panels.items():
    val = [-(p - y0) / s for p in px]
    pe = [val[3] - val[i] for i in range(3)]
    print(f"  {k:17s} EIS = " + ", ".join(f"{v:+.2f}" for v in val)
          + " | pattern effect AMIP/Hist/Fast = " + ", ".join(f"{p:.2f}" for p in pe))
print("  printed (p. 4293): models 0.69/0.45/0.16; PATMOS-x 0.49/0.42/0.18;"
      " obs ranges 0.69-1.13, 0.42-0.71, 0.18-0.31")
# calibration control: PATMOS-x total feedback, Fig. A1c, vs Table F1 (-0.23, +0.58)
print(f"  control: Fig.A1c total AMIP {-(260.5 - 229.5) / ((428.5 - 30.0) / 3):+.3f} (Table F1 -0.23),"
      f" Slow {-(153.7 - 229.5) / ((428.5 - 30.0) / 3):+.3f} (Table F1 +0.58)")

print("\n== 5. 60-month centred running mean before trend ratio (toy, 4xCO2-fast length)")
N = 240
t = [(i + 0.5) / 12 for i in range(N)]
T = [4 * (1 - math.exp(-x / 4)) for x in t]
def roll(x, w=60):  # centred, NaN-free part only (xarray drops w-1 = 59 points)
    h = w // 2
    return [sum(x[i - h:i - h + w]) / w for i in range(h, N - (w - h) + 1)]
def slope(y, x):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
ts = t[30:30 + len(roll(T))]
print(f"  months kept {len(roll(T))}/{N} (dropped {N - len(roll(T))} = {100 * (N - len(roll(T))) / N:.2f}%)")
for label, ccf in (("CCF = 0.5*Tg   ", [0.5 * v for v in T]), ("CCF = 0.1*t    ", [0.1 * x for x in t]),
                   ("CCF = 1-e^-t/12", [1 - math.exp(-x / 12) for x in t])):
    raw = slope(ccf, t) / slope(T, t)
    sm = slope(roll(ccf), ts) / slope(roll(T), ts)
    print(f"  {label}: dCCF/dTg raw {raw:.4f}, smoothed {sm:.4f}, change {100 * (sm / raw - 1):+.2f}%")
