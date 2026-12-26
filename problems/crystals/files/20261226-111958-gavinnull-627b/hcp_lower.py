"""Exact lower bound on the HCP energy per atom, for every axial ratio c in [C_LO, C_HI] and every scale
(standard library only, rational arithmetic).

Basal spacing 1. Squared distances from an atom are i^2+ij+j^2 + k^2 c^2 (same sublattice) and
i^2+ij+j^2+i+j+1/3 + (k+1/2)^2 c^2 (other sublattice); both sublattices see the same multiset.
With S_n = sum |v|^-n, the minimum over all scales is -S6^2 / (2 S12).
Every squared distance is alpha + beta c^2 with alpha, beta >= 0, so S6 and S12 decrease in c.
On [c1, c2]: S6 <= S6(c1) = truncated sum + tail, S12 >= truncated sum at c2.
Tail (|v| > R, minimum distance >= d, h = d/2, U = R - d): balls B(v, h) are disjoint, lie in |x| > R - h,
and |v| >= |x| - h on them, so the tail is at most (3/h^3) (U^-3/3 + h U^-4/2 + h^2 U^-5/5).
Usage: python hcp_lower.py [target]   (default target -8.644253056)
"""
import sys
from fractions import Fraction as Fr

C_LO, C_HI, R = Fr(16, 10), Fr(167, 100), 12
TARGET = Fr(sys.argv[1]) if len(sys.argv) > 1 else Fr("-8.644253056")

terms = {}
for i in range(-19, 20):
    for j in range(-19, 20):
        for k in range(-10, 11):
            for alpha, beta in ((Fr(i * i + i * j + j * j), Fr(k * k)),
                                (Fr(i * i + i * j + j * j + i + j) + Fr(1, 3), Fr(2 * k + 1, 2) ** 2)):
                if alpha or beta:
                    terms[alpha, beta] = terms.get((alpha, beta), 0) + 1
R2 = R * R
# the loops cover every point with |v| <= R once c >= C_LO: |i + 1/3|, |j + 1/3| <= sqrt(2) R < 17.4, |k| <= R / C_LO = 7.5
assert 2 * R2 < 18 ** 2 and R / C_LO + 1 < 10
ONE = 1 << 100


def sums(c):
    """S6 rounded up and S12 rounded down (each term to a multiple of 2^-100), over |v| <= R."""
    c2 = c * c
    near = [(alpha + beta * c2, m) for (alpha, beta), m in terms.items() if alpha + beta * c2 <= R2]
    s6 = sum(-((-m * ONE * q.denominator ** 3) // q.numerator ** 3) for q, m in near)
    s12 = sum((m * ONE * q.denominator ** 6) // q.numerator ** 6 for q, m in near)
    return Fr(s6, ONE), Fr(s12, ONE), min(q for q, _ in near)


def tail(d):
    h, U = d / 2, R - d
    return 3 / h ** 3 * (1 / (3 * U ** 3) + h / (2 * U ** 4) + h * h / (5 * U ** 5))


def bound(c1, c2):
    s6, _, qmin = sums(c1)
    d = Fr(98, 100)
    assert d * d <= qmin
    s6 += tail(d)
    _, s12, _ = sums(c2)
    return -s6 * s6 / (2 * s12)


todo, worst, pieces = [(C_LO, C_HI)], None, 0
while todo:
    a, b = todo.pop()
    e = bound(a, b)
    if e > TARGET:
        pieces += 1
        worst = e if worst is None or e < worst else worst
    else:
        assert b - a > Fr(1, 10 ** 6), "no certificate"
        m = (a + b) / 2
        todo += [(a, m), (m, b)]
print(f"c in [{float(C_LO)}, {float(C_HI)}]: {pieces} intervals, R = {R}, tail <= {float(tail(Fr(98, 100))):.6f}")
low = Fr((worst * 10 ** 9).__floor__(), 10 ** 9)  # exact worst bound rounded down to 1e-9
assert low > TARGET
print(f"HCP energy per atom > {float(low):.9f} > target {float(TARGET)} : True (every scale)")
