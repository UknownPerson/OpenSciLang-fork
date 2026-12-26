"""Heuristic search (floating point, NOT part of any proof) for a finite point set Q,
0 not in Q, with |x| >= d for x in Q and |x - y| >= d for x != y in Q, making the energy
of the atom at 0,  E0 = sum_{x in Q} V(|x|),  V(r) = r^-12 - 2 r^-6,  as low as possible.

Start: FCC points q*(i,j,k), i+j+k even (nearest neighbour q*sqrt2 >= d), centre at the
lattice point 0.  Points with 0 < |p| <= RF are free; points with RF < |p| <= RM stay fixed.
Optionally extra free points are inserted at random into holes (useful for small d).
Free points are relaxed by a penalty method (L-BFGS-B), then rounded to integers in
units 1/DEN.  verify_local.py checks the result exactly; only that check counts.

Usage: python local_search.py D OUT.json [starts] [seed]
  e.g. python local_search.py 0.684 cfg-0.684.json 4 1
"""
import json
import math
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

DEN = 10 ** 9
RF, RM = 2.2, 12.0
Q_OPT = Fraction(6868, 10000)          # q*sqrt2 = 0.97129, close to the FCC/HCP optimum


def lattice(q, rmax):
    n = int(rmax / q) + 1
    r = np.arange(-n, n + 1)
    i, j, k = np.meshgrid(r, r, r, indexing="ij")
    m = ((i + j + k) % 2 == 0)
    p = np.stack([i[m], j[m], k[m]], 1)
    n2 = np.einsum("ij,ij->i", p, p)
    return p, n2


def energy_and_grad(z, near, d2, K):
    X = z.reshape(-1, 3)
    s = np.einsum("ij,ij->i", X, X)
    f = np.sum(s ** -6 - 2 * s ** -3)
    g = (2 * (-6 * s ** -7 + 6 * s ** -4))[:, None] * X
    v = np.maximum(0.0, d2 - s)
    f += K * np.sum(v ** 2)
    g += (-4 * K * v)[:, None] * X
    # free-free pairs (each counted once: weight 1/2 on the double sum) and free-fixed pairs;
    # in both cases d f / d x_i = sum_j -4 K v_ij (x_i - y_j)
    for Y, w in ((X, 0.5), (near, 1.0)):
        D = X[:, None, :] - Y[None, :, :]
        s2 = np.einsum("ijk,ijk->ij", D, D)
        if Y is X:
            np.fill_diagonal(s2, d2 + 1.0)
        v = np.maximum(0.0, d2 - s2)
        f += w * K * np.sum(v ** 2)
        g += np.einsum("ij,ijk->ik", -4 * K * v, D)
    return f, g.ravel()


def relax(X, near, d2):
    for K in (1e3, 1e5, 1e7, 1e9, 1e11):
        res = minimize(energy_and_grad, X.ravel(), args=(near, d2, K), jac=True,
                       method="L-BFGS-B", options={"maxiter": 5000})
        X = res.x.reshape(-1, 3)
    return X


def one_start(d, q, rng, insert):
    p, n2 = lattice(float(q), RM)
    qf = float(q)
    free = p[(n2 > 0) & (n2 * qf * qf <= RF ** 2)] * qf
    fixed_int = p[(n2 * qf * qf > RF ** 2) & (n2 * qf * qf <= RM ** 2)]
    fixed = fixed_int * qf
    near = fixed[np.einsum("ij,ij->i", fixed, fixed) <= (RF + 1.5) ** 2]
    d2 = (d * (1 + 2e-6)) ** 2
    X = free + rng.normal(0, 0.02, free.shape)
    X = relax(X, near, d2)
    for _ in range(insert):
        cand = rng.uniform(-RF, RF, (20000, 3))
        c2 = np.einsum("ij,ij->i", cand, cand)
        cand = cand[(c2 <= RF ** 2) & (c2 >= 0.85)]
        added = 0
        for x in cand:
            Y = np.vstack([X, near, np.zeros((1, 3))])
            if np.min(np.einsum("ij,ij->i", Y - x, Y - x)) >= d2 * 1.02:
                X = np.vstack([X, x])
                added += 1
        if added == 0:
            break
        X = relax(X, near, d2)
    s = np.einsum("ij,ij->i", X, X)
    X = X[s ** -6 - 2 * s ** -3 < 0]                   # drop free points with V > 0
    e_fixed = float(np.sum((fixed ** 2).sum(1) ** -6 - 2 * (fixed ** 2).sum(1) ** -3))
    s = np.einsum("ij,ij->i", X, X)
    return float(np.sum(s ** -6 - 2 * s ** -3)) + e_fixed, X


def main():
    d = float(sys.argv[1])
    out = sys.argv[2]
    starts = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    q = Q_OPT
    if 2 * q * q < Fraction(sys.argv[1]) ** 2:          # lattice must respect the spacing
        q = Fraction(math.isqrt(int(Fraction(sys.argv[1]) ** 2 / 2 * 10 ** 12)) + 1, 10 ** 6)
    assert 2 * q * q >= Fraction(sys.argv[1]) ** 2
    best = None
    for t in range(starts):
        insert = 0 if t % 2 == 0 else 3
        e, X = one_start(d, q, rng, insert)
        print(f"start {t} (insert rounds {insert}): E0 ~ {e:.6f}, free points {len(X)}")
        if best is None or e < best[0]:
            best = (e, X)
    e, X = best
    cfg = {"d": sys.argv[1], "den": DEN, "q": [q.numerator, q.denominator],
           "fixed_r_gt": RF, "fixed_r_le": RM,
           "free": [[int(round(v * DEN)) for v in x] for x in X], "float_E0": e}
    with open(out, "w") as fh:
        json.dump(cfg, fh)
    print(f"best E0 ~ {e:.6f} (float) -> {out}")


if __name__ == "__main__":
    main()
