"""Periodic equal-volume convex foams with n cells per period (V = 1, c = 1/2).

Each cell: D <= (2/3) f(S), f(S) = S^2 (1 - k/(u-1)), u = (S/b)^(3/2),
b = (36 pi)^(1/3) * 24/25, k = pi/24 (Lemma 2 at c = 1/2 plus Minkowski).
Every cell has S >= s0 = (36 pi)^(1/3).  If f(S) < q (S - zb) on [s0, T]
for a rational slope q > 0, then sum D_i >= 0 forces mean S >= zb for every
n with n zb - (n-1) s0 <= T.  The inequality is certified with mpmath
interval arithmetic by adaptive bisection of [s0, T].
"""
import mpmath as mp
from mpmath import iv

mp.mp.dps = 40
iv.dps = 40


def f(S, m=mp):
    b = (36 * m.pi) ** (m.mpf(1) / 3) * 24 / 25
    k = m.pi / 24
    u = (S / b) ** (m.mpf(3) / 2)
    return S**2 * (1 - k / (u - 1))


s0 = mp.cbrt(36 * mp.pi)
z = mp.cbrt(36 * mp.pi) * 24 / 25 * (1 + mp.pi / 24) ** (mp.mpf(2) / 3)
print("s0 =", mp.nstr(s0, 12), " z = f^-1(0) =", mp.nstr(z, 12),
      " f'(z) =", mp.nstr(mp.diff(f, z), 10))

zb = mp.mpf("5.0393")          # bound to certify (just below z)
q = mp.mpf("65.3")             # rational slope (f'(z) = 65.305...)
g = lambda S: q * (S - zb) - f(S)
Smax = mp.findroot(g, (50, 70), solver="bisect")
nmax = int(mp.floor((Smax - s0) / (zb - s0)))
T = nmax * zb - (nmax - 1) * s0
print("second crossing of f with the line: S =", mp.nstr(Smax, 10))
print("nmax =", nmax, " T = nmax*zb - (nmax-1)*s0 =", mp.nstr(T, 10))

zb_iv, q_iv = iv.mpf("5.0393"), iv.mpf("65.3")
s0_iv = (36 * iv.pi) ** (iv.mpf(1) / 3)
T_iv = nmax * zb_iv - (nmax - 1) * s0_iv


def ok(lo, hi, depth=0):
    I = iv.mpf([lo, hi])
    if q_iv * (I - zb_iv) - f(I, iv) > 0:
        return 1
    if depth > 50:
        raise RuntimeError("certificate failed near %s" % lo)
    mid = (lo + hi) / 2
    return ok(lo, mid, depth + 1) + ok(mid, hi, depth + 1)


lo_end = mp.mpf(s0_iv.a)        # lower end of the interval enclosing s0
hi_end = mp.mpf(T_iv.b)         # upper end of the interval enclosing T
N = 2000
boxes = sum(ok(lo_end + (hi_end - lo_end) * i / N, lo_end + (hi_end - lo_end) * (i + 1) / N)
            for i in range(N))
print("certified f(S) < 65.3 (S - 5.0393) on [s0, T] with", boxes, "interval boxes")
print("=> periodic equal-volume convex foams with n <=", nmax,
      "cells per period have mean S >= 5.0393")
for n in (2, 8, 271, 272):
    print("  n =", n, " n*zb-(n-1)*s0 =", mp.nstr(n * zb - (n - 1) * s0, 8))
