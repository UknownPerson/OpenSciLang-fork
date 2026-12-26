"""Independent rebuild of the shell-displacement configurations (record 6cd9, sec. 3).

Points: z in Z^3 with even coordinate sum, x = z/sqrt2, q = |x|^2 in [1, Q], plus 0.
Shell q is mapped to (d0 + h*m_q) x.  Squared distances are exact rationals:
|a z - b w|^2 / 2 = (a^2|z|^2 + b^2|w|^2 - 2ab z.w) / 2.
Checks: (i) exact centre share S/2 (Fraction), (ii) min pair distance over ALL pairs:
float64 brute force over every pair, then exact Fraction test of every pair whose float
squared distance is below d^2 + 1e-6 (float error here is < 1e-11).
usage: python shells.py Q d0 h [d_target] [--no-m4]
"""
import sys
from fractions import Fraction as F
import numpy as np

def build(Q, d0, h, kill=None):
    R = int((2 * Q) ** 0.5) + 1
    pts = {}
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            for c in range(-R, R + 1):
                if (a + b + c) % 2:
                    continue
                n2 = a * a + b * b + c * c
                if 2 <= n2 <= 2 * Q:
                    pts.setdefault(n2 // 2, []).append((a, b, c))
    shells = sorted(pts)
    m = {}
    for q in shells:
        if q == 1:
            m[q] = F(1)
            continue
        cands = [F(0)]
        for p in shells:
            if p >= q:
                break
            D = q - p
            if (D - 1) ** 2 <= 4 * p:
                cands.append(m[p] * F(D - 1, D + 1))
        m[q] = max(cands)
    if kill is not None:
        m[kill] = F(0)
    a = {q: d0 + h * m[q] for q in shells}
    return pts, shells, m, a

def centre_share(pts, shells, a):
    S = F(0)
    for q in shells:
        s = q * a[q] ** 2
        S += len(pts[q]) * (s ** -6 - 2 * s ** -3)
    return S / 2

def min_pairs(pts, shells, a, dt, total_energy=False):
    Z = []; A = []
    for q in shells:
        for z in pts[q]:
            Z.append(z); A.append(a[q])
    Z.append((0, 0, 0)); A.append(F(0))
    Zi = np.array(Z, dtype=np.int64)
    Af = np.array([float(x) for x in A])
    X = Zi * Af[:, None] / np.sqrt(2.0)
    n = len(Z)
    thr = float(dt) ** 2 + 1e-6
    cand = []
    gmin = np.inf
    for i0 in range(0, n, 64):
        blk = X[i0:i0 + 64]
        d2 = ((blk[:, None, :] - X[None, :, :]) ** 2).sum(-1)
        ii, jj = np.nonzero(d2 < thr)
        for i, j in zip(ii + i0, jj):
            if i < j:
                cand.append((i, j))
        d2[np.arange(len(blk)), np.arange(i0, i0 + len(blk))] = np.inf
        gmin = min(gmin, d2.min())
    dt2 = dt * dt
    bad = 0; exact_min = None; ties = 0
    for i, j in cand:
        zi, zj = Z[i], Z[j]
        ai, aj = A[i], A[j]
        n2i = sum(t * t for t in zi); n2j = sum(t * t for t in zj)
        dot = sum(s * t for s, t in zip(zi, zj))
        d2 = (ai * ai * n2i + aj * aj * n2j - 2 * ai * aj * dot) / 2
        if exact_min is None or d2 < exact_min:
            exact_min = d2
        if d2 < dt2:
            bad += 1
        elif d2 == dt2:
            ties += 1
    E = None
    if total_energy:
        groups = {}
        for i in range(n):
            for j in range(i + 1, n):
                zi, zj = Z[i], Z[j]; ai, aj = A[i], A[j]
                n2i = sum(t * t for t in zi); n2j = sum(t * t for t in zj)
                dot = sum(s * t for s, t in zip(zi, zj))
                d2 = (ai * ai * n2i + aj * aj * n2j - 2 * ai * aj * dot) / 2
                groups[d2] = groups.get(d2, 0) + 1
        E = sum(c * (s ** -6 - 2 * s ** -3) for s, c in groups.items())
    return n, len(cand), bad, ties, exact_min, gmin, E

if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    Q = int(args[0]); d0 = F(args[1]); h = F(args[2])
    dt = F(args[3]) if len(args) > 3 else d0
    kill = 4 if "--no-m4" in sys.argv else None
    pts, shells, m, a = build(Q, d0, h, kill)
    nb = sum(len(pts[q]) for q in shells)
    print(f"Q={Q} d0={d0} h={h} target d={dt} shells={len(shells)} neighbours={nb}")
    print("m_q first shells:", {q: str(m[q]) for q in shells[:8]})
    print("max sqrt(q)*m_q <= 1:", all(q * m[q] ** 2 <= 1 for q in shells))
    S2 = centre_share(pts, shells, a)
    print("min centre radius^2 =", float(min(q * a[q] ** 2 for q in shells)))
    print("S/2 exact rational ~ %.15f" % float(S2), " S/2 < -8.617:", S2 < F(-8617, 1000))
    n, nc, bad, ties, emin, gmin, E = min_pairs(pts, shells, a, dt, total_energy=(nb < 2000))
    print(f"points incl. centre={n}, pairs={n*(n-1)//2}, float-candidates={nc}")
    print(f"exact: pairs shorter than d = {bad}, pairs exactly d = {ties}, "
          f"min d^2 among candidates = {emin} (~{float(emin) if emin is not None else None}), float global min d^2 = {gmin:.12f}")
    if E is not None:
        print("total E ~ %.12f, E/N ~ %.12f" % (float(E), float(E / n)))
    print("VERDICT:", "spacing OK" if bad == 0 else "SPACING VIOLATED")
