#!/usr/bin/env python3
"""Rigorous check of a dual measure for the two-point LP bound.  Needs mpmath (interval arithmetic).

Input JSON: {"R": "5", "tau": "p/q", "shells": [["r_i", "w_i"], ...]}, all numbers exact decimals or fractions.
The measure is rho = sum_i w_i sigma_{r_i} + (tau / 4 pi) 1{|x| > R} dx, sigma_r = uniform probability
measure on the sphere |x| = r in R^3.  The Fourier transform of delta_0 + rho is F(|xi|) plus a positive point
mass at xi = 0, where
    F(k) = 1 + sum_i w_i sin(k r_i)/(k r_i) - tau g(k),   g(k) = (sin kR - kR cos kR)/k^3,  g(0) = R^3/3.
The program proves F(k) >= 0 for every k >= 0:
  * |F''| <= M2 = sum_i w_i r_i^2/3 + tau R^5/15 everywhere, because sin(x)/x = (1/2) int_{-1}^{1} cos(xt) dt and
    g(k) = (R^3/4) int_{-1}^{1} (1 - t^2) cos(kRt) dt.  Hence on [a, b], F >= min(F(a), F(b)) - M2 (b - a)^2 / 8.
    F(a), F(b) are enclosed with interval arithmetic (mpmath.iv) at points a, b that are exact dyadic rationals.
  * for k >= K1: F(k) >= 1 - S/k - tau (1 + kR)/k^3 with S = sum_i w_i / r_i; checked with exact fractions.
It then prints the exact value E = (1/2)[sum_i w_i V(r_i) + tau (R^-9/9 - 2 R^-3/3)], V(r) = r^-12 - 2 r^-6,
which is >= -H(0)/2 for every LP bound H of the kind described in the record.
"""
import json, sys, time
from fractions import Fraction as Fr
from mpmath import iv

iv.prec = 100


def V(r):
    return r ** -12 - 2 * r ** -6


def main(path):
    data = json.loads(open(path, encoding="utf-8").read())
    R, tau = Fr(data["R"]), Fr(data["tau"])
    shells = [(Fr(a), Fr(b)) for a, b in data["shells"]]
    assert R > 0 and tau >= 0 and all(r > 0 and w >= 0 for r, w in shells), "signs"
    E = (sum(w * V(r) for r, w in shells) + tau * (R ** -9 / 9 - 2 * R ** -3 / 3)) / 2
    F0 = 1 + sum(w for _, w in shells) - tau * R ** 3 / 3
    M2 = sum(w * r * r for r, w in shells) / 3 + tau * R ** 5 / 15
    S = sum(w / r for r, w in shells)
    K1 = Fr(1)
    while not (1 - S / K1 - tau * (1 + K1 * R) / K1 ** 3 > 0):
        K1 *= 2
    # tighten K1 by bisection on a dyadic grid
    lo, hi = K1 / 2, K1
    for _ in range(12):
        mid = (lo + hi) / 2
        if 1 - S / mid - tau * (1 + mid * R) / mid ** 3 > 0:
            hi = mid
        else:
            lo = mid
    K1 = hi
    print(f"shells: {len(shells)}, sum w = {float(sum(w for _, w in shells)):.6f}, tau = {float(tau):.6f}, R = {R}")
    print(f"F(0) = {float(F0):.6g} (exact value {'>= 0' if F0 >= 0 else '< 0'})")
    print(f"M2 = {float(M2):.6g}, S = {float(S):.6g}, tail bound positive for k >= K1 = {float(K1):.6g}")
    if F0 < 0:
        raise SystemExit("NOT VALID: F(0) < 0")

    ivr = [(iv.mpf(r.numerator) / r.denominator, iv.mpf(w.numerator) / w.denominator) for r, w in shells]
    ivR, ivt = iv.mpf(R.numerator) / R.denominator, iv.mpf(tau.numerator) / tau.denominator

    def F_low(k):
        """Rigorous lower bound of F at the exact rational point k > 0."""
        kk = iv.mpf(k.numerator) / k.denominator
        tot = iv.mpf(1)
        for r, w in ivr:
            x = kk * r
            tot += w * iv.sin(x) / x
        x = kk * ivR
        tot -= ivt * (iv.sin(x) - x * iv.cos(x)) / kk ** 3
        return tot.a  # lower end point (an exact binary number)

    def q(x):
        return iv.mpf(x.numerator) / x.denominator

    M2i = q(M2)
    t0 = time.time()
    step0 = Fr(1, 64)
    a, Fa = Fr(0), q(F0).a
    count, minF, where = 0, Fa, Fr(0)
    while a < K1:
        h = step0
        while True:
            b = a + h
            Fb = F_low(b)
            count += 1
            if (iv.mpf(min(Fa, Fb)) - M2i * q(h * h) / 8).a > 0:
                break
            h /= 2
            if h < Fr(1, 2 ** 24):
                raise SystemExit(f"NOT VALID: cannot prove F >= 0 near k = {float(a):.6f} (F = {float(Fa):.3e})")
        if Fb < minF:
            minF, where = Fb, b
        a, Fa = b, Fb
    print(f"F(k) >= 0 proved on [0, {float(K1):.4g}] with {count} interval evaluations ({time.time() - t0:.0f} s); "
          f"smallest enclosed grid value {float(minF):.3e} at k = {float(where):.4f}")
    n = 10 ** 9
    up = -((-E.numerator * n) // E.denominator)  # ceiling of E * 10^9
    print(f"VALID: every two-point LP lower bound -H(0)/2 is <= E = {float(E):.12f} <= {up / n:.9f}")


if __name__ == "__main__":
    main(sys.argv[1])
