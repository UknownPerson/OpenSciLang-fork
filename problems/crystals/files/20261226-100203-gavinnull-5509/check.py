"""Independent exact check of lj-fixed-80 (d=80, s=2). Standard library only.

Lower end: Sturm sequences (exact integers) count the roots of p(k) and of
G(y) = y^6 (1+y)^84 [V(s r) - H(r)], y = r^2, on (0, inf). No roots and a
positive value at 0 prove (A) and (B) for all k >= 0 and all r > 0.
Upper end: rows rebuilt from explicit sums (not recurrences), exact residual,
then -C <= M/(1+delta) with delta = 2 D^6 sum|e_j|, D = d+3.
Usage: python -I -B check.py LOWER.json UPPER.json
"""
import json, sys
from fractions import Fraction as Q
from math import comb, factorial, gcd


def strip(a):
    while len(a) > 1 and a[-1] == 0:
        a = a[:-1]
    return a


def primitive(a):
    g = 0
    for c in a:
        g = gcd(g, c)
    return [c // g for c in a] if g > 1 else a


def prem_pos(a, b):
    """Remainder of |lc(b)|^(da-db+1) * a modulo b (positive scaling keeps Sturm signs)."""
    a, lb = a[:], b[-1]
    k = len(a) - len(b) + 1
    a = [c * abs(lb) ** k for c in a]
    for i in range(len(a) - len(b), -1, -1):
        q, r = divmod(a[i + len(b) - 1], lb)
        assert r == 0
        for j, c in enumerate(b):
            a[i + j] -= q * c
    return strip(a[:len(b) - 1] or [0])


def roots_positive(a):
    """Number of distinct real roots of integer polynomial a in (0, inf)."""
    a = primitive(strip(a))
    seq = [a, primitive(strip([i * c for i, c in enumerate(a)][1:]))]
    while len(seq[-1]) > 1 or seq[-1][0] != 0:
        r = prem_pos(seq[-2], seq[-1])
        if r == [0]:
            break
        seq.append(primitive([-c for c in r]))
        if len(seq[-1]) == 1:
            break
    def changes(vals):
        v = [x for x in vals if x != 0]
        return sum(1 for x, y in zip(v, v[1:]) if (x > 0) != (y > 0))
    assert a[0] != 0, "root at 0"
    return changes([p[0] for p in seq]) - changes([p[-1] for p in seq])


def ints(p):
    den = 1
    for c in p:
        den = den * c.denominator // gcd(den, c.denominator)
    return [int(c * den) for c in p]


def G(p, s):
    """y^6 (1+y)^(n+4) [V(s sqrt y) - H(sqrt y)] for monomial coefficients p, n = deg p."""
    top = len(p) + 3
    binom = lambda m: [comb(m, i) for i in range(m + 1)]
    out = [Q(0)] * (top + 4)
    for i, c in enumerate(binom(top)):
        out[i] += c / s ** 12
        out[i + 3] -= 2 * c / s ** 6
    for n, c in enumerate(p):
        m = n + 4
        im = [comb(m, 2 * j + 1) * (-1) ** j for j in range((m + 1) // 2)]  # Im((1+ir)^m)/r in y
        f = factorial(n + 3) * c
        for i, b in enumerate(binom(top - m)):
            for j, v in enumerate(im):
                out[6 + i + j] -= f * b * v
    return strip(out)


def lower_ok(p, s):
    """Root-free tests for (A) and (B), evaluated separately (sufficient, not necessary)."""
    a = p[0] > 0 and roots_positive(ints(p)) == 0
    g = G(p, s)
    b = g[0] > 0 and roots_positive(ints(g)) == 0
    return 'A %s, B %s' % (a, b)


def Bpoly(j):
    return [Q((-1) ** (j + i) * 2 ** i * comb(j, i), factorial(i + 3)) for i in range(j + 1)]


def U(m, x):
    return sum((-1) ** k * comb(m - k, k) * (2 * x) ** (m - 2 * k) for k in range(m // 2 + 1))


def upper_bound(dual, d, s):
    D = d + 3
    e = [Q(j + 2) for j in range(d + 1)]  # objective C = sum (j+2) a_j
    M = Q(0)
    B = [Bpoly(j) for j in range(d + 1)]
    for kind, pt, wt in dual:
        x, w = Q(pt), Q(wt)
        assert w >= 0
        if kind == 'k':      # -6 p(k) <= 0
            assert x >= 0
            row, rhs = [-6 * sum(c * x ** i for i, c in enumerate(b)) for b in B], Q(0)
        elif kind == 'x':    # h/(2t^3) = sum a_j U_{j+1}(x) <= V/(2t^3)
            assert -1 <= x < 1
            t = (1 + x) / 2
            z = 1 / (s ** 6 * (1 - t) ** 3)
            row, rhs = [U(j + 1, x) for j in range(d + 1)], z * (t ** 3 * z / 2 - 1)
        else:
            raise ValueError(kind)
        e = [a + w * r for a, r in zip(e, row)]
        M += w * rhs
    delta = 2 * D ** 6 * sum(abs(v) for v in e)
    return M / (1 + delta), delta


def fmt(q, n=21):
    from decimal import Decimal, getcontext
    getcontext().prec = 60
    return str(Decimal(q.numerator) / Decimal(q.denominator))[:n + 4]


if __name__ == '__main__':
    lo_data = json.load(open(sys.argv[1], encoding='utf8'))
    up_data = json.load(open(sys.argv[2], encoding='utf8'))
    s, p = Q(lo_data['s']), [Q(c) for c in lo_data['p']]
    # self-test of the root counter: (y-1)^2 + eps
    assert roots_positive([1, -2, 1]) == 1 and roots_positive([2, -2, 1]) == 0 and roots_positive([2, -3, 1]) == 2
    print('degree p:', len(p) - 1, ' s =', s, ' degree G:', len(G(p, s)) - 1)
    print('roots of p on (0,inf):', roots_positive(ints(p)), ' p(0) > 0:', p[0] > 0)
    g = G(p, s)
    print('roots of G on (0,inf):', roots_positive(ints(g)), ' G(0) > 0:', g[0] > 0)
    C = sum(c * factorial(n + 4) for n, c in enumerate(p)) / 2
    print('lower bound -C =', fmt(-C))
    hi, delta = upper_bound(up_data['dual'], up_data['d'], Q(up_data['s']))
    print('dual rows:', len(up_data['dual']), ' delta < 1e-40:', delta < Q(1, 10 ** 40))
    print('upper bound on L(80,2):', fmt(hi), ' width:', float(hi + C))
    assert -C <= hi
    # negative controls
    for sign in (1, -1):
        f = 1 + sign * Q(1, 10 ** 12)
        print('control p*(1%s1e-12): valid?' % '+-'[sign < 0], lower_ok([c * f for c in p], s))
    print('control s=2+1/10**9: valid?', lower_ok(p, s + Q(1, 10 ** 9)))
    print('control p(k)-1e-4: valid?',lower_ok([p[0] - Q(1, 10 ** 4)] + p[1:], s))
    # basis identity h(u) = 2 t^3 U_{j+1}(x) for p = B_j, exact at two rational u
    ok = True
    for u in (Q(1, 3), Q(7, 2)):
        x, t = (1 - u * u) / (1 + u * u), 1 / (1 + u * u)
        for j in range(81):
            h = sum(c * factorial(n + 3) * sum(comb(n + 4, 2 * i + 1) * (-u * u) ** i for i in range((n + 5) // 2)) / (1 + u * u) ** (n + 4)
                    for n, c in enumerate(Bpoly(j)))
            ok &= h == 2 * t ** 3 * U(j + 1, x)
    print('basis identity at u=1/3, 7/2 for j=0..80:', ok)
    bad = [r[:] for r in up_data['dual']]
    i = max(range(len(bad)), key=lambda i: Q(bad[i][2]))
    bad[i][2] = str(Q(bad[i][2]) * (1 + Q(1, 10 ** 9)))
    hb, db = upper_bound(bad, 80, Q(2))
    print('control largest dual weight *(1+1e-9): delta =', float(db), ' bound', fmt(hb))
