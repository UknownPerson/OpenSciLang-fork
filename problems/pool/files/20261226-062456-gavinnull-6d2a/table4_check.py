"""Recheck Robson et al. (2022, TC 16, 647-665) Table 4 (p. 655) against Table 3 (p. 654).

All inputs are typed from the published tables; nothing is read from disk.
Exact decimal arithmetic (fractions) is used for interval bounds.
"""
from fractions import Fraction as F
import random

# Table 4: period, dh total, sigma dh, MB total, sigma MB, dh clean, sigma, MB clean, sigma, V, sigma V
T4 = [
    ("1956-1978", "-0.05", "0.09", "-0.04", "0.08", "-0.16", "0.14", "-0.14", "0.18", -61928, 111471),
    ("1978-2000", "-0.05", "0.46", "-0.03", "0.39", "-0.41", "0.62", "-0.35", "0.52", -55245, 508257),
    ("2000-2012", "-0.21", "0.18", "-0.17", "0.15", "-0.23", "0.99", "-0.19", "0.84", -214387, 183760),
    ("2012-2015", "-0.64", "0.11", "-0.54", "0.10", "-1.21", "0.21", "-1.03", "0.18", -617680, 106164),
    ("2015-2020", "-0.38", "0.08", "-0.32", "0.08", "-0.43", "0.11", "-0.37", "0.11", -351891, 74082),
    ("1956-2020", "-0.08", "0.05", "-0.11", "0.05", "-0.20", "0.10", "-0.15", "0.08", -74082, 46301),
]
# Table 3 areas (km2): clean, debris-covered, rock glacier, total glacier
T3 = {1956: (1.30, 0.38, 0.59, 1.68), 1978: (1.24, 0.31, 0.66, 1.55), 2000: (1.10, 0.30, 0.81, 1.40),
      2012: (1.02, 0.28, 0.86, 1.30), 2015: (0.97, 0.29, 0.85, 1.26), 2020: (0.93, 0.32, 0.85, 1.25)}
H2 = F(1, 200)  # half unit of a two-decimal value
H0 = F(1, 2)    # half unit of an integer


def iv(x, h):
    x = F(x)
    return x - h, x + h


print("A. Area implied by Volume change, if V = rounded dh x A and sigmaV = rounded sigma x A")
print("period     A from V (m2)          A from sigmaV (m2)     intersection           end clean  start clean  end total")
for p, dh, sd, *_, V, sV in T4:
    a1 = ((abs(V) - H0) / abs(F(dh)), (abs(V) + H0) / abs(F(dh)))
    a2 = ((sV - H0) / F(sd), (sV + H0) / F(sd))
    lo, hi = max(a1[0], a2[0]), min(a1[1], a2[1])
    y0, y1 = int(p[:4]), int(p[5:])
    print(f"{p}  [{float(a1[0]):.1f},{float(a1[1]):.1f}]  [{float(a2[0]):.1f},{float(a2[1]):.1f}]  "
          f"{'[%.1f,%.1f]' % (float(lo), float(hi)) if lo <= hi else 'EMPTY'}  "
          f"{T3[y1][0]:.2f}  {T3[y0][0]:.2f}  {T3[y1][3]:.2f}")

print("\nB. Same, but if dh and sigma were unrounded (any value that prints as the table value)")
for p, dh, sd, *_, V, sV in T4:
    d_lo, d_hi = abs(F(dh)) - H2, abs(F(dh)) + H2
    s_lo, s_hi = F(sd) - H2, F(sd) + H2
    a1 = ((abs(V) - H0) / d_hi, (abs(V) + H0) / d_lo)
    a2 = ((sV - H0) / s_hi, (sV + H0) / s_lo)
    print(f"{p}  A from V in [{float(a1[0])/1e6:.4f},{float(a1[1])/1e6:.4f}] km2   "
          f"A from sigmaV in [{float(a2[0])/1e6:.4f},{float(a2[1])/1e6:.4f}] km2")

print("\nC. Paired-ratio test. Under 'unrounded dh, sigma times one area A', V/sigmaV = dh_true/sigma_true.")
print("   Observed relative gap g = |(V/sigmaV)/(dh_r/sigma_r) - 1|; tolerance = g + 0.5/|V| + 0.5/sigmaV")
print("   (integer-rounding allowance); P = Monte Carlo chance that independent uniform rounding errors")
print("   of dh and sigma give a gap <= tolerance (1e6 draws per row).")
random.seed(1)
N = 10**6
ptot = 1.0
for p, dh, sd, *_, V, sV in T4:
    r_obs = (abs(V) / sV) / (abs(float(dh)) / float(sd))
    g = abs(r_obs - 1)
    # rounding of the integers alone can produce this tolerance
    tol = g + 0.5 / abs(V) + 0.5 / sV
    hits = 0
    d, s = abs(float(dh)), float(sd)
    for _ in range(N):
        dt = d + random.uniform(-0.005, 0.005)
        st = s + random.uniform(-0.005, 0.005)
        if abs((dt / st) / (d / s) - 1) <= tol:
            hits += 1
    pr = max(hits, 1) / N
    ptot *= pr
    print(f"{p}  gap={g:.2e}  tolerance={tol:.2e}  P~{hits}/{N}")
print(f"   product over six rows ~ {ptot:.1e} (Monte Carlo estimate under that model, not a bound)")

print("\nD. Density implied by mass balance / surface change (unrounded inputs, exact bounds), in kg m-3")
cols = [("total", 1, 3), ("clean", 5, 7)]
for p, *v, V, sV in T4:
    out = []
    for name, i, j in cols:
        dh, mb = abs(F(v[i - 1])), abs(F(v[j - 1]))
        lo, hi = (mb - H2) / (dh + H2), (mb + H2) / (dh - H2)
        r_dh = mb / dh  # if rounded dh used exactly: MB must round to printed
        lo2, hi2 = (mb - H2) / dh, (mb + H2) / dh
        out.append(f"{name}: [{float(lo)*1000:.0f},{float(hi)*1000:.0f}] (rounded dh: [{float(lo2)*1000:.1f},{float(hi2)*1000:.1f}])")
    print(f"{p}  " + "   ".join(out))

print("\nE. Which constant density reproduces each MB cell (rho*dh rounded half-up, rounded dh / any unrounded dh)")
for rho in (F(850, 1000), F(860, 1000), F(900, 1000), F(917, 1000)):
    row = []
    for p, *v, V, sV in T4:
        for name, i, j in cols:
            dh, mb = abs(F(v[i - 1])), abs(F(v[j - 1]))
            exact = mb - H2 <= rho * dh < mb + H2  # half-up: a tie rounds away from zero
            anyv = (mb - H2) / rho < dh + H2 and (mb + H2) / rho > dh - H2
            row.append("Y" if exact else ("u" if anyv else "-"))
    print(f"rho={int(rho*1000)}: " + " ".join(row) + "   (order: each period total, clean; Y=works with rounded dh, u=only with some unrounded dh, -=impossible)")

print("\nF. Table 3 area-change rates recomputed from the rounded two-decimal areas (% a-1)")
yrs = [1956, 1978, 2000, 2012, 2015, 2020]
for k, name in [(0, "clean"), (1, "debris"), (2, "rock"), (3, "total")]:
    s = []
    for a, b in zip(yrs, yrs[1:]):
        s.append(f"{(T3[b][k]-T3[a][k])/T3[a][k]/(b-a)*100:.3f}")
    s.append(f"{(T3[2020][k]-T3[1956][k])/T3[1956][k]/64*100:.3f}")
    print(f"{name:7s}", " ".join(s))

print("\nG. Text checks (Sec. 5.1, 5.2)")
w = [22, 22, 12, 3, 5]
print("  -7.44 m / 64 a =", round(-7.44 / 64, 4), "m a-1; Table 4 1956-2020 dh = -0.08")
print("  year-weighted sub-period dh =", round(sum(wi * float(r[1]) for wi, r in zip(w, T4)) / 64, 4),
      " MB =", round(sum(wi * float(r[3]) for wi, r in zip(w, T4)) / 64, 4))
print("  total-area rate 1978-2000 (rounded areas) =", round((1.40 - 1.55) * 1e6 / 22, 1), "m2 a-1;",
      "2000-2012 =", round((1.30 - 1.40) * 1e6 / 12, 1),
      "; 2000-2012 with any unrounded areas in [", round(0.09e6 / 12), ",", round(0.11e6 / 12), "] m2 a-1 (magnitude)")
