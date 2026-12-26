"""Exact (symbolic) area and volumes of an equal-volume periodic power diagram
with two weight classes, using the combinatorics found numerically.
Every vertex is the power point of its 4 cells -> linear in the weight w,
so cell volumes are polynomials in w and film areas are sqrt(polynomials).
Usage: python exact_power.py wp|c15
"""
import sys
import numpy as np
import sympy as sp
import mpmath as mp
from flatfoam import power_cells, unique_faces
from scipy.optimize import brentq
from flatfoam import volumes

mp.mp.dps = 50
name = sys.argv[1] if len(sys.argv) > 1 else 'wp'
if name == 'wp':
    side = 4
    A = [[0, 0, 0], [.5, .5, .5]]
    B = [[.25, 0, .5], [.75, 0, .5], [.5, .25, 0], [.5, .75, 0], [0, .5, .25], [0, .5, .75]]
    fsR = [[sp.Integer(0)] * 3, [sp.Rational(1, 2)] * 3,
           [sp.Rational(1, 4), 0, sp.Rational(1, 2)], [sp.Rational(3, 4), 0, sp.Rational(1, 2)],
           [sp.Rational(1, 2), sp.Rational(1, 4), 0], [sp.Rational(1, 2), sp.Rational(3, 4), 0],
           [0, sp.Rational(1, 2), sp.Rational(1, 4)], [0, sp.Rational(1, 2), sp.Rational(3, 4)]]
elif name == 'c15':
    side = 8
    fcc = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
    A = [list(np.add(f, d) % 1) for f in fcc for d in [(0, 0, 0), (.25, .25, .25)]]
    tet = [(5 / 8, 5 / 8, 5 / 8), (5 / 8, 3 / 8, 3 / 8), (3 / 8, 5 / 8, 3 / 8), (3 / 8, 3 / 8, 5 / 8)]
    B = [list(np.add(f, d) % 1) for f in fcc for d in tet]
    fsR = [[sp.nsimplify(x) for x in s] for s in A + B]
fs = A + B
nA = len(A)
L = side * np.eye(3)
ws = lambda w: [w] * nA + [0] * len(B)
w_num = brentq(lambda x: volumes(L, fs, ws(x))[0][0] - volumes(L, fs, ws(x))[0][-1],
               *((0, 1) if name == 'wp' else (-2, 0)), xtol=1e-14)
top = power_cells(L, fs, ws(w_num))
uf = unique_faces(top)
n = top['n']
w = sp.Symbol('w')
P = [sp.Matrix(s) * side for s in fsR]
wt = [w] * nA + [0] * len(B)

# cells meeting at each vertex (cell index, lattice offset of that cell's site)
meet = {}
for i, faces in enumerate(top['cells']):
    for (j, t, vl) in faces:
        for g, o in vl:
            meet.setdefault(g, set()).add((i, tuple(-x for x in o)))
vert = {}
for g, cs in meet.items():
    cs = sorted(cs)
    assert len(cs) == 4, (g, cs)
    (i0, t0) = cs[0]
    q0 = P[i0] + sp.Matrix(t0) * side
    rows, rhs = [], []
    for (i, t) in cs[1:]:
        q = P[i] + sp.Matrix(t) * side
        rows.append(list(2 * (q - q0)))
        rhs.append((q.dot(q) - q0.dot(q0) + wt[i0] - wt[i]))
    x = sp.Matrix(rows).LUsolve(sp.Matrix(rhs))
    vert[g] = sp.simplify(x)
    assert np.allclose([float(v.subs(w, w_num)) for v in x], top['X'][g], atol=1e-9)


def pos(g, o):
    return vert[g] + sp.Matrix(o) * side


# volume of cell 0 (class A) as a polynomial in w: cone volumes from the site
V0 = 0
for (j, t, vl) in top['cells'][0]:
    p = [pos(g, o) for g, o in vl]
    for k in range(1, len(p) - 1):
        V0 += (p[0] - P[0]).dot((p[k] - P[0]).cross(p[k + 1] - P[0])) / 6
V0 = sp.expand(V0)
Vt = sp.Integer(side ** 3) / n
poly = sp.Poly(sp.expand(V0 - Vt), w)
print('V_A(w) - V =', poly.as_expr())
roots = [r for r in sp.solve(poly.as_expr(), w) if abs(complex(r.evalf(30)).imag) < 1e-25]
wr = min(roots, key=lambda r: abs(float(sp.re(r.evalf(30))) - w_num))
print('exact w* =', sp.nsimplify(wr), ' ~', sp.N(wr, 40))
# film areas: |sum p_k x p_{k+1}|/2, squared is a polynomial in w
F2 = []
for (i, j, t, vl) in uf:
    p = [pos(g, o) for g, o in vl]
    s = sp.zeros(3, 1)
    for k in range(len(p)):
        s += p[k].cross(p[(k + 1) % len(p)])
    F2.append(sp.expand(s.dot(s) / 4))
wv = mp.mpf(sp.N(wr, 60).as_real_imag()[0])
F = mp.fsum(mp.sqrt(sp.lambdify(w, a, 'mpmath')(wv)) for a in F2)
S = (2 * F / n) / mp.mpf(Vt) ** (mp.mpf(2) / 3)
print('F =', mp.nstr(F, 30))
print('S =', mp.nstr(S, 30))
# interval check of S with an interval enclosing w*
iv = mp.iv
iv.dps = 40
wl = mp.mpf(wv) - mp.mpf('1e-35'); wu = mp.mpf(wv) + mp.mpf('1e-35')
pf = sp.lambdify(w, poly.as_expr(), 'mpmath')
print('sign change of V_A-V on [wl,wu]:', mp.sign(pf(wl)), mp.sign(pf(wu)))
W = iv.mpf([wl, wu])


def horner_iv(expr, X):
    acc = iv.mpf(0)
    for c in sp.Poly(expr, w).all_coeffs():
        c = sp.Rational(c)
        acc = acc * X + iv.mpf(int(c.p)) / iv.mpf(int(c.q))
    return acc


Fi = iv.mpf(0)
for a in F2:
    Fi += iv.sqrt(horner_iv(a, W))
Vti = iv.mpf(int(sp.Rational(Vt).p)) / iv.mpf(int(sp.Rational(Vt).q))
Si = (2 * Fi / n) / iv.exp(iv.log(Vti) * 2 / 3)
print('S interval =', Si)
if name == 'wp':
    c = sp.cbrt(2)
    print('closed forms of film areas (w* = 4*2^(1/3) - 5):')
    for a in sorted(set(F2), key=str):
        val = sp.nsimplify(sp.expand(a.subs(w, 4 * c - 5)))
        print('  area^2 =', sp.simplify(val), ' area ~', sp.N(sp.sqrt(val), 20))
# distinct film types
dist = sorted({mp.nstr(mp.sqrt(sp.lambdify(w, a, 'mpmath')(wv)), 12) for a in F2})
print('distinct film areas:', dist)
