"""Finite detection limits in deterministic boxes. Original code: dainuofei, CC BY 4.0.
Only this file rounds the inputs (nearest 1e-8). Subsequent inequalities use integers
and rational numbers. No distribution, independence assumption or LP package.
"""
from fractions import Fraction as F
from itertools import combinations, product

UNIT = 10**8


def units(x):
    return round(float(x)*UNIT)


def strips(sizes, y, p, bars):
    """Project each pair onto a column intercept, with extra tolerance e not yet set.
    Observables, half-heights and e are in units of 1e-8 throughout this function.
    Returns triples lo,hi,r defining [lo-r*e, hi+r*e].
    """
    rows = []
    for i, j in combinations(range(len(sizes)), 2):
        u, v = int(sizes[i])**p, int(sizes[j])**p
        c = F(v*units(y[j])-u*units(y[i]), v-u)
        d = F(v*units(bars[j])+u*units(bars[i]), v-u)
        rows.append((c-d, c+d, F(v+u, v-u)))
    return rows


def project(sizes, y, p, bars):
    """One drift term L^-p per column. Also return the minima for free, ordered
    and shared intercepts and for width 0.01. All public outputs in g units.
    """
    if p not in (1, 2) or len(sizes) < 2 or not all(0 < a < b for a, b in zip(sizes, sizes[1:])):
        raise ValueError("need at least two distinct increasing sizes; p=1 or 2")
    if y.shape != bars.shape or y.shape != (len(sizes), 2) or (bars < 0).any():
        raise ValueError("expected paired measurements and nonnegative half-heights")
    Q, T = [strips(sizes, y[:, j], p, bars[:, j]) for j in (0, 1)]

    def need(low, high, shift=0):
        # Force every lower endpoint of low to be <= every upper of high + shift.
        return max((a-b-shift)/(s+t) for (a, _, s), (_, b, t) in product(low, high))

    free = max(0, need(Q, Q), need(T, T))
    ordered = max(free, need(Q, T))
    common = max(ordered, need(T, Q))
    w = units(.01)
    fixed = max(free, need(T, Q, w), need(Q, T, -w))

    def widths(e):
        r = units(e)
        if r < free:
            return None
        def interval(seq):
            return max(a-s*r for a, _, s in seq), min(b+s*r for _, b, s in seq)
        (q0, q1), (t0, t1) = interval(Q), interval(T)
        return float((t0-q1)/UNIT), float((t1-q0)/UNIT)

    return tuple(float(z/UNIT) for z in (free, ordered, common, fixed)), widths


def eliminate(rows):
    """Fourier-Motzkin elimination of the first unknown in rows left <= right."""
    pos = [r for r in rows if r[0] > 0]
    neg = [r for r in rows if r[0] < 0]
    out = [r[1:] for r in rows if r[0] == 0]
    for a, b in product(pos, neg):
        out.append(tuple(a[0]*v-b[0]*u for u, v in zip(a[1:], b[1:])))
    return out


def constraints(sizes, observed, errors, cap):
    n, d = cap.numerator, cap.denominator
    # Rows represent multiples of b,c,a and the right-hand side.
    rows = [(1, 0, 0, 0), (n, d, 0, 0), (n, -d, 0, 0)]
    for size, center, half in zip(sizes, observed, errors):
        k = int(size)
        if k < 6 or half < 0:
            raise ValueError("invalid size or tolerance")
        for s in [-1, 1]:
            rows.append((s*6*k, s*36, s*k*k, (s*units(center)+units(half))*k*k))
    return rows


def limits(inequalities):
    if any(a == 0 and b < 0 for a, b in inequalities):
        return None
    lower = max(F(b, a) for a, b in inequalities if a < 0)
    upper = min(F(b, a) for a, b in inequalities if a > 0)
    return (lower, upper) if lower <= upper else None


def column(sizes, observed, errors, cap):
    """Projection onto a of a+b*t+c*t^2 with t=6/L, b<=0 and |c|<=-cap*b.
    Integers throughout, coefficients in 1e-8 units. cap is a Fraction.
    """
    rows = constraints(sizes, observed, errors, cap)
    return limits(eliminate(eliminate(rows)))


def cone_widths(sizes, y, errors, cap):
    q, t = (column(sizes, ys, hs, cap) for ys, hs in zip(y.T, errors.T))
    if q is None or t is None:
        return None
    return (t[0]-q[1])/UNIT, (t[1]-q[0])/UNIT


def first_cap(sizes, y, errors, target=F(1, 100)):
    """Smallest admissible cap on the 1e-5 grid from 0 to 1/2, or None."""
    def ok(i):
        bounds = cone_widths(sizes, y, errors, F(i, 100000))
        return bounds is not None and bounds[0] <= target <= bounds[1]
    lo, hi = -1, 50000
    if not ok(hi):
        return None
    while hi-lo > 1:
        mid = (lo+hi)//2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi / 100000


def edges(rows):
    """All feasible (b,c) vertices as functions of the intercept a.
    For a fixed a, solve two active half-planes by Cramer's rule. Restrict
    the resulting affine b(a), c(a) to the interval satisfying every row.
    """
    result = []
    for (p, q, r, s), (u, v, w, z) in combinations(rows, 2):
        det = p*v-q*u
        if not det:
            continue
        b0, b1 = F(s*v-q*z, det), F(q*w-r*v, det)
        c0, c1 = F(p*z-s*u, det), F(r*u-p*w, det)
        feasible = limits([(i*b1+j*c1+k, h-i*b0-j*c0) for i, j, k, h in rows])
        if feasible is not None:
            result.append((*feasible, b0, b1, c0, c1))
    # An independent projection check against elimination.
    hull = (min(s[0] for s in result), max(s[1] for s in result)) if result else None
    if hull != limits(eliminate(eliminate(rows))):
        raise ArithmeticError("inconsistent intercept projections")
    return result


def future(sizes, y, errors, cap, width):
    """Range of T-Q at one further size for specified cap and limiting width.
    Both columns must fit the existing boxes with the same a_Q=a and a_T=a+w.
    """
    shift = width * UNIT
    Q = constraints(sizes, y[:, 0], errors[:, 0], cap)
    T = constraints(sizes, y[:, 1], errors[:, 1], cap)
    V = set()
    for q, t in product(edges(Q), edges([(i, j, k, h-k*shift) for i, j, k, h in T])):
        lo, hi = max(q[0], t[0]), min(q[1], t[1])
        if lo <= hi:
            for a in (lo, hi):
                b = (t[2]-q[2]) + a*(t[3]-q[3])
                c = (t[4]-q[4]) + a*(t[5]-q[5])
                V.add((b/UNIT, c/UNIT))
    if not V:
        return None

    def predict(size):
        t = F(6, size)
        d = [width+b*t+c*t*t for b, c in V]
        return min(d), max(d)

    return predict
