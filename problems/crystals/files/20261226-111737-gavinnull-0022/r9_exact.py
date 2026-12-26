"""Rigorous upper bound for an exactly hexagonal 9R arrangement.
Reads 9r.json, keeps the in-plane edge a, the height c and the fractional atom coordinates (all rational), and
replaces the rational approximations of sqrt 3 by the exact value: with the basis a1 = (a, 0, 0),
a2 = (a/2, a sqrt3/2, 0), a3 = (a/2, a sqrt3/6, c), a vector with fractional coordinates f has
|r|^2 = a^2 (f1 + f2/2 + f3/2)^2 + 3 a^2 (f2/2 + f3/6)^2 + c^2 f3^2, a rational number.
Pairs with r <= radius are summed exactly, each term rounded upwards; beyond r = 1 every pair is negative,
so leaving out distant pairs only raises the result (same rule as crystal.py upper).
Usage: python r9_exact.py 9r.json [RADIUS]"""
import itertools, json, math, sys
from fractions import Fraction as F
import numpy as np

data = json.load(open(sys.argv[1]))
radius = int(sys.argv[2]) if len(sys.argv) > 2 else 60
cell = [[F(x) for x in v] for v in data["cell"]]
atoms = [[F(x) for x in v] for v in data["atoms"]]
a, c = cell[0][0], cell[2][2]
assert cell[0][1] == cell[0][2] == cell[1][2] == 0 and cell[1][0] == cell[2][0] == a / 2
print("file: |a2|^2/|a1|^2 - 1 =", (cell[1][0] ** 2 + cell[1][1] ** 2) / a ** 2 - 1)

L = math.lcm(*(x.denominator for p in atoms for x in p))
k_at = [[int(x * L) for x in p] for p in atoms]
an, ad, cn, cd = a.numerator, a.denominator, c.numerator, c.denominator
Q = 36 * L * L * ad * ad * cd * cd          # |r|^2 = N / Q with N an integer
A, C = an * an * cd * cd, 36 * ad * ad * cn * cn

def n2(k1, k2, k3):
    return A * ((6 * k1 + 3 * k2 + 3 * k3) ** 2 + 3 * (3 * k2 + k3) ** 2) + C * k3 * k3

af, cf = float(a), float(c)
# in-plane part = (f1 + f3/3) a1 + (f2 + f3/3) a2, of length >= a sqrt3/2 * max |coefficient|
m3 = int(radius / cf) + 3
m12 = int(radius / (af * math.sqrt(3) / 2)) + m3 // 3 + 4
g = np.arange(-m12, m12 + 1)
one, Q3, R2 = 1 << 100, Q ** 3, F(radius) ** 2
total, count = 0, 0
for p, q in itertools.product(range(3), repeat=2):
    d = [k_at[p][i] - k_at[q][i] for i in range(3)]
    for t3 in range(-m3, m3 + 1):
        f3 = t3 + d[2] / L
        G1, G2 = np.meshgrid(g + d[0] / L, g + d[1] / L, indexing="ij")
        r2f = af * af * ((G1 + G2 / 2 + f3 / 2) ** 2 + 3 * (G2 / 2 + f3 / 6) ** 2) + cf * cf * f3 * f3
        for i, j in zip(*np.nonzero(r2f <= radius * radius + 1e-6)):
            N = n2(int(g[i]) * L + d[0], int(g[j]) * L + d[1], t3 * L + d[2])
            if N == 0:
                assert p == q
                continue
            if F(N, Q) <= R2:
                N3 = N ** 3
                total += -((one * Q3 * (2 * N3 - Q3)) // (N3 * N3))
                count += 1
# the box reaches beyond the radius: |f3| <= m3 - 2 is enough, and |coefficient| <= m12 - m3/3 - 2 in plane
assert (m3 - 2) * cf > radius and (m12 - m3 / 3 - 2) * af * math.sqrt(3) / 2 > radius
e = F(total, 2 * 3 * one)
print(f"radius {radius}: {count} pairs, exact hexagonal 9R energy per atom <= "
      f"-{math.floor(-e * 10 ** 12) // 10 ** 12}.{math.floor(-e * 10 ** 12) % 10 ** 12:012d} (rigorous)")
