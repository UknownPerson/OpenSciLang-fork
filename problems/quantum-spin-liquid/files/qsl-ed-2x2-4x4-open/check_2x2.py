"""Open 2x2 J1-J2 Heisenberg check (gap 1 of quantum-spin-liquid).

Exact rational arithmetic with sympy. S = sigma/2, hbar = 1, J1 = 1, g = J2/J1.
Site index i = x + 2*y, x,y in {0,1}. Basis bit i = 1 means spin up at site i.
Run: python check_2x2.py
"""
from collections import Counter
from itertools import product
import sympy as sp

L = 2
idx = lambda x, y: x + L * y


def bonds_open(L):
    """Nearest-neighbour edges and plaquette diagonals of an open LxL square, each pair once."""
    e, d = [], []
    for y in range(L):
        for x in range(L):
            if x + 1 < L:
                e.append((idx(x, y), idx(x + 1, y)))
            if y + 1 < L:
                e.append((idx(x, y), idx(x, y + 1)))
            if x + 1 < L and y + 1 < L:
                d.append((idx(x, y), idx(x + 1, y + 1)))
                d.append((idx(x + 1, y), idx(x, y + 1)))
    return e, d


def validate(e, d, L):
    """Counts must be 2L(L-1) and 2(L-1)^2, no repeated unordered pair, no overlap."""
    pe = [frozenset(b) for b in e]
    pd = [frozenset(b) for b in d]
    msgs = []
    if len(e) != 2 * L * (L - 1):
        msgs.append(f"edge count {len(e)} != {2*L*(L-1)}")
    if len(d) != 2 * (L - 1) ** 2:
        msgs.append(f"diagonal count {len(d)} != {2*(L-1)**2}")
    for name, p in (("edge", pe), ("diagonal", pd)):
        c = Counter(p)
        msgs += [f"repeated {name} {sorted(k)} x{v}" for k, v in c.items() if v > 1]
    if set(pe) & set(pd):
        msgs.append("pair in both lists")
    return msgs


def sdots(i, j, n):
    """Matrix of S_i . S_j on n spins-1/2 (dimension 2^n), exact rationals."""
    D = 2 ** n
    M = sp.zeros(D, D)
    for s in range(D):
        a, b = (s >> i) & 1, (s >> j) & 1
        M[s, s] += sp.Rational(1, 4) if a == b else -sp.Rational(1, 4)
        if a != b:
            M[s ^ ((1 << i) | (1 << j)), s] += sp.Rational(1, 2)
    return M


def ham(e, d, g, n=4):
    H = sp.zeros(2 ** n, 2 ** n)
    for i, j in e:
        H += sdots(i, j, n)
    for i, j in d:
        H += g * sdots(i, j, n)
    return H


def analytic(g):
    """Levels from A = S0+S3, B = S1+S2 (the two diagonal pairs), S = A+B.
    H(g=0) = A.B ; diagonals add g*(S0.S3 + S1.S2)."""
    lv = Counter()
    for SA, SB in product((0, 1), repeat=2):
        for S in range(abs(SA - SB), SA + SB + 1):
            E = sp.Rational(1, 2) * (S * (S + 1) - SA * (SA + 1) - SB * (SB + 1)) \
                + sp.Rational(1, 2) * g * (SA * (SA + 1) + SB * (SB + 1) - 3)
            lv[sp.simplify(E)] += 2 * S + 1
    return lv


lam = sp.Symbol("lam")


def spectrum(H):
    """Roots of det(lam - H) with multiplicities, read off the factorised polynomial
    (sympy's eigenvals() loses multiplicities when g is symbolic)."""
    lv = Counter()
    _, facs = sp.factor_list(H.charpoly(lam).as_expr(), lam)
    for f, m in facs:
        for r, k in sp.roots(sp.Poly(f, lam)).items():
            lv[sp.simplify(r)] += k * m
    return lv


def same_charpoly(H, lv):
    """Exact identity det(lam - H) == prod (lam - E)^deg as polynomials in lam (and g)."""
    p = H.charpoly(lam).as_expr()
    q = sp.Mul(*[(lam - E) ** k for E, k in lv.items()])
    return sp.expand(p - q) == 0


g = sp.Symbol("g")
e, d = bonds_open(L)
print("edges    :", e)
print("diagonals:", d)
print("validator:", validate(e, d, L) or "OK")

for gv in (sp.Integer(0), g):
    H = ham(e, d, gv)
    num, ana = spectrum(H), analytic(gv)
    print(f"\ng = {gv}")
    print("  16x16 eigenvalues {E: degeneracy}:", dict(sorted(num.items(), key=lambda t: str(t[0]))))
    print("  total-spin levels {E: degeneracy}:", dict(sorted(ana.items(), key=lambda t: str(t[0]))))
    print("  sum of degeneracies:", sum(num.values()), sum(ana.values()))
    print("  identical multisets:", num == ana)
    print("  det(lam-H) == prod(lam-E)^deg identically:", same_charpoly(H, ana))
    print("  H symmetric:", H == H.T, " trace:", sp.simplify(H.trace()))

# Negative control: edge (0,1) entered twice.
e_bad = e + [(0, 1)]
print("\nnegative control: edges + duplicate (0,1)")
print("  validator:", validate(e_bad, d, L) or "OK")
H = ham(e_bad, d, 0)
num, ana = spectrum(H), analytic(0)
print("  16x16 eigenvalues:", dict(sorted(num.items(), key=lambda t: float(t[0]))))
print("  identical to total-spin levels:", num == ana)
print("  det(lam-H) == prod(lam-E)^deg:", same_charpoly(H, ana))
print("  ground energy:", sp.nsimplify(min(num, key=float)), "=", float(min(num, key=float)), "(analytic -2)")
print("  trace:", H.trace(), "(correct value 0; each S.S is traceless, so trace does NOT detect it)")
