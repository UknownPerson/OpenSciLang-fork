#!/usr/bin/env python3
"""Independent exact check of the lj-weighted-centres certificates.

Written from the text of the record (sections 1-5), not from its check.py.
Standard library only; all arithmetic is exact (Fraction / int).

usage: python wc_verify.py CERT.json [control]
control in {none, lam999, noaux, p_up, drop_big}
"""
import json
import sys
from fractions import Fraction as Fr
from math import comb, factorial

Z6 = Fr(1, 6)                      # auxiliary sampling weight z
DD = Fr(91, 100)                   # short distance D
I_LO, I_HI = Fr(107, 100), Fr(1375, 1000)
JJ = Fr(910722, 10**6)             # >= 2(1-cos57)
KK = Fr(1092018, 10**6)            # <= 2(1-cos63)
HH = Fr(2209058, 10**6)            # >= 2(1-cos96)
CC = 1 - JJ / 2                    # <= cos57
LO_R, HI_R, B0 = Fr(948, 1000), Fr(1017, 1000), Fr(995, 1000)
AUX_LO = Fr(1007, 1000)
NOMID = False
CLAIMS = {80: Fr(-9109474014954, 10**12), 96: Fr(-9109469743212, 10**12)}


# ---------- polynomials (lists of Fractions, low degree first) ----------
def padd(*ps):
    n = max(len(p) for p in ps)
    out = [Fr(0)] * n
    for p in ps:
        for i, c in enumerate(p):
            out[i] += c
    return out


def pscale(p, c):
    return [c * x for x in p]


def pmul(p, q):
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                out[i + j] += a * b
    return out


def peval(p, x):
    acc = Fr(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


# ---------- layer data and the correction g(r) ----------
class Layer:
    def __init__(self, row):
        a, m, b, Y = (Fr(int(v), 10**4) for v in row[:4])
        self.a, self.m, self.b, self.Y, self.lam = a, m, b, Y, Fr(row[4])
        self.A, self.M, self.Z = a * a, m * m, b * b
        self.u, self.v = self.M - self.A, self.Z - self.M
        self.eta = 1 / max(self.u, self.v) ** 2
        self.k = 2 * CC * Y / (m + b)
        self.o = Y * Y - self.k * m * b
        self.s = 1 - self.k


def P_plus(L, phi, t0):
    """P_+(phi(t)) as a polynomial in t, branch chosen at t0; phi linear."""
    val = phi[0] + phi[1] * t0
    if val <= L.M:
        return [Fr(1)]
    if val >= L.Z:
        return [Fr(0)]
    w = [(phi[0] - L.M) / L.v, phi[1] / L.v]
    return padd([Fr(1)], pscale(pmul(w, w), Fr(-1)))


def P_minus(L, phi, t0):
    val = phi[0] + phi[1] * t0
    if val >= L.M:
        return [Fr(1)]
    if val <= L.A:
        return [Fr(0)]
    w = [(L.M - phi[0]) / L.u, -phi[1] / L.u]
    return padd([Fr(1)], pscale(pmul(w, w), Fr(-1)))


def P_main(L, t0):
    t = [Fr(0), Fr(1)]
    if t0 <= L.A or t0 >= L.Z:
        return [Fr(0)]
    return P_minus(L, t, t0) if t0 <= L.M else P_plus(L, t, t0)


def g_poly(L, t0, drop_aux=False):
    """g(r) of one layer as polynomial in t=r^2, valid at t0 (exact at t0)."""
    res = P_main(L, t0)
    if not drop_aux and AUX_LO ** 2 < t0 < L.Y ** 2:
        res = padd(res, [Z6])
    if I_LO ** 2 <= t0 <= I_HI ** 2:
        res = padd(res, [Fr(-2)])
    if t0 <= DD ** 2:
        Lr = [Fr(37, 2)]
    elif t0 <= Fr(135, 100) ** 2:
        a1 = P_plus(L, [Fr(0), 1 / JJ], t0)
        a2 = P_minus(L, [Fr(0), 1 / KK], t0)
        a3 = P_plus(L, [-L.o / L.s, 1 / L.s], t0)
        Lr = pscale(padd(pmul(a1, a1), pmul(a2, a2), pscale(a3, Z6)), Fr(5, 2))
    elif t0 <= Fr(142, 100) ** 2:
        Lr = [Fr(2)]
    elif t0 <= Fr(150, 100) ** 2 and NOMID:
        Lr = [Fr(2)]                     # control: plain four-centre bound
    elif t0 <= Fr(144, 100) ** 2:
        Lr = [Fr(3, 2)]
    elif t0 <= Fr(150, 100) ** 2:
        w = P_plus(L, [Fr(0), 1 / HH], t0)
        Lr = padd(pscale(pmul(w, w), 1 - Z6), [2 * Z6])
    else:
        Lr = [Z6] if t0 <= HH * L.Y ** 2 else [Fr(0)]
    return padd(res, pscale(Lr, Fr(-1)))


def breakpoints_t(layers):
    pts = {Fr(1007, 1000) ** 2, I_LO ** 2, I_HI ** 2, DD ** 2}
    pts |= {Fr(x, 100) ** 2 for x in (135, 142, 144, 150)}
    for L in layers:
        pts |= {L.A, L.M, L.Z, JJ * L.M, JJ * L.Z, KK * L.A, KK * L.M,
                L.o + L.s * L.M, L.o + L.s * L.Z, HH * L.M, HH * L.Z,
                L.Y ** 2, HH * L.Y ** 2}
    return sorted(p for p in pts if p > 0)


# ---------- exact positivity on intervals ----------
def to_int(poly):
    den = 1
    for c in poly:
        den = den * c.denominator // _gcd(den, c.denominator)
    return [int(c * den) for c in poly]


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def shift1(c):
    c = c[:]
    n = len(c)
    for k in range(n - 1):
        for j in range(n - 2, k - 1, -1):
            c[j] += c[j + 1]
    return c


def compose_affine(c, lo, w):
    """Integer coeffs (up to a positive factor) of c(lo + w*s), lo,w Fractions."""
    d = lo.denominator * w.denominator // _gcd(lo.denominator, w.denominator)
    a, e = int(lo * d), int(w * d)
    n = len(c) - 1
    acc = [c[n]]
    dp = 1
    for i in range(n - 1, -1, -1):
        dp *= d
        new = [0] * (len(acc) + 1)
        for j, x in enumerate(acc):
            new[j] += x * a
            new[j + 1] += x * e
        new[0] += c[i] * dp
        acc = new
    return acc


class Stats:
    leaves = 0
    maxdepth = 0


def positive_01(q, maxdepth=80):
    """Is q(s)>0 on [0,1]?  Returns (ok, witness s with q(s)<=0 or None).
    Leaf test: q(0) + sum of negative higher coefficients > 0."""
    stack = [(q, Fr(0), Fr(1), 0)]
    while stack:
        c, s0, ws, dep = stack.pop()
        if c[0] <= 0:
            return False, s0
        if sum(c) <= 0:
            return False, s0 + ws
        if c[0] + sum(x for x in c[1:] if x < 0) > 0:
            Stats.leaves += 1
            Stats.maxdepth = max(Stats.maxdepth, dep)
            continue
        if dep >= maxdepth:
            raise RuntimeError("undecided at depth limit")
        n = len(c) - 1
        left = [x << (n - i) for i, x in enumerate(c)]
        right = shift1(left)
        stack.append((right, s0 + ws / 2, ws / 2, dep + 1))
        stack.append((left, s0, ws / 2, dep + 1))
    return True, None


def positive_on(c, lo, hi):
    """c integer coeffs in y; check c>0 on [lo,hi] (hi=None means infinity)."""
    if hi is not None:
        ok, s = positive_01(compose_affine(c, lo, hi - lo))
        return ok, (None if ok else lo + (hi - lo) * s)
    ok, wit = positive_on(c, lo, lo + 1)
    if not ok:
        return ok, wit
    r = compose_affine(c, lo, Fr(1))          # r(u) = c(lo+u); u>=1 <-> u=1/w
    while r and r[-1] == 0:
        r.pop()
    ok, w = positive_01(list(reversed(r)))
    return ok, (None if ok else (lo + 1 / w if w else "infinity"))


# ---------- h(r/s) in closed form ----------
def S_n(n):
    """Im(1+i sqrt(y))^n / sqrt(y) as polynomial in y."""
    return [Fr((-1) ** l * comb(n, 2 * l + 1)) for l in range((n + 1) // 2)]


def binom_poly(N):
    return [Fr(comb(N, i)) for i in range(N + 1)]


def selftest():
    e = Fr(1, 10**30)
    sqr = padd(pmul([Fr(-1, 3), Fr(1)], [Fr(-1, 3), Fr(1)]))
    assert positive_on(to_int(padd(sqr, [e])), Fr(0), Fr(1))[0]
    assert not positive_on(to_int(padd(sqr, [-e])), Fr(0), Fr(1))[0]
    assert not positive_on(to_int([Fr(-5), Fr(0), Fr(1)]), Fr(0), None)[0]   # y^2-5 < 0 at 0
    assert not positive_on(to_int([Fr(1), Fr(0), Fr(-1, 1000)]), Fr(0), None)[0]  # < 0 for large y
    dip3 = padd(pmul([Fr(-3), Fr(1)], [Fr(-3), Fr(1)]), [-e])                  # (y-3)^2-e: dip in y>1 branch
    assert not positive_on(to_int(dip3), Fr(0), None)[0]
    assert positive_on(to_int([Fr(1), Fr(-2), Fr(1), Fr(0), Fr(1)]), Fr(0), None)[0]
    Stats.leaves = Stats.maxdepth = 0
    print("positivity self-test passed (4 negative / 2 positive polynomials)")


def main():
    global NOMID
    path = sys.argv[1]
    control = sys.argv[2] if len(sys.argv) > 2 else "none"
    NOMID = control == "nomid"
    selftest()
    data = json.load(open(path))
    sc = Fr(data["s"])
    p = [Fr(x) for x in data["p"]]
    layers = [Layer(r) for r in data["layers"]]
    if control == "lam999":
        for L in layers:
            L.lam *= Fr(999, 1000)
    if control == "p_up":
        p = [x * (1 + Fr(1, 10**6)) for x in p]
    if control == "drop_big":
        big = max(layers, key=lambda L: L.lam)
        layers.remove(big)
    drop_aux = control == "noaux"
    n = len(p) - 1
    N = n + 4
    print("control:", control, " degree", n, " scale", sc, " layers", len(layers))

    # spectrum p(k) >= 0 for all k >= 0
    ok_spec, wit = positive_on(to_int(p), Fr(0), None)
    print("spectrum p(k)>0 on [0,inf):", ok_spec, "" if ok_spec else wit)

    # H(y) = (1+y)^N h, h = sum p_j (j+3)! S_{j+4}(y)/(1+y)^{j+4}
    Hy = [Fr(0)]
    for j, pj in enumerate(p):
        if pj:
            Hy = padd(Hy, pscale(pmul(S_n(j + 4), binom_poly(n - j)), pj * factorial(j + 3)))
    s6, s12 = sc ** 6, sc ** 12
    onepN = binom_poly(N)
    base = padd(pmul(padd([Fr(1)], [0, 0, 0, -2 * s6]), onepN),
                pscale([Fr(0)] * 6 + Hy, -s12))      # (1-2s^6y^3)(1+y)^N - s^12 y^6 H
    y6onepN = [Fr(0)] * 6 + onepN

    def Gpoly_y(t0):
        G = [Fr(0)]
        for L in layers:
            G = padd(G, pscale(g_poly(L, t0, drop_aux), L.lam))
        s2 = sc * sc
        return [c * s2 ** i for i, c in enumerate(G)]   # t = s^2 y

    def Kpoly(t0):
        return padd(base, pscale(pmul(y6onepN, Gpoly_y(t0)), s12))

    tb = breakpoints_t(layers)
    yb = [t / sc ** 2 for t in tb]
    ends = [Fr(0)] + yb
    ok_space = True
    witness = None
    for i, lo in enumerate(ends):
        hi = ends[i + 1] if i + 1 < len(ends) else None
        tm = (lo + hi) / 2 * sc ** 2 if hi is not None else (lo + 1) * sc ** 2
        ok, wit = positive_on(to_int(Kpoly(tm)), lo, hi)
        if not ok:
            ok_space, witness = False, wit
            break
    if ok_space:
        for y0 in yb:      # actual value at each breakpoint
            val = peval(Kpoly(y0 * sc ** 2), y0)
            if val <= 0:
                ok_space, witness = False, y0
                break
    print("pieces:", len(ends), " leaves", Stats.leaves, " max depth", Stats.maxdepth)
    if ok_space:
        print("space condition h(r/s) <= V(r)+sum lam g(r) for all r>0: True")
    else:
        r = 2 * float(witness) ** 0.5 if not isinstance(witness, str) else witness
        print("space condition: FAILS near y =", witness, " r ~", r)

    h0 = sum(pj * factorial(j + 4) for j, pj in enumerate(p))
    lamsum = sum(L.lam for L in layers)
    cost = h0 / 2 + 5 * lamsum
    print("h(0) =", h0)
    print("sum lambda =", lamsum)
    print("exact lower bound -h(0)/2-5*sum(lambda) =", -cost, "~", float(-cost))
    print("certificate valid:", ok_spec and ok_space)
    claim = CLAIMS.get(n)
    if claim is not None:
        implied = ok_spec and ok_space and claim <= -cost
        tight = claim + Fr(1, 10**12) > -cost
        print("claimed", float(claim), "implied:", implied,
              " claimed+1e-12 exceeds bound (rounding tight):", tight)


if __name__ == "__main__":
    main()
