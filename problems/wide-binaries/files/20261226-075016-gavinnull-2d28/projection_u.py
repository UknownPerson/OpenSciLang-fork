"""Projection-only distribution of u = v_perp / sqrt(G M / s) for Newtonian two-body orbits.

Gap 1 of topic wide-binaries. No measurement noise, no companions, no selection.
Pipeline per system: orbital elements -> 3D relative position/velocity (Kepler solver)
-> sky-plane offsets (arcsec) and proper-motion difference (mas/yr) at distance d
-> reconstruct s (au) and v_perp (km/s) from the observables -> u.

Run:  python projection_u.py            (numpy, scipy; ~1 min)
Writes u_quantiles.csv and u_hist.csv next to this script.
"""
import csv
import os

import numpy as np
from scipy.integrate import solve_ivp

GM_SUN = 1.32712440018e20          # m^3 s^-2 (IAU 2015 nominal GM_sun to this precision)
AU = 1.495978707e11                # m (IAU 2012)
YR = 365.25 * 86400.0              # s (Julian year)
K = AU / YR / 1e3                  # km/s per (au/yr) = 4.740470...
OUT = os.path.dirname(os.path.abspath(__file__))


def v_circ_kms(m_msun, r_au):
    """Newtonian circular speed sqrt(G M / r) in km/s."""
    return np.sqrt(GM_SUN * m_msun / (r_au * AU)) / 1e3


def kepler_E(M, e, tol=1e-13):
    E = M + 0.85 * e * np.sign(np.sin(M))
    for _ in range(100):
        f = E - e * np.sin(E) - M
        dE = f / (1 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < tol:
            break
    assert np.max(np.abs(E - e * np.sin(E) - M)) < 1e-10
    return E


def rot(i, Om, om):
    """Columns: unit vectors P, Q of the orbit plane in sky frame (x, y on sky; z along line of sight)."""
    cO, sO, co, so, ci, si = np.cos(Om), np.sin(Om), np.cos(om), np.sin(om), np.cos(i), np.sin(i)
    P = np.stack([cO * co - sO * so * ci, sO * co + cO * so * ci, so * si])
    Q = np.stack([-cO * so - sO * co * ci, -sO * so + cO * co * ci, co * si])
    return P, Q


def state(m, a, e, i, Om, om, M):
    """Relative position (au) and velocity (km/s) of star 2 w.r.t. star 1 in the sky frame."""
    E = kepler_E(M, e)
    n = v_circ_kms(m, a) / a                       # (km/s)/au -> angular rate scale
    xp = a * (np.cos(E) - e)
    yp = a * np.sqrt(1 - e**2) * np.sin(E)
    edot = n / (1 - e * np.cos(E))
    vxp = -a * np.sin(E) * edot
    vyp = a * np.sqrt(1 - e**2) * np.cos(E) * edot
    P, Q = rot(i, Om, om)
    return xp * P + yp * Q, vxp * P + vyp * Q


def observe_and_u(r, v, d_pc, m_est, d_est_pc=None):
    """Convert to Gaia-like observables, then back to s, v_perp and u.
    r: au, v: km/s, d_pc: true distance. d_est_pc: distance used in the reconstruction."""
    if d_est_pc is None:
        d_est_pc = d_pc
    dpos_arcsec = r[:2] / d_pc                      # small-angle tangent-plane offsets
    dmu_masyr = v[:2] / (K * d_pc) * 1e3            # mas/yr
    s_au = np.hypot(*dpos_arcsec) * d_est_pc
    vperp = np.hypot(*dmu_masyr) / 1e3 * K * d_est_pc
    return vperp / v_circ_kms(m_est, s_au), s_au, vperp


def controls(rng):
    lines = []
    n = 1000
    m = rng.uniform(0.2, 3.0, n)            # Msun
    a = 10 ** rng.uniform(2, 5, n)          # au
    d = rng.uniform(10, 300, n)             # pc
    Om, ph = rng.uniform(0, 2 * np.pi, (2, n))
    r, v = state(m, a, np.zeros(n), np.zeros(n), Om, np.zeros(n), ph)
    u, s, _ = observe_and_u(r, v, d, m)
    lines.append(f"A face-on circular, {n} random (M,a,d,Omega,phase): max|u-1| = {np.max(np.abs(u-1)):.2e}, "
                 f"max|s/a-1| = {np.max(np.abs(s/a-1)):.2e}")
    u4, _, _ = observe_and_u(r, v, d, 4 * m)
    lines.append(f"B M_est = 4 M_true: max|u-0.5| = {np.max(np.abs(u4-0.5)):.2e}")
    ud, _, _ = observe_and_u(r, v, d, m, d_est_pc=1.1 * d)
    lines.append(f"B' d_est = 1.1 d (M fixed): mean u = {ud.mean():.6f}, expected 1.1**1.5 = {1.1**1.5:.6f}")
    # independent check of the Kepler solver: direct N-body integration of the relative orbit
    m1, a1, e1, i1, Om1, om1, M0 = 1.3, 2000.0, 0.7, 1.1, 0.4, 2.2, 0.3
    r0, v0 = state(m1, a1, e1, i1, Om1, om1, M0)
    mu = GM_SUN * m1 / AU**3 * YR**2                # au^3/yr^2
    P_yr = 2 * np.pi * np.sqrt(a1**3 / mu)
    t = 0.37 * P_yr
    sol = solve_ivp(lambda _t, y: np.r_[y[3:], -mu * y[:3] / np.linalg.norm(y[:3])**3],
                    (0, t), np.r_[r0, v0 / K], method="DOP853", rtol=1e-12, atol=1e-12)
    r1, v1 = state(m1, a1, e1, i1, Om1, om1, M0 + 2 * np.pi * 0.37)
    lines.append(f"A' N-body vs Kepler after 0.37 P (e=0.7, i=1.1): |dr|/a = "
                 f"{np.linalg.norm(sol.y[:3, -1]-r1)/a1:.1e}, |dv|/v = "
                 f"{np.linalg.norm(sol.y[3:, -1]*K-v1)/np.linalg.norm(v1):.1e}")
    return lines


def sample(rng, n, e_dist, phase="time"):
    cosi = rng.uniform(-1, 1, n)                    # isotropic orientation
    i = np.arccos(cosi)
    Om, om = rng.uniform(0, 2 * np.pi, (2, n))
    if e_dist == "circular":
        e = np.zeros(n)
    elif e_dist == "uniform":
        e = rng.uniform(0, 1, n)
    elif e_dist == "thermal":
        e = np.sqrt(rng.uniform(0, 1, n))           # f(e) = 2e
    e = np.minimum(e, 0.999)
    if phase == "time":
        M = rng.uniform(0, 2 * np.pi, n)            # random observing epoch
    else:                                           # uniform true anomaly (not a random epoch)
        nu = rng.uniform(0, 2 * np.pi, n)
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
        M = np.mod(E - e * np.sin(E), 2 * np.pi)
    m = rng.uniform(0.2, 3.0, n)
    a = 10 ** rng.uniform(2, 5, n)
    d = rng.uniform(10, 300, n)
    r, v = state(m, a, e, i, Om, om, M)
    u, _, _ = observe_and_u(r, v, d, m)
    return u


def circular_analytic_grid(ng=3000):
    """u(i, phi) = sqrt(1 - sin^2 i cos^2 phi) * (1 - sin^2 i sin^2 phi)^(1/4), midpoint grid in (cos i, phi)."""
    c = (np.arange(ng) + 0.5) / ng
    ph = (np.arange(ng) + 0.5) / ng * (np.pi / 2)
    s2 = (1 - c**2)[:, None]
    u = np.sqrt(1 - s2 * np.cos(ph)**2) * (1 - s2 * np.sin(ph)**2) ** 0.25
    return u.ravel()


QS = [0.05, 0.16, 0.5, 0.84, 0.95, 0.99]


def summarize(u):
    q = np.quantile(u, QS)
    return list(q) + [np.mean(u > 1), np.mean(u > 1.2), u.max()]


def main():
    for line in controls(np.random.default_rng(20261226)):
        print(line)
    print()
    N = 1_000_000
    rows = []
    hist_bins = np.arange(0, 1.52, 0.02)
    hists = {}
    ug = circular_analytic_grid()
    rows.append(["circular analytic grid", "-", len(ug)] + summarize(ug))
    for e_dist, phase in [("circular", "time"), ("thermal", "time"), ("uniform", "time"), ("thermal", "trueanom")]:
        for seed in (1, 2, 3):
            u = sample(np.random.default_rng(seed), N, e_dist, phase)
            rows.append([f"{e_dist} e, phase={phase}", seed, N] + summarize(u))
            if seed == 1:
                hists[f"{e_dist}_{phase}"] = np.histogram(u, hist_bins)[0]
    hdr = ["config", "seed", "N"] + [f"q{int(q*100):02d}" for q in QS] + ["frac_u>1", "frac_u>1.2", "max_u"]
    with open(os.path.join(OUT, "u_quantiles.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(hdr)
        for r in rows:
            w.writerow(r[:3] + [f"{x:.5f}" for x in r[3:]])
    with open(os.path.join(OUT, "u_hist.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["u_lo", "u_hi"] + list(hists))
        for k in range(len(hist_bins) - 1):
            w.writerow([f"{hist_bins[k]:.2f}", f"{hist_bins[k+1]:.2f}"] + [h[k] for h in hists.values()])
    print(",".join(hdr))
    for r in rows:
        print(",".join(str(x) for x in r[:3]) + "," + ",".join(f"{x:.4f}" for x in r[3:]))
    print(f"\nsqrt(2) = {np.sqrt(2):.4f} (bound-orbit upper limit of u)")


if __name__ == "__main__":
    main()
