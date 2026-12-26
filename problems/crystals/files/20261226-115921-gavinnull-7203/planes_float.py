"""Non-rigorous cross-check by a third decomposition: sum layer by layer.

Layer k != 0 at height h = |k| sqrt(x), in-plane offset e(e1+e2)/3 (e = k mod 2).
2D Poisson summation over the triangular lattice (cell area sqrt(3)/2):
  sum_rho (rho^2+h^2)^-m = (2/sqrt3) [ pi h^(2-2m)/(m-1)
        + sum_{g!=0} cos(2 pi e (h1+k1)/3) 2 pi (G/(2h))^(m-1) K_{m-1}(G h)/(m-1)! ],
  G = 2 pi |g|, |g|^2 = (4/3)(h1^2 - h1 k1 + k1^2).
Layer 0: 6 zeta(m) L_{-3}(m).  Floating point (mpmath, 60 digits), no error bounds.
"""
from mpmath import mp, mpf, sqrt, pi, zeta, besselk, cos, factorial

mp.dps = 60
L = mpf("0.6664790024877772311734631736593136")
CUT = 140          # drop terms with G h > CUT (K ~ e^-140)


def S(m, x):
    Ac = sqrt(3) / 2
    L3 = mpf(3) ** (-m) * (zeta(m, mpf(1) / 3) - zeta(m, mpf(2) / 3))
    tot = 6 * zeta(m) * L3
    tot += 2 * pi / ((m - 1) * Ac) * x ** (1 - m) * zeta(2 * m - 2)
    gmin = 2 * pi * sqrt(mpf(4) / 3)
    k = 1
    while gmin * k * sqrt(x) <= CUT:
        e = k % 2
        h = k * sqrt(x)
        nmax = int((CUT / (2 * pi * h)) ** 2 * 3 / 4) + 1
        wt = {}
        B = int(2 * nmax ** 0.5) + 2
        for h1 in range(-B, B + 1):
            for k1 in range(-B, B + 1):
                N = h1 * h1 - h1 * k1 + k1 * k1
                if 0 < N <= nmax:
                    wt[N] = wt.get(N, 0) + (1 if e == 0 else cos(2 * pi * (h1 + k1) / 3))
        for N, c in wt.items():
            G = 2 * pi * sqrt(mpf(4) * N / 3)
            if G * h > CUT:
                continue
            tot += 2 / Ac * c * 2 * pi * (G / (2 * h)) ** (m - 1) * besselk(m - 1, G * h) / factorial(m - 1)
        k += 1
    return tot


if __name__ == "__main__":
    for name, x in (("L", L), ("2/3", mpf(2) / 3)):
        A, B = S(3, x), S(6, x)
        print(name, "A =", mp.nstr(A, 50))
        print(name, "B =", mp.nstr(B, 50))
        print(name, "P =", mp.nstr(-A * A / (2 * B), 50))
