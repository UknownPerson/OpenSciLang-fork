#!/usr/bin/env python3
"""Sanity check (floating point, not part of the proof): the closed form of
h(v) used in wc_verify.py agrees with direct quadrature of
int_0^inf exp(-k) k^4 p(k) sinc(k v) dk.  Requires mpmath.

usage: python wc_hquad.py CERT.json
"""
import json
import sys
from fractions import Fraction as Fr
from math import comb, factorial

import mpmath as mp

mp.mp.dps = 60
data = json.load(open(sys.argv[1]))
p = [Fr(x) for x in data["p"]]
pm = [mp.mpf(x.numerator) / x.denominator for x in p]


def h_closed(v):
    v = mp.mpf(v)
    y = v * v
    tot = mp.mpf(0)
    for j, c in enumerate(pm):
        n = j + 4
        S = sum((-1) ** l * comb(n, 2 * l + 1) * y ** l for l in range((n + 1) // 2))
        tot += c * factorial(j + 3) * S / (1 + y) ** n
    return tot


def h_quad(v):
    v = mp.mpf(v)
    f = lambda k: mp.exp(-k) * k ** 4 * mp.polyval(pm[::-1], k) * (mp.sin(k * v) / (k * v) if k else 1)
    return mp.quad(f, mp.linspace(0, 400, 81) + [mp.inf])


for v in ("0.25", "0.4875", "0.5", "0.7", "1.2"):
    a, b = h_closed(v), h_quad(v)
    print(f"v={v}: closed {mp.nstr(a, 15)}  quad {mp.nstr(b, 15)}  |diff| {mp.nstr(abs(a - b), 3)}")
