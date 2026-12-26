#!/usr/bin/env python3
"""Dual of the two-point LP bound (floating-point search for a dual measure).

rho = sum_i w_i sigma_{r_i} + (tau / 4 pi) * 1{|x| > R} dx, sigma_r = uniform probability measure on |x| = r.
Fourier transform of delta_0 + rho, away from xi = 0 (where the background adds a positive point mass):
    F(k) = 1 + sum_i w_i sin(k r_i)/(k r_i) - tau (sin kR - kR cos kR)/k^3,  F(0) = 1 + sum w - tau R^3/3.
Value  E = (1/2) [ sum_i w_i V(r_i) + tau (R^-9/9 - 2 R^-3/3) ].
LP: minimise E over w >= 0, tau >= 0 subject to F(k_m) >= 0 on a k grid.
"""
import argparse, json, sys
import numpy as np
from scipy.optimize import linprog


def V(r):
    return r ** -12 - 2 * r ** -6


def sinc_m(k, r):
    x = np.outer(k, r)
    out = np.ones_like(x)
    nz = x != 0
    out[nz] = np.sin(x[nz]) / x[nz]
    return out


def ball(k, R):
    k = np.asarray(k, float)
    out = np.full(k.shape, R ** 3 / 3)
    x = k * R
    big = x > 1e-3
    out[big] = (np.sin(x[big]) - x[big] * np.cos(x[big])) / k[big] ** 3
    sm = ~big
    out[sm] = R ** 3 * (1 / 3 - x[sm] ** 2 / 30)
    return out


def solve(R, h, rmin, kmax, dk, verbose=False, kcheck=None, rounds=30):
    """LP on a coarse k grid [0, kmax] step dk, then exchange: add the local minima of F on a fine grid
    up to kcheck where F < 0, until F >= -1e-9 there."""
    r = np.round(np.arange(rmin, R + 1e-12, h), 10)
    k = np.arange(0, kmax + 1e-12, dk)
    kcheck = kcheck or 4 * kmax
    kf = np.arange(0, kcheck, min(dk, 0.1 * h, 0.05) / 4)
    cost = 0.5 * np.concatenate([V(r), [R ** -9 / 9 - 2 * R ** -3 / 3]])
    bf = ball(kf, R)
    for it in range(rounds):
        A = np.hstack([sinc_m(k, r), -ball(k, R)[:, None]])  # F(k) - 1 = A @ x
        for meth in ("highs-ds", "highs-ipm"):
            res = linprog(cost, A_ub=-A, b_ub=np.ones(len(k)), bounds=[(0, None)] * (len(r) + 1), method=meth)
            if res.status == 0:
                break
        if res.status != 0:
            print("LP failed", res.message, file=sys.stderr)
            if it == 0:
                return None
            break  # keep the last solution; verify_dual.py decides whether it is valid
        x, E = res.x, res.fun
        w, tau = x[:-1], x[-1]
        sel = w > 0
        F = 1 + sinc_m(kf, r[sel]) @ w[sel] - tau * bf
        if verbose:
            print(f"  round {it}: E={res.fun:.6f} min F={F.min():.2e} at {kf[F.argmin()]:.3f}, {len(k)} k points", file=sys.stderr)
        if F.min() >= -1e-6:
            break
        i = np.where((F[1:-1] <= F[:-2]) & (F[1:-1] <= F[2:]) & (F[1:-1] < 0))[0] + 1
        k = np.unique(np.concatenate([k, kf[i]]))
    sel = w > 1e-10
    return dict(R=R, h=h, rmin=rmin, kmax=kmax, dk=dk, kcheck=kcheck, E=float(E), tau=float(tau), mass=float(w.sum()),
                minF_fine=float(F.min()), argminF=float(kf[F.argmin()]),
                shells=[[float(a), float(b)] for a, b in zip(r[sel], w[sel])])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--R", type=float, nargs="+", default=[4.0])
    ap.add_argument("--h", type=float, default=0.005)
    ap.add_argument("--rmin", type=float, default=0.8)
    ap.add_argument("--kmax", type=float, default=60.0)
    ap.add_argument("--dk", type=float, default=0.01)
    ap.add_argument("--kcheck", type=float)
    ap.add_argument("-v", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = []
    for R in a.R:
        s = solve(R, a.h, a.rmin, a.kmax, a.dk, verbose=a.v, kcheck=a.kcheck)
        if s is None:
            continue
        print(f"R={R} h={a.h} kmax={a.kmax} dk={a.dk}: E={s['E']:.6f} tau={s['tau']:.5f} sum w={s['mass']:.4f} "
              f"min F (fine, k<={s['kcheck']}) = {s['minF_fine']:.2e} at k={s['argminF']:.3f}, {len(s['shells'])} shells")
        sys.stdout.flush()
        out.append(s)
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
