"""Generate a finite admissible configuration (floating point heuristic, NOT part of the proof;
check_cfg.py checks the output exactly).

1. HCP, c/a = 1.632763305, scaled so that its minimal distance is d*(1+1e-6); centre atom
   removed; every point p moved radially outward: p -> p + c p/|p|  (this never decreases a
   distance, see the record).  Points with |p| + c <= RM are kept.
2. Points with |x| <= RF are relaxed (penalty method, L-BFGS-B) to lower
   E0 = sum V(|x|), V = r^-12 - 2 r^-6, under |x| >= d, |x - y| >= d; the others stay fixed.
3. All coordinates are rounded to integers in units 1/DEN and written to OUT.json.

Usage: python gen_cfg.py D C RF RM OUT.json     e.g.  python gen_cfg.py 0.98 0.01 3.2 14 cfg-0.98.json
"""
import json
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

DEN = 10 ** 9
G = 1.632763305


def hcp(rmax):
    n = int(1.2 * rmax) + 2
    i, j, k = [x.ravel() for x in np.meshgrid(*(np.arange(-n, n + 1),) * 3, indexing="ij")]
    A = np.stack([i + j / 2, np.sqrt(3) / 2 * j, G * k], 1)
    B = np.stack([i + j / 2 + 0.5, np.sqrt(3) / 2 * (j + 1 / 3), G * (k + 0.5)], 1)
    P = np.vstack([A, B])
    s = np.linalg.norm(P, axis=1)
    return P[(s > 0) & (s <= rmax)] / min(1.0, np.sqrt(1 / 3 + G * G / 4))  # min distance 1


def e0(P):
    s = np.einsum("ij,ij->i", P, P)
    return float(np.sum(s ** -6 - 2 * s ** -3))


def fg(z, near, d2, K):
    X = z.reshape(-1, 3)
    s = np.einsum("ij,ij->i", X, X)
    f = np.sum(s ** -6 - 2 * s ** -3)
    g = (2 * (-6 * s ** -7 + 6 * s ** -4))[:, None] * X
    v = np.maximum(0.0, d2 - s)
    f += K * np.sum(v ** 2)
    g += (-4 * K * v)[:, None] * X
    for Y, w in ((X, 0.5), (near, 1.0)):
        D = X[:, None, :] - Y[None, :, :]
        s2 = np.einsum("ijk,ijk->ij", D, D)
        if Y is X:
            np.fill_diagonal(s2, d2 + 1.0)
        v = np.maximum(0.0, d2 - s2)
        f += w * K * np.sum(v ** 2)
        g += np.einsum("ij,ijk->ik", -4 * K * v, D)
    return f, g.ravel()


def relax(X, near, d2, Ks):
    for K in Ks:
        X = minimize(fg, X.ravel(), args=(near, d2, K), jac=True, method="L-BFGS-B",
                     options={"maxiter": 4000}).x.reshape(-1, 3)
    return X


def clean(X, near, d, d2):
    """Drop points (farthest first) until all spacings hold with margin 1e-6 (float)."""
    while True:
        X = relax(X, near, d2, (1e7, 1e9, 1e11))
        s = np.einsum("ij,ij->i", X, X)
        bad = set(np.nonzero(s < (d * (1 + 1e-6)) ** 2)[0])
        for i, j in cKDTree(X).query_pairs(d * (1 + 1e-6)):
            bad.add(i if s[i] > s[j] else j)
        dist, _ = cKDTree(near).query(X)
        bad |= set(np.nonzero(dist < d * (1 + 1e-6))[0])
        if not bad:
            return X
        X = np.delete(X, max(bad, key=lambda i: s[i]), axis=0)


def main():
    d, c, RF, RM = (float(a) for a in sys.argv[1:5])
    out = sys.argv[5]
    P = hcp(RM / d + 2) * d * (1 + 1e-6)
    r = np.linalg.norm(P, axis=1)
    Q = P * (1 + c / r)[:, None]
    Q = Q[r + c <= RM]
    rq = np.linalg.norm(Q, axis=1)
    print(f"shifted HCP: {len(Q)} points, E0 = {e0(Q):.6f}")
    X, F = Q[rq <= RF], Q[rq > RF]
    near = F[np.linalg.norm(F, axis=1) <= RF + 1.5]
    d2 = (d * (1 + 2e-6)) ** 2
    if len(X) == 0:  # no free points: plain (shifted) HCP, used as a control
        X = np.zeros((0, 3))
    else:
        X = relax(X + np.random.default_rng(1).normal(0, 1e-3, X.shape), near, d2, (1e5, 1e7, 1e9, 1e11))
        X = clean(X, near, d, d2)
    allp = np.vstack([X, F])
    print(f"after relaxing {len(X)} free points: E0 = {e0(allp):.6f} (float)")
    json.dump({"d": sys.argv[1], "den": DEN, "c": c, "RF": RF, "RM": RM, "n_free": len(X),
               "points": [[int(round(v * DEN)) for v in p] for p in allp]}, open(out, "w"))


if __name__ == "__main__":
    main()
