"""Exact check: 10 integer vectors with every pairwise angle in [57,63] or [96,180] degrees.

Standard library only. pi is enclosed with Machin's formula, cos with alternating Taylor sums.
Usage: python check_ten.py [ten.json]
"""
import json, math, sys
from fractions import Fraction as Q
from pathlib import Path


def atan_inv(n, terms):
    return sum(Q((-1) ** j, (2 * j + 1) * n ** (2 * j + 1)) for j in range(terms))


# Alternating series: an even number of terms underestimates, an odd number overestimates.
PI_LO = 16 * atan_inv(5, 12) - 4 * atan_inv(239, 11)
PI_HI = 16 * atan_inv(5, 11) - 4 * atan_inv(239, 12)
assert Q(314159, 100000) < PI_LO < PI_HI < Q(314160, 100000)


def cos_bounds(deg):
    """Rational lo <= cos(deg degrees) <= hi for 0 < deg <= 96 (x < 2, terms decrease after k=0)."""
    def partial(x, n):
        return sum(Q((-1) ** k) * x ** (2 * k) / math.factorial(2 * k) for k in range(n))
    xl, xh = Q(deg) * PI_LO / 180, Q(deg) * PI_HI / 180
    assert 0 < xl and xh < 2
    lo = min(partial(xh, 12), partial(xh, 13))   # cos is decreasing on [0, pi]
    hi = max(partial(xl, 12), partial(xl, 13))
    return lo, hi


def violations(vec, s):
    """Pairs NOT certified to lie in [57+s, 63-s] U [96+s, 180] degrees (s >= 0)."""
    c_hi = cos_bounds(57 + s)[0]      # cos must be <= cos(57+s): use its lower bound
    c_lo = cos_bounds(63 - s)[1]      # cos must be >= cos(63-s): use its upper bound
    c_far = cos_bounds(84 - s)[1]     # -cos must be >= sin(6+s) = cos(84-s): use its upper bound
    bad = 0
    for i in range(len(vec)):
        for j in range(i + 1, len(vec)):
            u, v = vec[i], vec[j]
            g = sum(a * b for a, b in zip(u, v))
            n = sum(a * a for a in u) * sum(b * b for b in v)
            if g > 0:
                ok = c_lo ** 2 * n <= g * g <= c_hi ** 2 * n
            else:
                ok = g < 0 and g * g >= c_far ** 2 * n
            bad += not ok
    return bad


def main(path):
    vec = json.loads(Path(path).read_text(encoding='utf-8'))
    assert len(vec) == 10 and all(len(v) == 3 and all(isinstance(c, int) for c in v) for v in vec)
    assert all(any(v) for v in vec)
    angles = sorted(math.degrees(math.acos(sum(a * b for a, b in zip(u, v)) /
                                           math.sqrt(sum(a * a for a in u) * sum(b * b for b in v))))
                    for k, u in enumerate(vec) for v in vec[k + 1:])
    print('angles (float): %d in [57,63], %d >= 96, min %.4f max %.4f' % (
        sum(a < 80 for a in angles), sum(a > 80 for a in angles), angles[0], angles[-1]))
    assert violations(vec, 0) == 0
    print('exact: all 45 angles in [57,63] U [96,180]')
    assert violations(vec, Q(2, 5)) == 0
    print('exact: all 45 angles in [57.4,62.6] U [96.4,180]')
    bad = violations(vec, Q(1, 2))
    assert bad > 0
    print('control: %d pairs fail for [57.5,62.5] U [96.5,180]' % bad)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('ten.json'))
