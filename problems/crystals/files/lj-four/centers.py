"""Ewald enclosures for four stationary packings. CC BY 4.0, dainuofei.
Python 3.12, python-flint 0.9.0. See the accompanying entry for the proof.
"""

from collections import Counter
from functools import lru_cache
from itertools import product
from math import factorial

from flint import arb as A
from flint import ctx
from geometry import cells

ctx.prec = 240
ctx.threads = 1
pi = A.pi()
sqrt3 = A(3).sqrt()


def require(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def vertical(i, j, l, p):
    """Coefficients of the p individual gaps in z_j + l H - z_i."""
    return tuple(l + (k < j) - (k < i) for k in range(p))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


@lru_cache(None)
def shells(name):
    layer, twist = cells[name]
    p = len(layer)
    real, recip = Counter(), Counter()
    for i in range(p):
        for step in range(-8, 9):
            l, j = divmod(i + step, p)
            d = layer[j] - layer[i] + l * twist
            coeff = vertical(i, j, l, p)
            indices = [x for x in range(-25, 26) if (x - d) % 3 == 0]
            for u, v in product(indices, repeat=2):
                h = u * u + u * v + v * v
                if (h or step) and 25 * h + 144 * step**2 < 49 * 225:
                    real[h, coeff] += 1
    for m, n in product(range(-7, 8), repeat=2):
        h = 4 * (m * m - m * n + n * n)
        r = (m + n) % 3
        for k in range(-18 * p, 18 * p + 1):  # k = 3*l - twist*(m+n)
            if (k + twist * r) % 3 == 0 and 25 * p * p * h + 12 * k * k < 49 * 75 * p * p:
                recip[h, k, r] += 1
    return real, recip


def values(name, gaps):
    """At spacing 1 compute unhalved C6,C12 and derivatives in each gap.
    Return optimal basal spacing, energy and gradient after optimizing scale.
    """
    require(all(A(4) / 5 < t < A(5) / 6 for t in gaps), "spacing domain")
    layer, _ = cells[name]
    p = len(layer)
    require(len(gaps) == p, "gap count")
    H = sum(gaps)
    vol = sqrt3 * H / 2
    real, recip = shells(name)
    C = {s: -(pi**s) / factorial(s) for s in (3, 6)}
    D = {s: [A(0)] * p for s in C}

    for (h, coeff), count in real.items():
        z = dot(coeff, gaps)
        q = A(h) / 9 + z * z
        w = (-pi * q).exp() * count / p
        R = w / q
        for s in range(1, 8):
            if s in C:
                C[s] += R
            if s - 1 in C:
                dq = 2 * z * (s - 1) * R
                for b in range(p):
                    D[s - 1][b] -= coeff[b] * dq
            R = (R + w * pi**s / factorial(s)) / q

    @lru_cache(None)
    def weight(k, r):
        w, dw = A(0), [A(0)] * p
        for i, j in product(range(p), repeat=2):
            coeff = vertical(i, j, 0, p)
            f = dot(coeff, gaps) / H
            phase = 2 * ((layer[j] - layer[i]) * r + k * f) / 3
            sn, cs = phase.sin_cos_pi()
            w += cs
            a = 2 * pi * k * sn / (3 * H)
            for b in range(p):
                dw[b] -= a * (coeff[b] - f)
        return w, dw

    for (h, k, r), count in recip.items():
        w, dw = weight(k, r)
        vn = (A(k) / (3 * H)) ** 2
        y = pi * (A(h) / 3 + vn)
        e = (-y).exp()
        # At the zero mode J_1 is never used (its multiplier is zero).
        J = A(0) if h == k == 0 else pi.sqrt() * y.sqrt().erfc() / y.sqrt()
        for s in range(2, 7):
            Jold = J
            J = 2 * (e - y * Jold) / (2 * s - 3)
            if s in C:
                pref = count * pi**s / (factorial(s - 1) * p * vol)
                C[s] += pref * w * J
                common = w * (2 * pi * vn * Jold - J) / H
                for b in range(p):
                    D[s][b] += pref * (common + dw[b] * J)
    error = A(0, A("1e-46"))
    require(error.contains(2 * 10**12 * 8**5 * A(-147).exp()), "Ewald remainder")
    c, b = C[3] + error, C[6] + error
    grad = [
        c * (c * (db + error) - 2 * b * (dc + error)) / (2 * b * b)
        for dc, db in zip(D[3], D[6])
    ]
    return (b / c).root(6), -c * c / (2 * b), grad


# Approximate Newton solutions. Only these decimal trials are needed.
trials = {
    "hcp": [".8163816524688543189807252069602086407065903"] * 2,
    "dhcp": [".8164392638763178620414544263076109595282706"] * 4,
    "hhcc": [
        ".8164391899298319126959309847212410763075559",
        ".8164701997235347665653167790877350622137620",
        ".8164391899298319126959309847212410763075559",
        ".8164082296175984975040819698296307491271861",
    ],
    "fcc": [(A(2) / 3).sqrt()],
}


@lru_cache(None)
def center(name):
    """Box in physical lengths. Existence uses the support proved in support.py."""
    g = list(map(A, trials[name]))
    a, e, grad = values(name, g)
    require(all(abs(v) < A("1e-39") for v in grad), "gap residual")
    require(e.rad() < A("1e-42"), "energy accuracy")
    slack = A(0, A("1e-29"))
    aa = a + slack
    heights = tuple(a * x + slack for x in g)
    require(A(".97") < aa < A(".98"), "a domain")
    require(all(A(".78") < h < A(".80") for h in heights), "height domain")
    return aa, heights, e + A(0, A("1e-60"))


if __name__ == "__main__":
    for name in trials:
        a, heights, e = center(name)
        print(name, "a", a.str(24), "gaps/a", [str((h / a).str(24)) for h in heights])
        print("  E", e.str(32), "excess over HCP", (e - center("hcp")[2]).str(23))
        print("  ideal", values(name, [(A(2) / 3).sqrt()] * len(heights))[1].str(32))
    print("dhcp minus hhcc", (center("dhcp")[2] - center("hhcc")[2]).str(24))
