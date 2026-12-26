"""Own re-check of the same-family comparison L(80,2) <= -9.131675566769957437089
(record lj-three-harmonic, section 3), from the multipliers of lj-fixed-80/upper.json.
Exact fractions; derivation of rows and of the |a_j| bound written out in the record.
Usage: python sec3_check.py upper.json [drop_last|w_up]
"""
import json
import sys
from fractions import Fraction as F
from math import comb, factorial

import mpmath as mp

d = json.load(open(sys.argv[1], encoding="utf-8"))
ctrl = sys.argv[2] if len(sys.argv) > 2 else None
deg, s = int(d["d"]), F(d["s"])
assert deg == 80 and s == 2
rows = [(t, F(v), F(w)) for t, v, w in d["dual"]]
if ctrl == "drop_last":
    rows = rows[:-1]
elif ctrl == "w_up":
    rows = [(t, v, w * (1 + F(1, 10**6))) for t, v, w in rows]
assert all(w >= 0 for _, _, w in rows)


def Bj(j, k):
    return sum((-1) ** (j + i) * 2**i * comb(j, i) * k**i / F(factorial(i + 3)) for i in range(j + 1))


def U(m, x):
    u0, u1 = F(1), 2 * x
    if m == 0:
        return u0
    for _ in range(m - 1):
        u0, u1 = u1, 2 * x * u1 - u0
    return u1


# sanity of the basis identity H(r) = 2 t^3 sum a_j U_{j+1}(x), t = 4/(4+r^2), x = 2t-1,
# against direct quadrature for a few single basis functions (floating, 40 digits)
mp.mp.dps = 40
worst = 0
for j in (0, 3, 17):
    for r in (mp.mpf("0.9"), mp.mpf("2.3")):
        f = lambda k: mp.e ** (-k) * k**4 * sum((-1) ** (j + i) * 2**i * comb(j, i) * k**i / factorial(i + 3) for i in range(j + 1)) * mp.sinc(k * r / 2)
        Hq = mp.quad(f, [0, 30, 80, 200])
        t = 4 / (4 + r**2)
        x = 2 * t - 1
        Hb = 2 * t**3 * mp.chebyu(j + 1, x)
        worst = max(worst, abs(Hq - Hb))
print("basis identity max |quadrature - 2t^3 U_{j+1}| =", mp.nstr(worst, 3))

n = deg + 1
e = [F(j + 2) for j in range(n)]
M0 = F(0)
nk = nx = 0
for typ, v, w in rows:
    if typ == "k":  # row  -6 p(k) <= 0
        nk += 1
        for j in range(n):
            e[j] += w * (-6) * Bj(j, v)
    elif typ == "x":  # row  S(t) <= z (t^3 z / 2 - 1),  t=(1+x)/2, z=1/(s^6 (1-t)^3)
        nx += 1
        t = (1 + v) / 2
        z = 1 / (s**6 * (1 - t) ** 3)
        for j in range(n):
            e[j] += w * U(j + 1, v)
        M0 += w * z * (t**3 * z / 2 - 1)
    else:
        raise SystemExit("row type")
D = deg + 3
delta = 2 * F(D) ** 6 * sum(abs(x) for x in e)
bound = M0 / (1 + delta)
print("rows k, x:", nk, nx)
print("M0 =", float(M0), " delta < 1e-40:", delta < F(1, 10**40), " delta ~", float(delta))
print("upper bound on L(80,2) <= -9.131675566769957437089 :", bound <= F("-9.131675566769957437089"))
print("bound (40 digits):", mp.nstr(mp.mpf(bound.numerator) / bound.denominator, 30))
cost = F(20554596772922367, 2251799813685248)
print("gain of three-point bound over L(80,2) >= 0.003600927096216550 :", -bound - cost >= F("0.003600927096216550"),
      mp.nstr(mp.mpf((-bound - cost).numerator) / (-bound - cost).denominator, 22))
