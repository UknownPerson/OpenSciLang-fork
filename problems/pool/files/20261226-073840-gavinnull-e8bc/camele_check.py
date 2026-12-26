"""Independent re-check of Li et al. (2024) ESSD 16, 1811-1846 (CAMELE) and the
Zenodo v202306 example scripts (EIVD_example.m, IVD_example.m).

Inputs are typed by hand from the article XML/figures (Table 3, Table 4,
Fig. 6 annotations, Fig. 8 heat-map cells). Standard library only; the
optional Monte-Carlo cross-check in part 5 uses numpy if it is available.
"""
from fractions import Fraction as F
import math

R2 = F(1, 200)  # half of the last printed digit (0.005)


def f(xs):
    return [F(x) for x in xs.split()]


print("== 1. Abstract / Sect. 7 vs Table 3 and Fig. 6 (CAMELE) ==")
abstract = {"0.1": dict(R="0.63", RMSE="0.81", ub="1.20", MAE="0.81", KGE="0.60"),
            "0.25": dict(R="0.65", RMSE="0.73", ub="1.04", MAE="0.73", KGE="0.65")}
table3 = {"0.1": dict(RMSE="1.21", ub="1.20", MAE="0.81", KGE="0.61", R="0.63"),
          "0.25": dict(RMSE="1.06", ub="1.04", MAE="0.73", KGE="0.65", R="0.68")}
for res in ("0.1", "0.25"):
    a, t = abstract[res], table3[res]
    rm, ub = F(a["RMSE"]), F(a["ub"])
    worst = (rm + R2) ** 2 - (ub - R2) ** 2
    print(f"  {res} deg: abstract RMSE^2-ubRMSE^2 = {float(rm*rm-ub*ub):+.4f}, "
          f"max over rounding = {float(worst):+.4f}  (must be >= 0)")
    print("     abstract vs Table3:", {k: (a[k], t[k]) for k in t if a[k] != t[k]})
    print(f"     abstract RMSE == Table3 MAE? {a['RMSE'] == t['MAE']}")

print("\n== 2. KGE variants (Eq. 27 as printed vs Gupta 2009 vs Kling 2012) ==")


def kge_gupta(r, a, b):
    return 1 - math.sqrt((r - 1) ** 2 + (a - 1) ** 2 + (b - 1) ** 2)


def kge_kling(r, b, g):
    return 1 - math.sqrt((r - 1) ** 2 + (b - 1) ** 2 + (g - 1) ** 2)


def kge_eq27(r, a, g):  # Eq. (27): r, sigma ratio, CV ratio; no mean ratio
    return 1 - math.sqrt((r - 1) ** 2 + (a - 1) ** 2 + (g - 1) ** 2)


def comps(mo, so, ms, ss, r):
    return r, ss / so, ms / mo, (ss / ms) / (so / mo)  # r, alpha, beta, gamma


for label, (mo, so, ms, ss, r) in {
        "sim = obs + 1000 (mu_o=2, s_o=1)": (2, 1, 1002, 1, 1.0),
        "sim = obs + 2    (mu_o=2, s_o=1)": (2, 1, 4, 1, 1.0),
        "sim = 0.5 obs + 1 (mean kept)": (2, 1, 2, 0.5, 1.0),
        "sim = 2 obs      (scaled x2)": (2, 1, 4, 2, 1.0)}.items():
    r_, al, be, ga = comps(mo, so, ms, ss, r)
    print(f"  {label}: Gupta={kge_gupta(r_, al, be):+.6f} Kling={kge_kling(r_, be, ga):+.6f} "
          f"Eq27={kge_eq27(r_, al, ga):+.6f}")
# mean-flow benchmark sim == mean(obs): sigma_sim = 0, r taken as 0 (Knoben et al. 2019)
print(f"  mean-flow benchmark: Gupta={kge_gupta(0, 0, 1):+.6f} Kling={kge_kling(0, 1, 0):+.6f} "
      f"Eq27={kge_eq27(0, 0, 0):+.6f} (1-sqrt2={1-math.sqrt(2):+.6f})")

print("\n== 3. Eq. (13) as printed, Eq. (22) weights ==")
sT2, bi, bj, sei2, sej2 = F(1), F(1), F(2), F(1, 4), F(1)
sij, si2 = bi * bj * sT2, bi * bi * sT2 + sei2
ratio = bi / bj                      # sqrt(L_ii/L_jj) by Eq. (12)
print(f"  printed Eq13 rhs1 = {sij*ratio} (true beta_j^2 sT^2 = {bj*bj*sT2}); "
      f"printed rhs2 = {sij*ratio - si2} (true sigma_ej^2 = {sej2})")
print(f"  ECC_ij=0 only: sigma_ij*sqrt(L_jj/L_ii) = {sij/ratio}; "
      f"sigma_j^2 - that = {bj*bj*sT2 + sej2 - sij/ratio}")
# Sect. 3.3 sets sigma_eiej != 0; add it, plus an error-independent k (beta_k = 1)
cij, bk = F(1, 4), F(1)
sij_c, sjk = sij + cij, bj * bk * sT2
print(f"  ECC_ij=1/4: printed rhs1 = {sij_c*ratio}, rhs2 = {sij_c*ratio - si2}; "
      f"ECC_ij=0 form gives {bj*bj*sT2 + sej2 - sij_c/ratio} (truth {sej2})")
print(f"  via k: sigma_jk*sqrt(L_jj/L_kk) = {sjk*bj/bk}; sigma_j^2 - that = {bj*bj*sT2 + sej2 - sjk*bj/bk}")


def eq22(v1, v2, v3, c):
    det = v1 * v2 - c * c
    z = (v1 + v2 - 2 * c) / det + 1 / v3
    return (v2 - c) / (det * z), (v1 - c) / (det * z), 1 / (v3 * z), det


w = eq22(F(4), F(1), F(1), F(6, 5))
print(f"  Eq22 with var=(4,1,1), cov12=1.2 (corr 0.6, det={w[3]}): w={w[0]}, {w[1]}, {w[2]}")

print("\n== 4. IVD_example.m L119-127 on a population AR(1) case ==")
# X = bX*T + eX, Y = bY*T + eY, T AR(1) var 1, phi; I, J = lag-1 of X, Y
bX, bY, eX, eY, phi = F(1), F(2), F(1, 5), F(2), F(4, 5)
C = {(1, 1): bX**2 + eX, (2, 2): bX**2 + eX, (3, 3): bY**2 + eY, (4, 4): bY**2 + eY,
     (1, 2): bX**2 * phi, (3, 4): bY**2 * phi, (1, 3): bX * bY, (2, 4): bX * bY}
s = F(1, 2)
assert s * s == C[1, 2] / C[3, 4]
print(f"  Eq.(11): eX2={C[1,1]-C[1,3]*s}, eY2={C[3,3]-C[1,3]/s}  (truth {eX}, {eY})")
E11, E22 = C[1, 1] - C[1, 2] * s, C[2, 2] - C[1, 2] / s
print(f"  code L122-123: EeeT11={E11}, EeeT22={E22}")
print(f"  code L126-127: rho2=({C[1,1]-C[1,3]*s}, {C[2,2]-C[1,3]/s}); "
      f"true R^2=({C[1,3]*s/C[1,1]}, {C[1,3]/s/C[3,3]})")
e1, e2, sv = F(1), F(1), F(2)
print(f"  code L124-125 with E11=E22=1, s=2: weights sum = "
      f"{(e2*sv)/(e1+e2*sv) + (e1*sv)/(e1+e2*sv)}")

print("\n== 5. EIVD_example.m L109-157, population limit ==")
A = [[1, 0, 0, 0, 1, 0, 0, 0], [0, 1, 0, 0, 0, 1, 0, 0], [0, 0, 1, 0, 0, 0, 1, 0],
     [0, 0, 0, 1, 0, 0, 0, 1], [1, 0, 0, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0, 0, 0],
     [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0],
     [0, 0, 0, 1, 0, 0, 0, 0]]


def lstsq(A, y):
    n = len(A[0])
    M = [[sum(A[k][i] * A[k][j] for k in range(len(A))) for j in range(n)] for i in range(n)]
    b = [sum(A[k][i] * y[k] for k in range(len(A))) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p], b[c], b[p] = M[p], M[c], b[p], b[c]
        for r in range(n):
            if r != c:
                fac = M[r][c] / M[c][c]
                M[r] = [M[r][j] - fac * M[c][j] for j in range(n)]
                b[r] -= fac * b[c]
    return [b[i] / M[i][i] for i in range(n)]


def eivd_code(Ex, L):
    q = math.sqrt
    y = [Ex[0][0], Ex[1][1], Ex[2][2], Ex[1][2],
         Ex[0][1] * q(L[0] / L[1]), Ex[0][2] * q(L[0] / L[2]),
         Ex[1][0] * q(L[1] / L[0]), Ex[2][0] * q(L[2] / L[0]),
         Ex[0][1] * q(L[2] / L[0]), Ex[0][2] * q(L[1] / L[0])]
    x = lstsq(A, y)
    E = [[x[4], 0, 0], [0, x[5], x[7]], [0, x[7], x[6]]]
    return x, x[7] / math.sqrt(x[5] * x[6]), E


def mvu(E):  # weight = (1' E^-1 1)^-1 E^-1 1
    a, b, c = E[1][1], E[1][2], E[2][2]
    det = a * c - b * b
    inv1 = [1 / E[0][0], (c - b) / det, (a - b) / det]
    return [v / sum(inv1) for v in inv1]


def population(mu, beta, se2, c23, phi):
    S = [[beta[i] * beta[j] for j in range(3)] for i in range(3)]
    for i in range(3):
        S[i][i] += se2[i]
    S[1][2] += c23
    S[2][1] += c23
    sc = [1.0, S[0][2] / S[1][2], S[0][1] / S[2][1]]       # L111-114
    Ex = [[sc[i] * sc[j] * S[i][j] for j in range(3)] for i in range(3)]
    b_res = [sc[i] * beta[i] for i in range(3)]
    Lc = [b_res[i] ** 2 * phi for i in range(3)]             # centred lag-1 cov
    Lu = [mu * mu + b_res[i] ** 2 * phi for i in range(3)]   # L123: mean(x_t x_{t-1})
    return sc, b_res, Ex, Lc, Lu


beta, se2, c23, phi = [1.0, 1.2, 0.8], [0.5, 0.2, 0.2], 0.1, 0.8
for mu in (0.0, 1.0, 3.0):
    sc, b_res, Ex, Lc, Lu = population(mu, beta, se2, c23, phi)
    xc, eccc, Ec = eivd_code(Ex, Lc)
    xu, eccu, Eu = eivd_code(Ex, Lu)
    if mu == 0.0:
        print(f"  TC-rescaled slopes = {[round(v, 6) for v in b_res]} (truth 1,1,1 after ideal rescaling)")
        print(f"  centred L: err var={[round(v, 6) for v in xc[4:7]]} ECC23={eccc:.6f} "
              f"w={[round(v, 4) for v in mvu(Ec)]}")
    print(f"  mu={mu}: uncentred L: err var={[round(v, 6) for v in xu[4:7]]} "
          f"cov23={xu[7]:.6f} ECC23={eccu:.6f} w={[round(v, 4) for v in mvu(Eu)]}")

try:
    import numpy as np
    rng = np.random.default_rng(20261225)
    n, mu = 400000, 3.0
    T = np.empty(n)
    T[0] = rng.standard_normal()
    eta = rng.standard_normal(n) * math.sqrt(1 - phi * phi)
    for t in range(1, n):
        T[t] = phi * T[t - 1] + eta[t]
    e1 = rng.standard_normal(n) * math.sqrt(se2[0])
    z = rng.multivariate_normal([0, 0], [[se2[1], c23], [c23, se2[2]]], n)
    tri = np.column_stack([mu + beta[0] * T + e1, mu + beta[1] * T + z[:, 0], mu + beta[2] * T + z[:, 1]])
    Eu = np.cov(tri.T)
    sca = np.empty_like(tri)                                  # port of L109-123
    sca[:, 0] = tri[:, 0]
    sca[:, 1] = Eu[0, 2] / Eu[1, 2] * (tri[:, 1] - tri[:, 1].mean()) + tri[:, 0].mean()
    sca[:, 2] = Eu[0, 1] / Eu[2, 1] * (tri[:, 2] - tri[:, 2].mean()) + tri[:, 0].mean()
    Ex = np.cov(sca.T).tolist()
    L = (sca[:-1] * sca[1:]).mean(axis=0).tolist()
    x, ecc, _ = eivd_code(Ex, L)
    print(f"  Monte Carlo n={n}, mu=3 (code port): err var={[round(v, 4) for v in x[4:7]]} ECC23={ecc:.4f}")
except ImportError:
    print("  numpy not available: Monte Carlo cross-check skipped")

print("\n== 6. Fig. 8 heat maps vs Table 4 ==")
cols = "C01 C025 SA01 SA025 ERA5L FluxCom PMLV2 REA GLDAS21 GLEAM".split()
n_site = dict(CRO=20, CSH=3, DBF=26, DNF=1, EBF=15, ENF=49, GRA=39, MF=9, OSH=13,
              SAV=9, SNO=1, WET=21, WSA=6)
assert sum(n_site.values()) == 212
g1, g2 = ["DNF", "ENF", "OSH", "SAV", "WSA"], ["DBF", "MF", "SNO"]   # rows identical in Fig. 8
u = {  # unique rows typed from Fig. 8 panels (a) RMSE, (b) ubRMSE, (c) MAE
    "RMSE": dict(CRO="0.80 1.21 1.23 1.02 1.24 1.25 0.83 1.05 1.27 1.12",
                 CSH="0.78 1.09 0.98 1.00 0.98 0.98 0.79 1.01 1.11 1.12",
                 G2="0.80 0.92 1.16 0.90 1.14 1.19 0.88 0.97 1.03 0.90",
                 G1="0.70 1.09 1.67 1.24 1.71 1.69 0.72 1.26 1.27 1.20",
                 EBF="0.77 0.91 1.38 1.03 1.44 1.42 0.81 1.01 1.07 0.99",
                 GRA="1.04 1.09 1.21 1.23 1.28 1.25 0.91 1.11 1.17 1.48",
                 WET="0.82 1.04 1.00 0.95 0.99 0.99 0.89 1.16 1.14 1.07"),
    "ubRMSE": dict(CRO="0.67 0.96 0.96 0.86 0.98 0.95 0.69 0.88 1.03 0.99",
                   CSH="0.71 0.92 0.85 0.88 0.87 0.85 0.70 0.87 0.97 0.97",
                   G2="0.66 0.79 0.97 0.79 0.95 0.99 0.76 0.78 0.91 0.80",
                   G1="0.52 0.95 1.36 1.03 1.39 1.34 0.63 0.97 1.14 0.96",
                   EBF="0.68 0.87 1.13 0.93 1.13 1.12 0.73 0.84 1.04 0.95",
                   GRA="0.78 0.88 1.01 0.92 1.07 1.01 0.79 0.86 1.02 1.11",
                   WET="0.84 1.07 1.13 1.01 1.06 1.10 0.77 1.02 1.23 1.10"),
    "MAE": dict(CRO="0.59 0.78 0.95 0.95 0.96 0.60 0.98 0.81 0.96 0.83",
                CSH="0.57 0.74 0.76 0.83 0.76 0.59 0.76 0.75 0.80 0.81",
                G2="0.61 0.63 0.81 0.66 0.80 0.65 0.84 0.73 0.73 0.64",
                G1="0.58 0.91 1.17 0.81 1.21 0.53 1.20 0.95 0.92 0.89",
                EBF="0.62 0.77 1.02 0.71 1.08 0.63 1.07 0.79 0.83 0.75",
                GRA="0.84 0.99 1.23 0.86 1.29 0.71 1.26 0.89 0.91 1.18",
                WET="1.00 0.84 0.93 0.93 0.88 0.68 0.93 0.85 1.02 0.93"),
}
fig8 = {m: {p: f(rows["G1" if p in g1 else "G2" if p in g2 else p]) for p in n_site}
        for m, rows in u.items()}
t4 = {"RMSE": f("0.83 1.03 1.05 0.97 1.05 1.07 0.84 1.02 1.10 1.03"),
      "ubRMSE": f("0.71 0.87 0.93 0.84 0.94 0.93 0.74 0.86 0.97 0.93"),
      "MAE": f("0.64 0.75 0.82 0.80 0.82 0.64 0.84 0.80 0.83 0.79")}
print(f"  rows sharing identical values: {g1} ({sum(n_site[p] for p in g1)} sites), "
      f"{g2} ({sum(n_site[p] for p in g2)} sites)")


def violations(mae):
    ub = [(p, cols[j]) for p in n_site for j in range(10)
          if fig8["ubRMSE"][p][j] - fig8["RMSE"][p][j] > F(1, 100)]
    ma = [(p, cols[j]) for p in n_site for j in range(10)
          if mae[p][j] - fig8["RMSE"][p][j] > F(1, 100)]
    return ub, ma


ub, ma = violations(fig8["MAE"])
print(f"  ubRMSE > RMSE + 0.01: {len(ub)} cells {sorted(set(p for p, _ in ub))}")
print(f"  MAE > RMSE + 0.01: {len(ma)} cells; by column: "
      f"{ {c: sum(1 for _, k in ma if k == c) for c in cols if any(k == c for _, k in ma)} }")
for m in ("RMSE", "ubRMSE", "MAE"):
    wm = [sum(n_site[p] * fig8[m][p][j] for p in n_site) / 212 for j in range(10)]
    d = [float(wm[j] - t4[m][j]) for j in range(10)]
    k = max(range(10), key=lambda j: abs(d[j]))
    print(f"  {m}: site-weighted Fig.8 mean - Table 4: max |diff| {abs(d[k]):.4f} at {cols[k]} "
          f"({float(wm[k]):.4f} vs {float(t4[m][k])}); mean |diff| {sum(map(abs, d))/10:.4f}")

print("  -- FluxCom/PMLV2 MAE column-swap hypothesis --")
ratio = [float(t4["MAE"][j] / t4["RMSE"][j]) for j in range(10)]
print("  Table 4 MAE/RMSE:", dict(zip(cols, [round(r, 3) for r in ratio])))
iF, iP = cols.index("FluxCom"), cols.index("PMLV2")
print(f"  swapped: FluxCom {float(t4['MAE'][iP]/t4['RMSE'][iF]):.3f}, "
      f"PMLV2 {float(t4['MAE'][iF]/t4['RMSE'][iP]):.3f}")
sw = {p: v[:iF] + [v[iP], v[iF]] + v[iP + 1:] for p, v in fig8["MAE"].items()}
_, ma2 = violations(sw)
print(f"  Fig. 8 MAE > RMSE + 0.01 after swapping the two MAE columns: {len(ma2)} cells {ma2}")
print("  Table 3 (pooled) MAE/RMSE: FluxCom 0.1 %.3f, PMLv2 0.1 %.3f" % (0.69 / 1.03, 0.70 / 1.06))
