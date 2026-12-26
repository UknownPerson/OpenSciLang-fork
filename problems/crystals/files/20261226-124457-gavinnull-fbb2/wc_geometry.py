#!/usr/bin/env python3
"""Exact checks of the scalar inequalities used in sections 2-5 of
lj-weighted-centres (my own list, derived while re-reading the proof).
Standard library only; trigonometric values are bracketed rigorously.

usage: python wc_geometry.py CERT.json [CERT2.json ...]
"""
import json
import sys
from fractions import Fraction as Fr

PI_LO, PI_HI = Fr(314159265358979, 10**14), Fr(314159265358980, 10**14)


def cos_bounds(deg):
    """Rigorous [lo, hi] for cos(deg degrees), 0 < deg < 180."""
    def partial(x, terms):
        s, term = Fr(0), Fr(1)
        for k in range(terms):
            if k:
                term *= -x * x / ((2 * k - 1) * (2 * k))
            s += term
        return s
    xl, xh = Fr(deg) * PI_LO / 180, Fr(deg) * PI_HI / 180
    # alternating tail with decreasing terms (x < 2): even #terms -> lower, odd -> upper
    lo = partial(xh, 30)          # last term negative => lower bound at xh
    hi = partial(xl, 31)          # last term positive => upper bound at xl
    return lo, hi                 # cos decreasing on (0, pi)


def legendre(n):
    P = [[Fr(1)], [Fr(0), Fr(1)]]
    for k in range(1, n):
        a = [Fr(0)] + [Fr(2 * k + 1, k + 1) * c for c in P[k]]
        b = [Fr(k, k + 1) * c for c in P[k - 1]] + [Fr(0)] * 2
        P.append([x - y for x, y in zip(a, b)])
    return P


def pmul(p, q):
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("ok   " if cond else "FAIL ") + name)


def main():
    D = Fr(91, 100)
    J, K, H = Fr(910722, 10**6), Fr(1092018, 10**6), Fr(2209058, 10**6)
    c = 1 - J / 2
    l, bs, b0 = Fr(948, 1000), Fr(1017, 1000), Fr(995, 1000)
    Delta = bs * bs - l * l
    z = Fr(1, 6)
    c57, c63, c96 = cos_bounds(57), cos_bounds(63), cos_bounds(96)
    print("cos57 in", [float(x) for x in c57], " cos63 in", [float(x) for x in c63],
          " cos96 in", [float(x) for x in c96])

    check("J >= 2(1-cos57)", J >= 2 * (1 - c57[0]))
    check("K <= 2(1-cos63)", K <= 2 * (1 - c63[1]))
    check("H >= 2(1-cos96)", H >= 2 * (1 - c96[0]))
    check("1.382 >= 2(1-cos72) = (5-sqrt5)/2", (5 - Fr(2764, 1000)) ** 2 <= 5)
    check("0.544 < cos57 < 0.545", Fr(544, 1000) < c57[0] and c57[1] < Fr(545, 1000))

    # Legendre bound for 57-degree codes
    F = pmul(pmul([Fr(-545, 1000), Fr(1)], pmul([Fr(84, 100), Fr(1)], [Fr(84, 100), Fr(1)])),
             pmul([Fr(23, 100), Fr(1)], [Fr(23, 100), Fr(1)]))
    P = legendre(5)
    coef = [Fr(0)] * 6
    rem = F[:]
    for k in range(5, -1, -1):
        coef[k] = rem[k] / P[k][k]
        rem = [r - coef[k] * (P[k][i] if i < len(P[k]) else 0) for i, r in enumerate(rem)]
    F1 = sum(F)
    print("Legendre coefficients of F:", [float(x) for x in coef], " F(1)/F0 =", float(F1 / coef[0]))
    check("F: all Legendre coefficients > 0", all(x > 0 for x in coef) and all(r == 0 for r in rem))
    check("F(1) < 15 F0", F1 < 15 * coef[0])

    check("small-angle chord: b*^2 J < 1 (< 1.42)", bs * bs * J < 1)
    check("57-deg chord maximal at equal radii: a + b(1-2cos57) > 0", l + bs * (1 - 2 * c57[1]) > 0)
    check("D^2 > b*^2 - l^2 (monotone cosine)", D * D > Delta)
    check("cap: 1 - D^2/(4 b*^2) < (17/19)^2", 1 - D * D / (4 * bs * bs) < Fr(17, 19) ** 2)
    us = 1 - D * D / (2 * bs * bs)
    check("six colours: 0.544^2 + (1-u*^2)/2 > u*", Fr(544, 1000) ** 2 + (1 - us * us) / 2 > us)
    check("27 z + 5 + 18/2 = 37/2", 27 * z + 5 + 9 == Fr(37, 2))
    check("row 1: (b0^2+b*^2)/2 - D^2/4 + (Delta/D)^2 < D^2",
          (b0 ** 2 + bs ** 2) / 2 - D * D / 4 + (Delta / D) ** 2 < D * D)
    check("row 2: b*^2 - 1/4 + Delta^2 < D^2", bs * bs - Fr(1, 4) + Delta ** 2 < D * D)
    r3 = Fr(135, 100)
    check("row 3: 1.382(b*^2 - 1.35^2/4) + (Delta/1.35)^2 < D^2",
          Fr(1382, 1000) * (bs * bs - r3 * r3 / 4) + (Delta / r3) ** 2 < D * D)
    check("aux-aux mid-angle distance > 1: 1.007^2 K > 1", Fr(1007, 1000) ** 2 * K > 1)
    rr = Fr(142, 100)
    check("1/H > 1/4 (rho bound increasing in r)", 1 / H > Fr(1, 4))
    check("rho^2 >= 1.42^2(1/H-1/4) - (Delta/2.84)^2 > 1.07^2/3",
          rr * rr * (1 / H - Fr(1, 4)) - (Delta / (2 * rr)) ** 2 > Fr(107, 100) ** 2 / 3)
    for r, B in ((Fr(142, 100), Fr(987, 1000)), (Fr(144, 100), Fr(995, 1000)), (Fr(150, 100), bs)):
        check(f"diameter: 4B^2 - r^2 <= 1.375^2 at (r,B)=({float(r)},{float(B)})",
              4 * B * B - r * r <= Fr(1375, 1000) ** 2)
    check("H b0^2 < 1.5^2", H * b0 * b0 < Fr(150, 100) ** 2)
    check("(1-0.55^2)^2 <= 1/2", (1 - Fr(55, 100) ** 2) ** 2 <= Fr(1, 2))
    check("aux radius increases chord: 1.007 > cos57_hi * 0.995", Fr(1007, 1000) > c57[1] * b0)

    for path in sys.argv[1:]:
        data = json.load(open(path))
        for idx, row in enumerate(data["layers"]):
            a, m, b, Y = (Fr(int(v), 10**4) for v in row[:4])
            lam = Fr(row[4])
            A, M, Zs = a * a, m * m, b * b
            u, v = M - A, Zs - M
            eta = 1 / max(u, v) ** 2
            k = 2 * c * Y / (m + b)
            tag = f"{path} layer {idx}"
            check(f"{tag}: lam>0, 0.948<=a<m<b<=0.995, 1.007<Y<=1.017",
                  lam > 0 and l <= a < m < b <= b0 and Fr(1007, 1000) < Y <= bs)
            check(f"{tag}: 2c/(J A v) <= eta", 2 * c / (J * A * v) <= eta)
            check(f"{tag}: (0.987^2-M)/v >= 0.55", (Fr(987, 1000) ** 2 - M) / v >= Fr(55, 100))
            check(f"{tag}: s = 1-k > 0 and a > cY (secant monotone)", 1 - k > 0 and a > c * Y)
            check(f"{tag}: (0.948^2+1.007^2)/2 >= M", (l * l + Fr(1007, 1000) ** 2) / 2 >= M)
    bad = [n for n, okv in results if not okv]
    print("checks:", len(results), " failed:", len(bad))
    print("ALL PASSED" if not bad else "FAILED: " + "; ".join(bad))


if __name__ == "__main__":
    main()
