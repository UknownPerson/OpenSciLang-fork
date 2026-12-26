"""Section-1 deletion lemma: exact algebra, and a floating sanity test of
S = sum_i (n_i - alpha d_i) <= B N on explicit 3D point sets, with F = Q/q0 and
D = M/q0 taken from the lj-three-harmonic certificate (not a proof; a consistency test).
Usage: python lemma_check.py certificate.json
"""
import json
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

# exact algebra
n, d, B, al = sp.symbols("n d B alpha", real=True)
lhs = n**2 - B * n - n * d - B * (n - al * d - B)
assert sp.expand(lhs - ((n - B) ** 2 + (al * B - n) * d)) == 0
quad = sp.expand(al * ((n - B) ** 2 + (al * B - n) * (n - B / 2) / al))
disc = sp.factor(sp.discriminant(quad, n))
print("alpha * [(n-B)^2 + (alpha B - n)(n - B/2)/alpha] =", sp.collect(quad, n))
print("discriminant in n:", disc, "; at alpha=121/100:", sp.simplify(disc.subs(al, sp.Rational(121, 100))))
print("threshold alpha* = (1+sqrt2)/2 =", sp.N((1 + sp.sqrt(2)) / 2, 12))
Bv, nv, dv = Fr(49, 5), 20, 14
print("alpha=1, B=49/5, n=20, d=14: n-d > B/2:", nv - dv > Bv / 2, " (n-B)^2+(B-n)d =", (nv - Bv) ** 2 + (Bv - nv) * dv)

# section 4 arithmetic (exact): single-shell cubic and the two-class countermodel
u = sp.Symbol("u")
G = sp.expand((2 * u - 1) * (32 * u + 11) * (40 * u + 37))
leg = 249 * sp.legendre(0, u) + 726 * sp.legendre(1, u) + 1312 * sp.legendre(2, u) + 1024 * sp.legendre(3, u)
print("G = 249P0+726P1+1312P2+1024P3:", sp.expand(G - leg) == 0, " G(1)/249 =", sp.Rational(G.subs(u, 1), 249))
Bb, al2 = Fr(49, 5), Fr(121, 100)
Nc = 19000 * 20 + 800
SA = 380000 * 19 + 800 * 400
SJ = 800 * 399
P3h = Fr(-7, 16)
floor_all = 380000 * (19 - 19 * 18) + 800 * 400**2
slack = 380000 * 19 * (Bb - 19) + 800 * 400 * (Bb + 399 * Bb - 400)
print("countermodel N, ordered A, ordered J:", Nc, SA, SJ, " alpha*B =", al2 * Bb)
print("  floor of N[m+T(P_l)]:", floor_all, " sum n_i(B+d_i-n_i):", slack,
      " N[rho(A)-11.858 rho(J)-9.8]:", SA - al2 * Bb * SJ - Bb * Nc, " P3 sum per simplex centre:", 19 + 19 * 18 * P3h)

# floating sanity test
c = json.load(open(sys.argv[1], encoding="utf-8"))
q = np.array([float(Fr(x)) for x in c["q"]])
a, b = float(Fr(c["a"])), float(Fr(c["b"]))
alpha = 1.21
Qf = np.polynomial.legendre.Legendre(q)
Q1 = Qf(1.0)
Bc = Q1 / q[0]
crit = [r.real for r in Qf.deriv().roots() if abs(r.imag) < 1e-12 and -1 <= r.real <= 1]


def M(z):
    if z < 0.70:
        return Q1
    if z > 2 * b:
        return 0.0
    y = z * z / 4
    lo, hi = max(-1.0, 1 - 2 * y / a**2), 1 - 2 * y / b**2
    cand = [lo, hi] + [u for u in crit if lo <= u <= hi]
    return max(0.0, max(Qf(u) for u in cand))


def S_over_N(X):
    N = len(X)
    R = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(-1))
    nb = (R >= a) & (R <= b)
    np.fill_diagonal(nb, False)
    Dm = np.vectorize(M)(R) / q[0]
    np.fill_diagonal(Dm, 0.0)
    ni, di = nb.sum(1), Dm.sum(1)
    # per-centre inequality n_i^2 <= B n_i + sum_{j~i} d_j  (proved; checked here)
    ok = np.all(ni**2 <= Bc * ni + nb.astype(float) @ di + 1e-9)
    return (ni - alpha * di).sum() / N, ok, ni.max()


def lattice(basis, motif, rad):
    pts = []
    rng = range(-8, 9)
    for i in rng:
        for j in rng:
            for k in rng:
                for m in motif:
                    p = (i + m[0]) * basis[0] + (j + m[1]) * basis[1] + (k + m[2]) * basis[2]
                    if np.linalg.norm(p) <= rad:
                        pts.append(p)
    return np.array(pts)


fcc = np.array([[0, .5, .5], [.5, 0, .5], [.5, .5, 0]]) * np.sqrt(2)
hcpb = np.array([[1, 0, 0], [.5, np.sqrt(3) / 2, 0], [0, 0, np.sqrt(8 / 3)]])
hcpm = [(0, 0, 0), (1 / 3, 1 / 3, .5)]
sc = np.eye(3)
rng = np.random.default_rng(1)
print("B = Q(1)/q0 =", Bc)
worst = -1e9
for name, X0 in [("fcc", lattice(fcc, [(0, 0, 0)], 4.2)), ("hcp", lattice(hcpb, hcpm, 4.2)), ("sc", lattice(sc, [(0, 0, 0)], 4.2))]:
    for sp_ in (0.96, 0.975, 0.99):
        for jit in (0.0, 0.004):
            X = X0 * sp_ + jit * rng.standard_normal(X0.shape)
            v, ok, nmax = S_over_N(X)
            worst = max(worst, v - Bc)
            print(f"{name} spacing {sp_} jitter {jit}: N={len(X)} S/N={v:.4f} <= B? {v <= Bc}  per-centre ok {ok}  max n_i {nmax}")
# random dense clusters on shells around few centres
for trial in range(6):
    X = rng.uniform(-1.6, 1.6, size=(260, 3))
    v, ok, nmax = S_over_N(X)
    worst = max(worst, v - Bc)
    print(f"random box trial {trial}: S/N={v:.4f} <= B? {v <= Bc} per-centre ok {ok} max n_i {nmax}")
print("max (S/N - B) over tests:", worst)
