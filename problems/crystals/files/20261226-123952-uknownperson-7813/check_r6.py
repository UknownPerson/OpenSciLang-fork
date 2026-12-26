"""Check the two-point dual certificate dual-R6.json for all frequencies k >= 0.

F(k) = 1 + lam * G(k),
G(k) = sum_i w_i sin(k r_i)/(k r_i) - D (sin kR - kR cos kR)/k^3.

Every radius, weight, D and lam is an exact fraction. Function values come from
Arb ball arithmetic (python-flint); all other constants are exact fractions.
On a cell with midpoint m and half-width h, Taylor's formula gives
    G(k) >= G(m) - |G'(m)| h - M h^2/2,    |G''| <= M = sum w_i r_i^2/3 + D R^5/15.
Beyond K the bound |G| <= sum_i w_i/(r_i k) + D (1 + kR)/k^3 is used.

Usage: python check_r6.py dual-R6.json
"""
import json
import math
import sys
from fractions import Fraction as Q

from flint import arb, ctx, fmpq

ctx.prec = 128


def ball(x):
    return arb(fmpq(x.numerator, x.denominator))


def load(path):
    j = json.load(open(path, encoding="utf-8"))
    q = j["common_denominator"]
    r = [Q(n, q) for n in j["shell_radius_numerators"]]
    w = [Q(n, q) for n in j["shell_weight_numerators"]]
    return r, w, Q(j["D_numerator"], q), Q(j["R"])


class Dual:
    def __init__(self, r, w, D, R):
        if len(r) != len(w) or min(r) <= 0 or min(w) < 0 or D < 0 or max(r) > R:
            raise ValueError("inadmissible parameters")
        self.r, self.w, self.D, self.R = r, w, D, R
        self.terms = [(ball(a), ball(b / a)) for a, b in zip(r, w)]
        self.M = sum(b * a * a for a, b in zip(r, w)) / 3 + D * R**5 / 15
        self.Mb = ball(self.M)

    def moment(self, n):
        """sum_i w_i r_i^-n + D * integral_R^inf t^(2-n) dt"""
        return sum(b / a**n for a, b in zip(self.r, self.w)) + self.D * self.R ** (3 - n) / (n - 3)

    def value(self, k):
        """Enclosures of G(k) and G'(k), k an exact positive fraction."""
        x, R, D = ball(k), ball(self.R), ball(self.D)
        s = d = arb(0)
        for a, b in self.terms:
            sn, cs = (x * a).sin_cos()
            s += b * sn
            d += b * a * cs
        s /= x
        d = (d - s) / x
        u = x * R
        sn, cs = u.sin_cos()
        J = (sn - u * cs) / x**3
        return s - D * J, d - D * (R * u * sn / x**3 - 3 * J / x)

    def cutoff(self, lam):
        S = sum(b / a for a, b in zip(self.r, self.w))
        tail = lambda K: 1 - lam * (S / K + self.D * (1 + K * self.R) / Q(K) ** 3)
        K = 1
        while tail(K) <= 0:
            K += 1
        return K, tail(K)

    def prove(self, lam):
        """Prove F > 0 on [0, infinity); return K, number of cells, depth."""
        K, tail = self.cutoff(lam)
        lb = ball(lam)
        cells = deepest = 0
        todo = [(i, 0) for i in range(8 * K)]        # cell i/(8*2^d) .. (i+1)/(8*2^d)
        while todo:
            i, d = todo.pop()
            den = 16 * 2**d
            m, h = Q(2 * i + 1, den), ball(Q(1, den))
            g, dg = self.value(m)
            cells += 1
            if 1 + lb * (g - abs(dg) * h - self.Mb * h * h / 2) > 0:
                deepest = max(deepest, d)
                continue
            if 1 + lb * g < 0:
                raise ArithmeticError(f"F < 0 at k = {m} = {float(m):.9f}")
            if d > 30:
                raise ArithmeticError(f"undecided near k = {float(m):.9f}")
            todo += [(2 * i, d + 1), (2 * i + 1, d + 1)]
        return K, tail, cells, deepest


def up(x, n=12):
    """Decimal string of x rounded towards +infinity (x < 0)."""
    v = -math.ceil(x * 10**n)
    return f"-{v // 10**n}.{v % 10**n:0{n}d}"


def main():
    dual = Dual(*load(sys.argv[1]))
    A6, A12 = dual.moment(6), dual.moment(12)
    print("shells", len(dual.r), " R", dual.R, " curvature bound M <=", math.ceil(dual.M))
    print("G(0) =", float(sum(dual.w) - dual.D * dual.R**3 / 3))
    for name, lam in (("original", Q(1000, 1002)), ("improved", Q(998646, 10**6))):
        K, tail, cells, depth = dual.prove(lam)
        print(f"{name}: lam = {lam}: F > 0 on [0, {K}] with {cells} cells, depth {depth}; "
              f"F >= {float(tail):.6f} at k = {K}, increasing bound beyond")
        print("   ceiling, radii unchanged     ", up(lam * (A12 - 2 * A6) / 2))
        print("   ceiling, radii scaled by c   ", up(-lam * A6**2 / (2 * A12)))
    print("c^6 = A12/A6 =", float(A12 / A6), " c =", float(A12 / A6) ** (1 / 6))

    # Controls: these must be rejected.
    lam, k = Q(998647, 10**6), Q(590091310408, 10**10)
    assert 1 + ball(lam) * dual.value(k)[0] < 0
    print(f"control: lam = {lam} fails, F < 0 at k = {k}")
    bad = Dual(dual.r, [b * Q(101, 100) for b in dual.w], dual.D, dual.R)
    try:
        bad.prove(Q(1000, 1002))
    except ArithmeticError as e:
        print("control: weights * 1.01 fails,", e)
    else:
        raise AssertionError("bad weights accepted")
    # Control for the formula of F: pair the measure with exp(-|x|^2) in both spaces.
    r, w, D, R = ([float(v) for v in dual.r], [float(v) for v in dual.w], float(dual.D), float(dual.R))
    n = 60000
    real = 1 + sum(b * math.exp(-a * a) for a, b in zip(r, w)) - D * sum(
        t * t * math.exp(-t * t) for t in ((i + .5) * R / n for i in range(n))) * R / n
    n, L = 4000, 16.0
    dens = lambda k: k * k * math.exp(-k * k / 4) / (2 * math.sqrt(math.pi))
    four = sum(dens(k) * (1 + float(dual.value(Q(k))[0].mid())) for k in ((i + .5) * L / n for i in range(n))) * L / n
    print(f"control: pairing with exp(-|x|^2): {real:.9f} (space) {four:.9f} (frequency)")
    assert abs(real - four) < 1e-7


if __name__ == "__main__":
    main()
