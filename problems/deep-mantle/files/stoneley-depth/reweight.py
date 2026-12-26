"""A finite check for a continuum of moving denominators, dainuofei, CC BY 4.0.

See README for the polarization argument. Arithmetic here is integer or rational
after accepting the computed map values and response vectors as given.
"""

from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import lcm

import numpy as np


def corners(lo, hi):
    return np.array(list(product(*zip(lo, hi, strict=True))), dtype=object)


def enclose(c, e, a, x_pair, z, stress=False):
    """Bound Q at all allowed readings, even varying the five weights independently."""
    # c and e use the decimal file convention; a,x,z use the computed floats.
    raw = np.stack((a, *x_pair, z))
    D = lcm(100, *(float(v).as_integer_ratio()[1] for v in raw.flat))

    def exact(v):
        n, d = float(v).as_integer_ratio()
        return n * (D // d)

    def hundredths(v):
        u = np.rint(v * 100)
        np.testing.assert_allclose(v, u / 100, atol=1e-14, rtol=0)
        return u.astype(int).astype(object) * (D // 100)

    c = hundredths(c)
    a, fixed, lifted, z = np.vectorize(exact, otypes=[object])(raw)
    obs = hundredths(e)
    radius = obs
    if stress:
        obs = obs + D // 100
        radius = obs + np.array([4, 4, 4, 4, 20], dtype=object)[:, None] * (D // 100)
    # W represents one weight unit. Round lower endpoints down and upper ones up.
    W = 10**15
    base = W * D**2
    lo = base // np.sum((abs(c) + obs) ** 2, axis=1)
    hi = -((-base) // np.sum(np.maximum(abs(c) - obs, 0) ** 2, axis=1))
    assert min(lo) > 0 and np.all(hi >= lo)
    T, H = corners(lo[:3], hi[:3]), corners(lo[3:], hi[3:])
    # Coefficient 0 is the centre; 1:26 multiply independent t_i in [-1,1].
    C = np.empty((26, 5, 5), dtype=object)
    C[0] = c - a
    C[1:] = np.eye(25, dtype=object).reshape(25, 5, 5) * radius

    def terms(x):
        S = T @ (x[:3] ** 2).sum(1)
        Z = T @ (x[:3] * z[:3]).sum(1)
        N = T @ (x[:3] * C[:, :3]).sum(2).T
        assert min(S) > 0
        # V/S is the shift of prediction. U/S is the sum of the two residuals.
        V = S[:, None, None] * z[3:] - Z[:, None, None] * x[3:]
        U = 2 * (x[3:] * N[:, :, None, None] - S[:, None, None, None] * C[:, 3:])
        U[:, 0] += V
        left = (H[:, None, :, None] * V).reshape(4, 8, 10)
        P = (left @ U.reshape(8 * 26, 10).T).reshape(4, 8, 8, 26)
        # Continuous R_LL over all training readings lies between these ratio bounds.
        span = abs(N[:, 1:]).sum(1)
        ranges = []
        for off in (0, Z):
            mid = N[:, 0] - off
            r = []
            for sign, op in [(-1, min), (1, max)]:
                r.append(F(3, 10) + op(map(F, mid + sign * span, S)))
            ranges.append(r)
        return S, P + P.swapaxes(1, 2), ranges

    f, pf, rf = terms(fixed)
    l, pl, rl = terms(lifted)
    # Symmetrize over four training-weight vertices: 330 multisets, six
    # assignments to the fixed pair and two orders within each pair.
    keys = np.array(list(combinations_with_replacement(range(8), 4)))
    n = len(keys)
    numerator = np.zeros((4, n, 26), dtype=object)
    denominator = np.zeros(n, dtype=object)
    for i, j in combinations(range(4), 2):
        h, k = keys[:, [i, j]].T
        p, q = np.delete(keys, [i, j], axis=1).T
        ff, ll = f[h] * f[k], l[p] * l[q]
        numerator += pl[:, p, q] * ff[:, None] - pf[:, h, k] * ll[:, None]
        denominator += 4 * base * ff * ll  # order sum times test-set size
    assert min(denominator) > 0
    span = abs(numerator[:, :, 1:]).sum(2)
    limits = []
    for sign, op in [(-1, min), (1, max)]:
        b = numerator[:, :, 0] + sign * span
        limits.append(op(op(map(F, row, denominator)) for row in b))

    # If constrained to [-4,4], only fixed-top fits can hit the upper endpoint.
    assert min(r[0] for r in rf + rl) > -4 and max(r[1] for r in rl) < 4
    X = fixed[3:]
    A = [F(v, 2 * base) for v in H @ (X**2).sum(1)]

    def slope(low, sign):
        residual10 = 37 * X + 10 * (low * z[3:] - C[0, 3:])
        p = H @ (X * residual10 + sign * 10 * abs(X) * radius[3:]).sum(1)
        return [F(v, 10 * base) for v in p]

    excess = max(0, rf[0][1] - 4)
    # Q includes +J_fixed,default and -J_fixed,heavy.
    default_loss = max(0, max(slope(0, 1))) * excess + max(A) * excess**2
    heavy_loss = min(0, min(slope(1, -1))) ** 2 / (4 * min(A))
    return limits, rf, rl, default_loss, heavy_loss


def check(g, ll, d, expected):
    """Two positive certificates and a concrete reversal at the thinner layer."""
    x = np.stack([g.shell(d, u) * ll[:5] for u in (391, 391 + d)])
    z = -2.3 * g.shell(0, d) * ll[:5]

    def evaluate(y):
        w = 1 / (y**2).sum(1)
        score = []
        coef = []
        for X in x:
            loss = []
            for data in (y - g.a, y - g.a - z):
                num = np.sum(w[:3, None] * X[:3] * data[:3])
                den = np.sum(w[:3, None] * X[:3] ** 2)
                R = 0.3 + num / den
                coef.append(R)
                r = data[3:] - (np.clip(R, -4, 4) - 0.3) * X[3:]
                loss.append(np.sum(w[3:, None] * r**2) / 2)
            score.append(loss[1] - loss[0])
        return score[1] - score[0], np.array(coef)

    np.testing.assert_allclose(evaluate(g.c)[0], expected, atol=1e-12, rtol=0)
    direction = np.sign(x[0]) * g.e
    direction[3:] *= -1
    Q, R = evaluate(g.c + direction)
    print(
        "Reweighted corner d, Q with cap, R before cap (fixed then lifted)",
        d,
        round(Q, 9),
        np.round(R, 6),
    )
    if d == 100:
        assert Q < -0.00013 and expected > 0 and max(abs(R)) < 4
        return
    assert R[1] > 4
    # A zero-radius control should recover the centre (up to weight rounding).
    near, *_ = enclose(g.c, np.zeros_like(g.e), g.a, x, z)
    np.testing.assert_allclose(np.array(near, float), expected, atol=1e-12, rtol=0)
    for stress in [False, True]:
        limits, rf, rl, default, heavy = enclose(g.c, g.e, g.a, x, z, stress)
        bound = limits[0] - default - heavy
        assert limits[0] < expected < limits[1] and bound > F(1, 400)
        if not stress:
            assert float(bound) <= Q
        print(
            "Reweighted box: d, stress, Q range (outer), cap penalties, capped lower bound",
            d,
            stress,
            np.round(list(map(float, [*limits, default, heavy, bound])), 9),
        )
        print("R enclosures, before cap (fixed then lifted)", np.round(np.array(rf + rl, float), 6))
