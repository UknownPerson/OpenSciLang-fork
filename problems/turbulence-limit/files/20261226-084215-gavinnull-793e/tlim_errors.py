"""Error budget for the near-wall peak P of <u_z'u_z'>+ in the Rome pipe DNS
(turbulence-limit, gap 3).  Usage:

  python -E -P tlim_errors.py DATA_DIR      (numpy; about 2 s)

DATA_DIR holds files from https://newton.dma.uniroma1.it/pipe/ with '/' in
the path replaced by '__'.  Profiles: column 1 = y+, column 4 = axial
variance <u_z'u_z'>+ (variance, not rms), columns 5, 6 = radial and
azimuthal variances.  TKE files: column 1 = y+, column 6 = k+.  Spectra:
rows n = 1..N_theta/2 (column 1 = 2 pi Re_tau/n), column 5 = n E_zz+; sum(col5/n) = variance minus n = 0.
"""
import hashlib
import os
import sys

import numpy as np

D = sys.argv[1]
WIN = (5.0, 40.0)
# case: (profile file, Re_tau from case table (u_tau R/nu, R = radius), T u_tau/R, L_z/R)
NEW = {
    "B": ("stat_new__Pipe_profiles_Retau500.dat", 495.6, 192.9, 15),
    "C": ("stat_new__Pipe_profiles_Retau1140.dat", 1132.2, 50.4, 15),
    "D": ("stat_new__Pipe_profiles_Retau2000.dat", 1972.0, 45.1, 15),
    "E": ("stat_new__Pipe_profiles_Retau3000.dat", 3026.8, 26.9, 15),
    "F": ("stat_new__Pipe_profiles_Retau6000.dat", 6006.4, 18.2, 15),
    "G": ("stat_new__Pipe_profiles_Retau12000.dat", 12054.5, 6.99, 15),
    "C-FY": ("stat_2025__Retau1140_FY__Pipe_profile_Retau1140_FY.dat", 1132.2, 46.1, 15),
    "C-L": ("stat_2025__Retau1140_L__Pipe_profile_Retau1140_L.dat", 1132.3, 52.8, 30),
    "C-LL": ("stat_2025__Retau1140_LL__Pipe_profile_Retau1140_LL.dat", 1131.0, 45.3, 45),
}
LEGACY = {  # 2021 release, separate runs; table N_r and T
    "B(2021)": ("stat__Pipe_profiles_Retau500.dat", 495.3, 87.4, 140),
    "C(2021)": ("stat__Pipe_profiles_Retau1140.dat", 1136.6, 25.9, 270),
    "D(2021)": ("stat__Pipe_profiles_Retau2000.dat", 1976.0, 22.4, 399),
    "E(2021)": ("stat__Pipe_profiles_Retau3000.dat", 3028.1, 16.6, 540),
    "F(2021)": ("stat__Pipe_profiles_Retau6000.dat", 6019.4, 8.32, 910),
}
TKE = {"B": ("tke_2024__pipe_tke_budget_Retau500.dat", None),
       "C": ("tke_2024__pipe_tke_budget_Retau1140.dat", None),
       "D": ("tke_2024__pipe_tke_budget_Retau2000.dat", 10.6),
       "E": ("tke_2024__pipe_tke_budget_Retau3000.dat", 10.7),
       "F": ("tke_2024__pipe_tke_budget_Retau6000.dat", 3.7),
       "G": ("tke_2024__pipe_tke_budget_Retau12000.dat", None)}
SPEC = {"B": "spectra_1d__Retau500__specth_Retau500_yp15.dat",
        "C": "spectra_1d__Retau1140__specth_Retau1140_yp15.dat",
        "C-L": "spectra_1d__Retau1140_L__specth_Retau1140_L_yp15.dat",
        "C-LL": "spectra_1d__Retau1140_LL__specth_Retau1140_LL_yp15.dat",
        "D": "spectra_1d__Retau2000__specth_Retau2000_yp15.dat",
        "E": "spectra_1d__Retau3000__specth_Retau3000_yp15.dat",
        "F": "spectra_1d__Retau6000__specth_Retau6000_yp15.dat",
        "G": "spectra_1d__Retau12000__specth_Retau12000_yp15.dat",
        "C/co": "cospectra_1d__Retau1140__cospec_Retau1140_yp15.dat",
        "G/co": "cospectra_1d__Retau12000__cospec_Retau12000_yp15.dat"}


def load(fn):
    raw = open(os.path.join(D, fn), "rb").read()
    rows = [list(map(float, s.split())) for s in raw.decode("latin-1").splitlines()
            if s.strip() and s.strip()[0] not in "#%"]
    return np.array(rows), hashlib.sha256(raw).hexdigest()


def vertex(x, f):
    c2, c1, c0 = np.polyfit(x - x[1], f, 2)
    return x[1] - c1 / (2 * c2), c0 - c1 * c1 / (4 * c2), c2


def peak(y, f):
    idx = np.nonzero((y >= WIN[0]) & (y <= WIN[1]))[0]
    i = idx[np.argmax(f[idx])]
    assert i not in (idx[0], idx[-1]), "peak at window edge"
    ys, Ps, c2 = vertex(y[i - 1:i + 2], f[i - 1:i + 2])
    assert c2 < 0 and y[i - 1] <= ys <= y[i + 1]
    outer = f[y > WIN[1]].max()
    return dict(gy=y[i], gP=f[i], y=ys, P=Ps, dy=0.5 * (y[i + 1] - y[i - 1]), outer=outer)


def at15(y, f):
    """value at y+ = 15 by quadratic through the 3 nearest nodes (as the spectra files)."""
    j = np.argsort(np.abs(y - 15.0))[:3]
    j.sort()
    return np.polyval(np.polyfit(y[j], f[j], 2), 15.0)


out = []
pr = lambda *a: out.append(" ".join(str(x) for x in a))
sha = {}

# ---------- 1. peaks, all profile files ----------
pk, prof = {}, {}
pr("## 1. peaks (window 5<=y+<=40; grid max, 3-pt quadratic in y+)")
pr("case | Re_tau(table) T | grid y+ P | quad y+ P | dy+ at peak | max(y+>40)")
for c, (fn, re, T, *_r) in list(NEW.items()) + list(LEGACY.items()):
    a, h = load(fn)
    sha[fn] = h
    prof[c] = a
    p = peak(a[:, 0], a[:, 3])
    pk[c] = p
    pr(f"{c:8s} | {re:8.1f} {T:6.2f} | {p['gy']:7.3f} {p['gP']:.4f} | {p['y']:7.3f} {p['P']:.4f} | {p['dy']:.3f} | {p['outer']:.3f}")

# grid spacing in wall units from the case table (N_theta, N_z; L_z = 15R except C-L, C-LL)
GRIDN = {"B": (768, 768), "C": (1792, 1792), "D": (3072, 3072), "E": (4608, 4608), "F": (9216, 9216),
         "G": (18432, 18432), "C-FY": (1792, 1792), "C-L": (1792, 3584), "C-LL": (1792, 5376)}
pr("\ngrid in wall units: case | R dtheta+ (wall) | dz+ | dy+ at peak")
for c, (nt, nz) in GRIDN.items():
    re, Lz = NEW[c][1], NEW[c][3]
    pr(f"  {c:5s} {2 * np.pi * re / nt:.3f} {Lz * re / nz:.3f} {pk[c]['dy']:.3f}")

# ---------- 2. C variants ----------
pr("\n## 2. C variants (quad peak); differences vs C")
for c in ["C-FY", "C-L", "C-LL"]:
    pr(f"{c} - C: dP = {pk[c]['P'] - pk['C']['P']:+.4f}  dy+ = {pk[c]['y'] - pk['C']['y']:+.3f}")
pr(f"C-LL - C-L: dP = {pk['C-LL']['P'] - pk['C-L']['P']:+.4f}")
# C-FY vs C at matched y+: interpolate C-FY onto C nodes near peak (cubic through 4 nodes)
a, b = prof["C"], prof["C-FY"]
yy = a[(a[:, 0] > 8) & (a[:, 0] < 25), 0]
d = [np.polyval(np.polyfit(b[np.argsort(np.abs(b[:, 0] - y0))[:4], 0],
                           b[np.argsort(np.abs(b[:, 0] - y0))[:4], 3], 3), y0) - np.interp(y0, a[:, 0], a[:, 3]) for y0 in yy]
pr("C-FY - C at C nodes 8<y+<25 (y+, d):", " ".join(f"({y0:.1f},{v:+.3f})" for y0, v in zip(yy, d)))

# ---------- 3. legacy (2021) vs current ----------
pr("\n## 3. legacy 2021 runs vs current runs (separate runs; different grid and averaging)")
for c in "BCDEF":
    L = c + "(2021)"
    dd = pk[c]['P'] - pk[L]['P']
    pr(f"{c}: current P={pk[c]['P']:.4f} (dy+={pk[c]['dy']:.2f}, T={NEW[c][2]})  2021 P={pk[L]['P']:.4f} "
       f"(dy+={pk[L]['dy']:.2f}, T={LEGACY[L][2]})  current-2021 = {dd:+.4f}  "
       f"(|d|/sqrt(1/T1+1/T2) = {abs(dd) / np.sqrt(1 / NEW[c][2] + 1 / LEGACY[L][2]):.3f})")
pr("near-wall grid: case | y+ first cell | dy+ near y+=5 | dy+ at peak")
for c in list(NEW) + list(LEGACY):
    y = prof[c][:, 0]
    j = np.argmin(np.abs(y - 5))
    pr(f"  {c:8s} {y[0]:.3f} {0.5 * (y[j + 1] - y[j - 1]):.3f} {pk[c]['dy']:.3f}")

# ---------- 4. TKE budget files: sub-window k+ vs full-window k+ ----------
pr("\n## 4. k+ from TKE files vs k+ = (uz2+ur2+ut2)/2 from profiles")
pr("case | f=Tsub/T | peak 2k: profile, tke, diff | 2k at y+=15: profile, tke, diff | max|dk| matched rows")
samples = []  # (case, s estimate) with s = sigma_P * sqrt(T)
for c, (fn, Tsub) in TKE.items():
    t, h = load(fn)
    sha[fn] = h
    a = prof[c]
    k2p = a[:, 3] + a[:, 4] + a[:, 5]
    k2t = 2 * t[:, 5]
    pp, pt = peak(a[:, 0], k2p), peak(t[:, 0], k2t)
    v15p, v15t = at15(a[:, 0], k2p), at15(t[:, 0], k2t)
    T = NEW[c][2]
    # matched rows (same cell index): profile row j+1 = tke row j (wall cell omitted in tke)
    n = min(len(t), len(a) - 1)
    mism = np.max(np.abs(k2t[:n] - k2p[1:n + 1])[(a[1:n + 1, 0] < 40)])
    f = (Tsub / T) if Tsub else 1.0
    pr(f"{c} | {f:.3f} | {pp['P']:.4f} {pt['P']:.4f} {pt['P'] - pp['P']:+.4f} | {v15p:.4f} {v15t:.4f} {v15t - v15p:+.4f} | {mism:.2e}")
    if Tsub:
        dlt = pt["P"] - pp["P"]
        sig_full = abs(dlt) * np.sqrt(f / (1 - f))  # one-sample estimate of sigma of full-window mean
        samples.append((c + " (tke sub-window)", sig_full * np.sqrt(T)))
        pr(f"   -> sigma(full-window 2k peak) ~ |diff| sqrt(f/(1-f)) = {sig_full:.4f};  s = sigma*sqrt(T) = {sig_full * np.sqrt(T):.4f}")

# ---------- 5. spectra at y+=15 ----------
pr("\n## 5. sum(n E_zz/n) at y+=15 vs profile variance at y+=15 (quadratic, 3 nearest nodes)")
S = {}
for c, fn in SPEC.items():
    s_, h = load(fn)
    sha[fn] = h
    n = np.arange(1, len(s_) + 1)  # rows are n = 1 .. N_theta/2; check lambda+ * n is constant
    assert np.ptp(s_[:, 0] * n) / s_[0, 0] < 1e-6
    S[c] = np.sum(s_[:, 4] / n)
    base = c.split("/")[0]
    v = at15(prof[base][:, 0], prof[base][:, 3])
    pr(f"{c:5s} sum={S[c]:.4f}  profile uz2(15)={v:.4f}  profile-sum={v - S[c]:+.4f} ({100 * (v - S[c]) / v:.2f}%)")
pr(f"G: spectra window (fields 1379-1564, 186 fields) - cospectra window (fields 1581-1611, 31 fields): {S['G'] - S['G/co']:+.4f}")
pr(f"C: spectra (fields 500-2457) - cospectra (fields not recorded): {S['C'] - S['C/co']:+.4f}")
pr(f"C-L - C (spectra sum): {S['C-L'] - S['C']:+.4f};  C-LL - C: {S['C-LL'] - S['C']:+.4f}")
# G: disjoint windows. Assume uniform field spacing and that the profile window
# T = 6.99 covers fields 1379-1611 (233 fields): dt = 6.99/233 per field (ASSUMPTION).
dt = 6.99 / 233
T1, T2 = 186 * dt, 31 * dt
sG = abs(S["G"] - S["G/co"]) / np.sqrt(1 / T1 + 1 / T2)
samples.append(("G (disjoint spectra windows, assumed dt)", sG))
pr(f"G: T1={T1:.2f}, T2={T2:.2f} (assumed) -> s = |diff|/sqrt(1/T1+1/T2) = {sG:.4f}")
dt2 = 6.99 / 186  # alternative: spectra window = profile window
pr(f"G: alternative dt = 6.99/186 (spectra window = profile window): T1={186 * dt2:.2f}, T2={31 * dt2:.2f} -> "
   f"s = {abs(S['G'] - S['G/co']) / np.sqrt(1 / (186 * dt2) + 1 / (31 * dt2)):.4f}")

# C, C-L, C-LL: if no length effect, var(P) = s^2/(T*L/15)
for c in ["C-L", "C-LL"]:
    Te = lambda k: NEW[k][2] * NEW[k][3] / 15
    sc = abs(pk[c]["P"] - pk["C"]["P"]) / np.sqrt(1 / Te("C") + 1 / Te(c))
    samples.append((c + " - C (assumes no length effect)", sc))
    pr(f"{c} - C: s = {sc:.4f} (effective T*L/15R: C {Te('C'):.1f}, {c} {Te(c):.1f})")

pr("\n## 6. time-averaging scale s (sigma_P = s / sqrt(T u_tau/R), L = 15R)")
for nm, s in samples:
    pr(f"  {nm}: s = {s:.4f}")
ss = np.array([s for _, s in samples])
s_rms = np.sqrt(np.mean(ss ** 2))
# one-sided 95% upper bound on s.  C-L - C and C-LL - C share C, so they are correlated:
# rho = 1/sqrt((1+Tc/TL)(1+Tc/TLL)); sum of normalized squares ~ chi2_4 + (1+rho) chi2_1 + (1-rho) chi2_1 (independent terms).
Te = lambda k: NEW[k][2] * NEW[k][3] / 15
rho = 1 / np.sqrt((1 + Te("C") / Te("C-L")) * (1 + Te("C") / Te("C-LL")))
zz = np.random.default_rng(0).normal(size=(2_000_000, 6)) ** 2
Q = zz[:, :4].sum(1) + (1 + rho) * zz[:, 4] + (1 - rho) * zz[:, 5]
chi2_lo = np.quantile(Q, 0.05)
s_up = np.sqrt(len(ss) * s_rms ** 2 / chi2_lo)
pr(f"  corr(C-L - C, C-LL - C) = {rho:.4f}; 5% quantile of chi2_4+(1+rho)chi2_1+(1-rho)chi2_1 = {chi2_lo:.3f} "
   f"(independent chi2_6 would give 1.635)")
pr(f"  pooled rms s = {s_rms:.4f}  (N={len(ss)}), 95% upper s = {s_up:.4f}")

# ---------- 7. fits with error bars ----------
Re = np.array([NEW[c][1] for c in "BCDEFG"])
P = np.array([pk[c]["P"] for c in "BCDEFG"])
T = np.array([NEW[c][2] for c in "BCDEFG"])
SIG_PK = 0.004   # peak-interpolation error bound from prior record's synthetic test
GRID = abs(pk["C-FY"]["P"] - pk["C"]["P"])
X = {"log": lambda r: np.c_[np.ones_like(r), np.log(r)],
     "inv4": lambda r: np.c_[np.ones_like(r), -r ** -0.25]}


def wfit(law, idx, sig):
    A = X[law](Re[idx])
    W = 1 / sig[idx] ** 2
    cov = np.linalg.inv(A.T @ (A * W[:, None]))
    p = cov @ (A.T @ (W * P[idx]))
    chi2 = float(np.sum(W * (P[idx] - A @ p) ** 2))
    return p, cov, chi2


def pred(law, p, cov, r):
    a = X[law](np.atleast_1d(np.float64(r)))
    return a @ p, np.sqrt(np.einsum("ij,jk,ik->i", a, cov, a))


def hrow(law, idx, sig, r):
    """row h (length 6) with prediction at r = h @ P for the weighted fit on idx; data cov = diag(sig^2)."""
    A = X[law](Re[idx])
    W = 1 / sig[idx] ** 2
    cov = np.linalg.inv(A.T @ (A * W[:, None]))
    h = np.zeros(6)
    h[idx] = (X[law](np.atleast_1d(np.float64(r))) @ cov @ (A.T * W))[0]
    return h


def lvar(q, sig):
    return float(np.sum(q ** 2 * sig ** 2))


E6 = np.eye(6)


scen = {
    "S1 time(pooled s)+peak": np.sqrt((s_rms / np.sqrt(T)) ** 2 + SIG_PK ** 2),
    "S2 time(95% s)+peak": np.sqrt((s_up / np.sqrt(T)) ** 2 + SIG_PK ** 2),
    "S2b S2 + independent 0.025/case (current-vs-2021 scale)": np.sqrt((s_up / np.sqrt(T)) ** 2 + SIG_PK ** 2 + 0.025 ** 2),
    "S3 S2 + independent grid 0.077/case": np.sqrt((s_up / np.sqrt(T)) ** 2 + SIG_PK ** 2 + GRID ** 2),
}
# A grid offset common to all cases shifts a and c only: residuals, z and chi2 unchanged (checked below).
pr("\n## 7. error bars per case (sigma_P) and fits")
pr("case Re T: " + "  ".join(f"{c}:{r:.0f}/{t}" for c, r, t in zip("BCDEFG", Re, T)))
for nm, sg in scen.items():
    pr(f"\n# {nm}: sigma = " + " ".join(f"{c}:{v:.4f}" for c, v in zip("BCDEFG", sg)))
    for law in ["log", "inv4"]:
        p, cov, chi2 = wfit(law, np.arange(4), sg)
        m, sm = pred(law, p, cov, Re[4:])
        z = (P[4:] - m) / np.sqrt(sm ** 2 + sg[4:] ** 2)
        pr(f"  B-E {law:4s}: p=({p[0]:.4f},{p[1]:.4f}) chi2/2dof={chi2:.2f} | F pred {m[0]:.4f}+-{sm[0]:.4f} obs {P[4]:.4f} z={z[0]:+.1f} "
           f"| G pred {m[1]:.4f}+-{sm[1]:.4f} obs {P[5]:.4f} z={z[1]:+.1f}")
    for law in ["log", "inv4"]:
        p, cov, chi2 = wfit(law, np.arange(6), sg)
        pr(f"  B-G {law:4s}: p=({p[0]:.4f},{p[1]:.4f}) chi2/4dof={chi2:.2f} resid=" +
           " ".join(f"{v:+.3f}" for v in P - X[law](Re) @ p))
    # next case
    for r in [20000, 24000]:
        pl, sl = pred("log", *wfit("log", np.arange(6), sg)[:2], r)
        pi, si = pred("inv4", *wfit("inv4", np.arange(6), sg)[:2], r)
        dd = pl[0] - pi[0]
        # both fits use the same P: propagate the difference row, not sl^2 + si^2
        sp = np.sqrt(lvar(hrow("log", np.arange(6), sg, r) - hrow("inv4", np.arange(6), sg, r), sg))
        req2 = dd / 4  # total sigma such that the two predictions differ by 4 sigma
        sm2 = f"<= {np.sqrt(req2 ** 2 - sl[0] ** 2):.3f}" if req2 > sl[0] else "unreachable (log-pred sigma alone exceeds it)"
        pr(f"  Re_tau={r}: log {pl[0]:.4f}+-{sl[0]:.4f}, inv4 {pi[0]:.4f}+-{si[0]:.4f}, diff {dd:.4f} (+-{sp:.4f}); "
           f"diff = 4 sigma needs total sigma <= {req2:.3f}; measurement sigma {sm2} (log-pred sigma subtracted)")

# ---------- 7b. increments (a common offset cancels) ----------
pr("\n## 7b. increments between cases; slopes b, d from each fit")
sgF, sgG = {k: v[4] for k, v in scen.items()}, {k: v[5] for k, v in scen.items()}
obsFG = P[5] - P[4]
pr(f"observed P(G)-P(F) = {obsFG:.4f}; local slopes dP/dlnRe: " +
   " ".join(f"{a}-{b}:{(P[i + 1] - P[i]) / np.log(Re[i + 1] / Re[i]):.3f}" for i, (a, b) in enumerate(zip("BCDEF", "CDEFG"))))
for nm, sg in scen.items():
    for idx, lab in [(np.arange(4), "B-E"), (np.arange(6), "B-G")]:
        pl_, cl_, _ = wfit("log", idx, sg)
        pi_, ci_, _ = wfit("inv4", idx, sg)
        incL = lambda r1, r2: pl_[1] * np.log(r2 / r1)
        incI = lambda r1, r2: pi_[1] * (r1 ** -0.25 - r2 ** -0.25)
        sFG = np.sqrt(sg[4] ** 2 + sg[5] ** 2)
        g20L, g20I = incL(Re[5], 20000), incI(Re[5], 20000)
        g24L, g24I = incL(Re[5], 24000), incI(Re[5], 24000)
        # z with full variance of obs - pred: (e_G - e_F) - (h(G) - h(F)), incl. slope error and shared data
        eFG = E6[5] - E6[4]
        sz = {law: np.sqrt(lvar(eFG - (hrow(law, idx, sg, Re[5]) - hrow(law, idx, sg, Re[4])), sg)) for law in ["log", "inv4"]}
        pr(f"  {nm[:3]} {lab}: F->G pred log {incL(Re[4], Re[5]):.3f} (+-{np.sqrt(cl_[1, 1]) * np.log(Re[5] / Re[4]):.3f}) "
           f"inv4 {incI(Re[4], Re[5]):.3f} (+-{np.sqrt(ci_[1, 1]) * (Re[4] ** -0.25 - Re[5] ** -0.25):.3f}); obs {obsFG:.3f}+-{sFG:.3f} "
           f"-> z log {(obsFG - incL(Re[4], Re[5])) / sz['log']:+.1f} (sigma {sz['log']:.3f}), "
           f"inv4 {(obsFG - incI(Re[4], Re[5])) / sz['inv4']:+.1f} (sigma {sz['inv4']:.3f}) | "
           f"G->20000 log {g20L:.3f} inv4 {g20I:.3f} diff {g20L - g20I:.3f}; G->24000 diff {g24L - g24I:.3f}")

# ---------- 8. controls ----------
pr("\n## 7c. leave-one-out B-G chi2 (3 dof; S1 | S2 sigma) and C replaced by C-L / C-LL / C(2021) (S2)")
sg1, sg = scen["S1 time(pooled s)+peak"], scen["S2 time(95% s)+peak"]
for k in range(6):
    idx = np.delete(np.arange(6), k)
    pr(f"  drop {'BCDEFG'[k]}: log chi2={wfit('log', idx, sg1)[2]:.2f} | {wfit('log', idx, sg)[2]:.2f}   "
       f"inv4 chi2={wfit('inv4', idx, sg1)[2]:.2f} | {wfit('inv4', idx, sg)[2]:.2f}")
for nm in ["S1 time(pooled s)+peak", "S2 time(95% s)+peak"]:
    idx = np.arange(1, 6)
    p, cov, c2 = wfit("inv4", idx, scen[nm])
    m, sm = pred("inv4", p, cov, np.array([20000.0, 24000.0]))
    pl_, cl_, c2l = wfit("log", np.arange(5), scen[nm])
    ml, sl = pred("log", pl_, cl_, np.array([20000.0, 24000.0]))
    pr(f"  {nm[:2]} inv4 on C-G: p=({p[0]:.4f},{p[1]:.4f}) chi2(3dof)={c2:.2f} -> P(20000)={m[0]:.4f}+-{sm[0]:.4f}, P(24000)={m[1]:.4f}+-{sm[1]:.4f}; "
       f"log on B-F: p=({pl_[0]:.4f},{pl_[1]:.4f}) chi2(3dof)={c2l:.2f}, P(G) pred {pred('log', pl_, cl_, Re[5])[0][0]:.4f} -> P(20000)={ml[0]:.4f}+-{sl[0]:.4f}, P(24000)={ml[1]:.4f}")
pr("  (chi2_{0.95} with 3 dof = 7.815)")
P0, Re0, T0 = P.copy(), Re.copy(), T.copy()
ALT = {"C-L": NEW["C-L"], "C-LL": NEW["C-LL"], "C(2021)": LEGACY["C(2021)"]}
for alt, (_, re_a, T_a, *_r) in ALT.items():
    # replace C's peak, Re_tau and averaging time (C-L, C-LL: T * L_z/15R) by the alternative case's own values
    P[1], Re[1], T[1] = pk[alt]["P"], re_a, (Te(alt) if alt in NEW else T_a)
    sga = np.sqrt((s_up / np.sqrt(T)) ** 2 + SIG_PK ** 2)
    pr(f"  C:=({alt}: P={P[1]:.4f} Re={Re[1]:.1f} T_eff={T[1]:.1f}): S2 log chi2(4dof)={wfit('log', np.arange(6), sga)[2]:.2f}  "
       f"inv4 chi2={wfit('inv4', np.arange(6), sga)[2]:.2f}")
P[:], Re[:], T[:] = P0, Re0, T0

# ---------- 7d. case-dependent grid bias: model bias = k * dy_peak^p, calibrated on C vs C-FY ----------
pr("\n## 7d. grid-bias model bias_i = k dy_i^p (dy = dy+ at peak), k from C - C-FY; P_corr = P - bias; S2 sigma")
dyv = np.array([pk[c]["dy"] for c in "BCDEFG"])
sg = scen["S2 time(95% s)+peak"]
for pw in [0, 1, 2, 4]:  # pw = 0: no correction (baseline)
    if pw:
        k = (pk["C"]["P"] - pk["C-FY"]["P"]) / (pk["C"]["dy"] ** pw - pk["C-FY"]["dy"] ** pw)
        bias = k * dyv ** pw
    else:
        bias = np.zeros(6)
    P[:] = P0 - bias
    s_ = f"  p={pw}: bias " + " ".join(f"{c}:{b:.3f}" for c, b in zip("BCDEFG", bias)) + f" (spread {np.ptp(bias):.3f})"
    for law in ["log", "inv4"]:
        p, cov, c2 = wfit(law, np.arange(4), sg)
        m, sm = pred(law, p, cov, Re[4:])
        z = (P[4:] - m) / np.sqrt(sm ** 2 + sg[4:] ** 2)
        s_ += f" | {law}: z F {z[0]:+.2f} G {z[1]:+.2f}, B-G chi2/4 {wfit(law, np.arange(6), sg)[2]:.1f}"
    pr(s_)
P[:] = P0

# ---------- 7e. precision needed at the next case, anchored on G (common offsets cancel) ----------
pr("\n## 7e. next case: predicted increment P(Re)-P(G) from B-G slopes; sigma needed for diff = 4 sigma and = 2 sigma")
for r in [20000, 24000]:
    for nm in ["S1 time(pooled s)+peak", "S2 time(95% s)+peak"]:
        sg = scen[nm]
        pl_ = wfit("log", np.arange(6), sg)[0]
        pi_ = wfit("inv4", np.arange(6), sg)[0]
        iL, iI = pl_[1] * np.log(r / Re[5]), pi_[1] * (Re[5] ** -0.25 - r ** -0.25)
        dd = iL - iI
        s_use = s_rms if nm.startswith("S1") else s_up
        res = []
        for nsig in (4, 2):
            req = dd / nsig
            sn = req ** 2 - sg[5] ** 2 - SIG_PK ** 2
            if sn > 0:
                res.append(f"diff={nsig}sig: sigma(inc)<={req:.3f}, new-case time sigma<={np.sqrt(sn):.3f} -> T u_tau/R >= {(s_use / np.sqrt(sn)) ** 2:.1f}")
            else:
                res.append(f"diff={nsig}sig: sigma(inc)<={req:.3f} < sigma_G={sg[5]:.3f}: not reachable without longer G averaging")
        pr(f"  Re={r} {nm[:2]}: [measurement only: sigma(P_new - P_G)] inc log {iL:.3f} inv4 {iI:.3f} diff {dd:.3f}; " + "; ".join(res))
        # predictive: law prediction anchored on G, pred = P_G + (h(r) - h(G)) P, h from B-G fit incl. G;
        # var(P_new - pred) = sigma_new^2 + var(pred) (slope error and G-in-fit covariance included)
        I6 = np.arange(6)
        q = {law: E6[5] + hrow(law, I6, sg, r) - hrow(law, I6, sg, Re[5]) for law in ["log", "inv4"]}
        vp = {law: lvar(q[law], sg) for law in q}
        sdd = np.sqrt(lvar(q["log"] - q["inv4"], sg))
        res = []
        for nsig in (4, 2):
            req = dd / nsig
            sn = req ** 2 - max(vp.values()) - SIG_PK ** 2
            res.append(f"diff={nsig}sig: new-case time sigma<={np.sqrt(sn):.3f} -> T u_tau/R >= {(s_use / np.sqrt(sn)) ** 2:.1f}"
                       if sn > 0 else f"diff={nsig}sig: not reachable (pred sigma {np.sqrt(max(vp.values())):.3f} > {req:.3f})")
        pr(f"           [predictive] sigma(pred) log {np.sqrt(vp['log']):.4f} inv4 {np.sqrt(vp['inv4']):.4f}; "
           f"sigma(diff of the two predictions) {sdd:.4f}; using the larger sigma(pred): " + "; ".join(res))

pr("\n## 8. controls")
for law in ["log", "inv4"]:
    c0 = wfit(law, np.arange(6), sg)[2]
    P -= 0.0767
    c1 = wfit(law, np.arange(6), sg)[2]
    P += 0.0767
    pr(f"  common offset -0.0767 on all cases, {law}: chi2 {c0:.4f} -> {c1:.4f}")
# (a) noise-free data from each law: fit recovers it, chi2 ~ 0; other law gives chi2 under S1 sigma
sg = scen["S1 time(pooled s)+peak"]
for gen in ["log", "inv4"]:
    p0, _, _ = wfit(gen, np.arange(4), sg)
    Pg = X[gen](Re) @ p0
    for law in ["log", "inv4"]:
        A = X[law](Re)
        W = 1 / sg ** 2
        cov = np.linalg.inv(A.T @ (A * W[:, None]))
        p = cov @ (A.T @ (W * Pg))
        pr(f"  data from {gen}, fit {law}: chi2(B-G)={np.sum(W * (Pg - A @ p) ** 2):.3g}")
# (b) Monte Carlo: synthetic data from each B-G law + Gaussian noise (S1, S2); how often chi2 picks the generator
rng = np.random.default_rng(1)
for nm in ["S1 time(pooled s)+peak", "S2 time(95% s)+peak"]:
    sg = scen[nm]
    for gen in ["log", "inv4"]:
        p0, _, _ = wfit(gen, np.arange(6), sg)
        Pg = X[gen](Re) @ p0
        hit = 0
        for _ in range(4000):
            Pn = Pg + rng.normal(0, sg)
            c2 = {}
            for law in ["log", "inv4"]:
                A = X[law](Re)
                W = 1 / sg ** 2
                p = np.linalg.solve(A.T @ (A * W[:, None]), A.T @ (W * Pn))
                c2[law] = np.sum(W * (Pn - A @ p) ** 2)
            hit += c2[gen] < c2["inv4" if gen == "log" else "log"]
        pr(f"  MC {nm}, generator {gen}: chi2 picks generator in {hit / 4000:.3f} of 4000")

pr("\n## sha256")
for k, v in sha.items():
    pr(f"  {k} {v}")
print("\n".join(out))
