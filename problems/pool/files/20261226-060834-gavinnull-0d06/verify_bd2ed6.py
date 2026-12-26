"""Independent re-check of record legacy-bd2ed6ba47e8 (Markwitz, Knohl & Siebicke 2020, BG 17:5183).

Usage: python -I verify_bd2ed6.py [ZENODO_DIR]
ZENODO_DIR holds the nine *_Fluxes_Campaigns_*_Tabs_4_5.csv files from
https://doi.org/10.5281/zenodo.4038399 (CC BY 4.0). Without it only parts B-E run.
Standard library only.
"""
import csv
import glob
import math
import os
import sys

# Table 4 (p. 5192), printed values: site, method, RMSE, SD, Bias, n
T4 = [
    ("Dornburg_AF", "ECEB", 68.8, 68.5, -6.2, 1200), ("Dornburg_AF", "ECLC", 35, 31.9, -11.2, 1037),
    ("Dornburg_MC", "ECEB", 73.8, 73.8, 2.1, 1152), ("Dornburg_MC", "ECLC", 34.3, 34.3, 1.1, 1030),
    ("Forst_AF", "ECEB", 58.9, 57, 7.6, 549), ("Forst_AF", "ECLC", 38.5, 36.74, -2.1, 197),
    ("Forst_MC", "ECEB", 74.7, 61.9, 18.5, 612), ("Forst_MC", "ECLC", 37.9, 34.5, 5.3, 461),
    ("Mariensee_AF", "ECEB", 79.8, 65.5, 23.8, 1503),
    ("Mariensee_MC", "ECEB", 61.1, 59.85, 8.8, 1852), ("Mariensee_MC", "ECLC", 44.6, 43.9, 4.6, 1520),
    ("Reiffenhausen_AF", "ECEB", 55.4, 55.3, 4.1, 1395), ("Reiffenhausen_AF", "ECLC", 27.8, 23.6, -2.7, 279),
    ("Wendhausen_AF", "ECEB", 67.9, 67.5, 4.9, 954), ("Wendhausen_AF", "ECLC", 33.5, 32.7, -3.1, 586),
    ("Wendhausen_MC", "ECEB", 73.5, 61.4, 24.1, 792), ("Wendhausen_MC", "ECLC", 57.9, 47, 15.53, 604),
]


def fnum(s):
    try:
        v = float(s)
    except ValueError:
        return None
    return None if math.isnan(v) else v


print("== A. Table 4: printed values vs. recomputation from Zenodo campaign CSVs ==")
zdir = sys.argv[1] if len(sys.argv) > 1 else None
if zdir:
    print(f"{'row':22s} {'n':>9s} {'RMSE':>12s} {'SD(n-1)':>13s} {'Bias pr':>8s} {'mean d':>8s} {'sum/Ntot':>8s} {'Ntot':>5s}")
    for site, m, rmse_p, sd_p, b_p, n_p in T4:
        path = glob.glob(os.path.join(zdir, site + "_Fluxes_Campaigns_*.csv"))[0]
        with open(path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        col = "LE_ECEB" if m == "ECEB" else "LE_ECLC"
        d = []
        for r in rows:
            x, y = fnum(r["LE_EC"]), fnum(r[col])
            if x is not None and y is not None:
                d.append(y - x)
        n = len(d)
        mean = sum(d) / n
        rmse = math.sqrt(sum(v * v for v in d) / n)
        sd = math.sqrt(sum((v - mean) ** 2 for v in d) / (n - 1))
        dil = sum(d) / len(rows)
        print(f"{site + ' ' + m:22s} {n:4d}/{n_p:<4d} {rmse:6.2f}/{rmse_p:<5} {sd:6.2f}/{sd_p:<6} {b_p:8.2f} {mean:8.2f} {dil:8.2f} {len(rows):5d}")

print("== B. Identity RMSE^2 = (n-1)/n*SD^2 + Bias^2 on printed Table 4 values ==")
for site, m, r, sd, b, n in T4:
    lhs = r * r
    rhs = (n - 1) / n * sd * sd + b * b
    print(f"{site + ' ' + m:22s} RMSE^2-rhs = {lhs - rhs:9.1f} W2 m-4 ; RMSE - sqrt(rhs) = {r - math.sqrt(rhs):6.2f} W m-2")
HU = {35: 0.5, 57: 0.5, 47: 0.5, 36.74: 0.005, 59.85: 0.005, 15.53: 0.005}  # printed precision
viol = 0
for site, m, r, sd, b, n in T4:
    er, es_, eb = HU.get(r, 0.05), HU.get(sd, 0.05), HU.get(abs(b), 0.05)
    f = (n - 1) / n
    lo = math.sqrt(f * (sd - es_) ** 2 + (abs(b) - eb) ** 2)
    hi = math.sqrt(f * (sd + es_) ** 2 + (abs(b) + eb) ** 2)
    viol += (hi < r - er) or (lo > r + er)
print(f"  rows incompatible after half-ULP rounding of every printed entry (sample SD): {viol}/17")
# worked example in record section 5 (Forst MC ECEB/EC)
for lab, (n, r, sd, b) in (("valid example", (612, 74.70, 61.90, 41.90)), ("rejected example", (612, 74.7, 61.9, 18.5))):
    res_sq = r * r - (n - 1) / n * sd * sd - b * b
    res_lin = r - math.sqrt((n - 1) / n * sd * sd + b * b)
    print(f"  record {lab}: squared residual = {res_sq:.2f} W2 m-4, linear RMSE gap = {res_lin:.3f} W m-2")

print("== C. Eq. (A15) example of Sec. 3.5.4 ==")
k, u, z, pm, ph = 0.4, 2.0, 10.0, 0.9, 0.4
def rah(h, k=k, u=u, z=z, pm=pm, ph=ph):
    d, z0m = 0.7 * h, 0.1 * h
    z0h = 0.1 * z0m
    return (math.log((z - d) / z0m) - pm) * (math.log((z - d) / z0h) - ph) / (k * k * u)
r1, r5 = rah(1), rah(5)
print(f"  stated inputs: r_ah(1 m) = {r1:.3f}, r_ah(5 m) = {r5:.3f} s m-1, decrease {100 * (r1 - r5) / r1:.2f} % (paper: 41.5, 10.3, 75.2 %)")
# feasibility: for given (r1, r5), (a, b) = (ln93 - psi_m, ln930 - psi_h) must be real
D = math.log(93 / 13)
worst = -1e9
for r1b in (41.45, 41.55):
    for r5b in (10.25, 10.35):
        ab = k * k * u * r1b
        s = (ab + D * D - k * k * u * r5b) / D
        worst = max(worst, s * s - 4 * ab)  # disc is monotone in each corner direction (checked below)
grid = max(((k*k*u*a + D*D - k*k*u*b) / D) ** 2 - 4 * k*k*u*a
           for a in [41.45 + 0.01 * i for i in range(11)] for b in [10.25 + 0.01 * j for j in range(11)])
print(f"  discriminant max over half-ULP box: corners {worst:.4f}, 11x11 grid {grid:.4f} (negative => no real constant psi pair)")

print("== D. Appendix A units ==")
R, Rd = 8.314, 287.058
M_g, M_kg = 18.02, 0.01802
# Eq. (A8)/(AMT Eq. 7) factor R/(M*Rd): (J mol-1 K-1)/(g mol-1 * J kg-1 K-1) = kg/g = 1000
f_gmol = R / (M_g * Rd)            # numeric value, unit kg/g
print(f"  R/(M Rd) with M in g/mol: {f_gmol:.7f} kg/g = {f_gmol * 1000:.4f} (dimensionless); with M in kg/mol: {R / (M_kg * Rd):.4f}")
T, p, RH = 20.0, 101.325, 100.0  # degC, kPa, %
es = 0.6112 * math.exp(17.67 * T / ((T + 273.15) - 29.66))   # Eq. (A11), kPa
e = RH * es / 100
q = 0.622 * e / p
C = q * R * (p - e) / (p * M_kg * Rd * (1 - q))
print(f"  Eq. (A8) at 20 C, saturation: C_H2Ov = {C:.5f} mol/mol vs e/p = {e / p:.5f} (control)")
L = (2.501 - 0.00237 * T) * 1e6
Rv, eps, cp, TK, PA = 461.5, 0.622, 1005.0, T + 273.15, p * 1000
qsat = eps * es * 1000 / PA
s_a13 = eps * L * qsat / (Rv * TK)
s_cc = L * es * 1000 / (Rv * TK * TK)
print(f"  Eq. (A13) value {s_a13:.5f} (dimensionless) vs Clausius-Clapeyron {s_cc:.2f} Pa/K; ratio {s_cc / s_a13:.1f} = P_A/(eps^2 T) = {PA / (eps * eps * TK):.1f}")

print("== E. AMT 2019 Eq. (11) vs BG 2020 Eq. (A11) at 20 C ==")
Ts = TK  # take Ts ~ T for the coefficient comparison
for c in (17.6294, 17.2694):
    v = 0.6112 * math.exp(c * (Ts - 273.16) / (Ts - 35.86))
    print(f"  coefficient {c}: {v:.5f} kPa ({100 * (v / es - 1):+.3f} % vs A11 {es:.5f} kPa)")
