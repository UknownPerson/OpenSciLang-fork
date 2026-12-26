"""Rigorous checks of the side conditions used by the shell argument and by ten.cpp.
Interval arithmetic: mpmath.iv (outward rounded); rationals: fractions.
Usage: python lemmas.py DATA.json
"""
import json, sys
from fractions import Fraction as Q
from mpmath import iv, mpf

iv.dps = 40
deg = iv.pi / 180
c = {a: iv.cos(a * deg) for a in (57, 63, 64, 78, 96, 111, 72)}
s2 = lambda a: 1 - c[a] ** 2          # sin^2
ok_all = True


def req(cond, name):
    global ok_all
    ok_all &= bool(cond)
    print(('ok   ' if cond else 'FAIL ') + name)


def lt(x, y):   # certainly x < y (intervals)
    return (x - y).b < 0


def F(t):
    return (125 * t + 13) * (5 * t + 4) ** 2


# 1. Legendre lemma: 11 directions => some near-degree >= 4
P = [lambda t: 1, lambda t: t, lambda t: (3 * t * t - 1) / 2, lambda t: (5 * t ** 3 - 3 * t) / 2]
coef = [1983, 4395, 3550, 1250]
req(all(F(Q(k, 7)) == sum(a * p(Q(k, 7)) for a, p in zip(coef, P)) for k in range(-7, 8)),
    'F = 1983P0+4395P1+3550P2+1250P3 (checked at 15 points; cubic identity)')
req(F(1) == 11178, 'F(1) = 11178')
req(lt(c[96], iv.mpf(-13) / 125), 'cos96 < -13/125, so F <= 0 on far inner products')
req(c[63].a > 0 and lt(c[57], iv.mpf('0.545')) and F(Q('0.545')) < 3670,
    'near inner products in [0,0.545] where F is increasing, F(0.545) < 3670')
req(1983 * 34 ** 2 > 106 * 11178 + 2 * (16 * 9 + 2 * 3) * 3670, 'weighted contradiction 2292348 > 2285868')

# 2. azimuth lemmas about a vertex v at the pole (u,v in [cos63,cos57], t = mutual inner product)
req(lt(c[57] * c[57], c[63]), 'tu - v < 0, so cos(azimuth gap) decreases in u and v')
near_max = (c[57] - c[63] ** 2) / s2(63)
near_min = (c[63] - c[57] ** 2) / s2(57)
far_max = (c[96] - c[63] ** 2) / s2(63)
req(lt(near_max, c[64]), 'near pair: azimuth gap > 64')
req(lt(c[78], near_min), 'near pair: azimuth gap < 78')
req(lt(far_max, c[111]), 'far pair: azimuth gap > 111')
req(78 - 64 < 64, 'link rule: two of three near partners of a neighbour would be < 14 deg apart')
req(6 * 64 > 360, 'near-degree <= 5')

# 3. shell rows
d = json.load(open(sys.argv[1], encoding='utf-8'))
rows = [tuple(Q(x) for x in r) for r in d['shells']]
D, C = Q('0.91'), Q('1.32')
t = lambda x: iv.mpf(x.numerator) / x.denominator
five = (5 - iv.sqrt(5)) / 2          # 2(1-cos72) exactly
req(abs((2 * (1 - c[72]) - five)).b < 1e-30 and lt(five, iv.mpf('1.382')), '2(1-cos72) = (5-sqrt5)/2 < 1.382')
bad = 0
for a, b, lo, hi, L, w in rows:
    conds = [
        w > 0, D < a < b, D < lo < hi < C < L, a * a + D * D > b * b,
        (t(lo) ** 2 - 2 * t(b) ** 2 * (1 - c[57])).a >= 0,
        (2 * t(a) ** 2 * (1 - c[63]) - t(hi) ** 2).a >= 0,
        (t(L) ** 2 - 2 * t(b) ** 2 * (1 - c[96])).a >= 0,
        1 - (D / (2 * b)) ** 2 <= Q(81, 100),
        b - a < D * D / b,                       # radial spread cannot fake a delta-separation
        b * b - D * D / 4 + ((b * b - a * a) / D) ** 2 < D * D,
        lt(five * (t(b) ** 2 - t(C) ** 2 / 4) + t((b * b - a * a) / C) ** 2, t(D) ** 2),
    ]
    bad += not all(conds)
req(bad == 0, 'all %d shell rows satisfy the 11 inequalities' % len(rows))
print('ALL PASSED' if ok_all else 'SOME CHECK FAILED')
