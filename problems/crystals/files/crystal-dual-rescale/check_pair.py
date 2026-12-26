"""Independent integer tests for the two certificates of crystal-two-point-limit.
Python 3.9+, standard library only. Supply the original record's data folder.
All polynomials are stored in ascending order. All answers are rounded outwards.
"""
from fractions import Fraction as Q
from math import factorial, gcd, lcm, ceil, floor
from pathlib import Path
import json
import sys


def check(ok, message):
    if not ok:
        raise ValueError(message)


def decimal(q, up=False, places=12):
    unit = 10 ** places
    n = (ceil if up else floor)(q * unit)
    return f"{'-' if n < 0 else ''}{abs(n)//unit}.{abs(n)%unit:0{places}d}"


def add(p, q, scale=1):
    a = [0] * max(len(p), len(q))
    a[:len(p)] = p
    for i, x in enumerate(q):
        a[i] += scale*x
    while a and a[-1] == 0:
        a.pop()
    return a


def times_one_plus_x(p):
    return add(p, [0] + p)


def primitive(p):
    g = gcd(*p)
    return [v // g for v in p]


def changes(seq):
    v = [x > 0 for x in seq if x]
    return sum(x != y for x, y in zip(v, v[1:]))


def sturm(p):
    """Count roots in (0, infinity). Remainders scaled by positive integers."""
    check(p and p[0] > 0 and p[-1] > 0, 'nonpositive endpoint')
    chain = [primitive(p)]
    d = [i*p[i] for i in range(1, len(p))]
    while d:
        r = chain[-1]
        chain.append(d)
        while len(r) >= len(d):
            # Multiply by |lc(d)|, cancel leading term, then strip content.
            c = r[-1] if d[-1] > 0 else -r[-1]
            r = add([abs(d[-1])*v for v in r], [0]*(len(r)-len(d)) + d, -c)
            r = primitive(r)
        d = [-v for v in r]
    check(len(chain[-1]) == 1, 'expected square-free polynomial')
    return changes(p[0] for p in chain), changes(p[-1] for p in chain)


def value(poly, t):
    a = 0
    for v in reversed(poly):
        a = a*t + v
    return a


def gap(p, denominator, s):
    """Build (1+x)^m * (sr)^12 * [V(sr)-H(r)] up to positive scaling."""
    x0, x1 = [], [1]  # Im(1+ir)^j / r at j=0,1
    numerator, power = [], [1]
    for j in range(1, len(p)+4):
        numerator = times_one_plus_x(numerator)
        power = times_one_plus_x(power)
        if j >= 4:
            numerator = add(numerator, x1, p[j-4] * factorial(j-1))
        x0, x1 = x1, add([2*v for v in x1], times_one_plus_x(x0), -1)
    a, b = s.numerator, s.denominator
    left = add([denominator*b**12*v for v in power], [0]*3 + power,
               -2*denominator*(a*b)**6)
    return add(left, [0]*6 + numerator, -a**12)


def primal(data):
    p = list(map(Q, data['p']))
    s = Q(data['s'])
    check(s > 0, 'scale')
    den = lcm(*(c.denominator for c in p))
    p = [int(c*den) for c in p]
    q = gap(p, den, s)
    for label, poly in [('A', p), ('B', q)]:
        v0, vi = sturm(poly)
        print(label, 'degree', len(poly)-1, 'Sturm variations', v0, vi)
        check(v0 == vi, 'positive root')
    energy = Q(-sum(v*factorial(i+4) for i, v in enumerate(p)), 2*den)
    print('Primal lower bound', decimal(energy))
    check(energy >= Q('-9.144302472'), 'original lower bound')
    # Controls: two roots, no root, and a spoiled B at r=13/20.
    check(sturm([2, -3, 1]) == (2, 0), 'two positive roots')
    a, b = sturm([1, 0, 1])
    check(a == b, 'no positive root')
    bad = gap([999*v for v in p], 1000*den, s)
    check(value(bad, Q(13, 20)**2) < 0, 'B control')


# Fixed-point complex arithmetic. For 0 <= q <= 3, base(q)/UNIT
# approximates exp(i*q) within 2048/UNIT in Euclidean norm.
UNIT = 1 << 96


def base(q):
    check(0 <= q <= 3, 'Taylor range')
    x = floor(q*UNIT)
    t = UNIT
    parts = [UNIT, 0, 0, 0]
    for j in range(1, 49):
        t = t*x // (j*UNIT)
        parts[j % 4] += t
    return parts[0]-parts[2], parts[1]-parts[3]


def cmul(a, b):
    c, s = a
    u, v = b
    return (c*u-s*v)//UNIT, (s*u+c*v)//UNIT


def powers(z, indices):
    # Addition chain with memoization. Each step has error <2/UNIT
    # relative to multiplying the two represented complex numbers exactly.
    seen = {1: z}

    def at(n):
        if n not in seen:
            seen[n] = cmul(at(n//2), at(n-n//2))
        return seen[n]
    return [at(j) for j in indices]


def curvature(shells, R, tau):
    # The signed density on u in [-R,R] is piecewise a + tau*u^2/4.
    a = sum(w/(2*r) for r, w in shells) - tau*R*R/4
    left, bound = Q(0), Q(0)
    for right, w in shells + [(R, Q(0))]:
        b = max(abs(a + tau*t*t/4) for t in (left, right))
        bound += 2*b*(right**3-left**3)/3
        a -= w/(2*right)
        left = right
    return bound


def evaluator(shells, R, tau, end):
    d = lcm(R.denominator, *(r.denominator for r, _ in shells))
    d *= max(1, ceil(Q(end, 3*d)))
    indices = [int(r*d) for r, _ in shells] + [int(R*d)]
    # (1+2050/UNIT)^n - 1 <= 4100*n/UNIT.
    err = 4100*max(indices)
    check(err < UNIT and 3**49 * UNIT < factorial(49), 'precision')
    coeff = [floor(UNIT*w/r) for r, w in shells]
    b, c = floor(UNIT*tau*R), floor(UNIT*tau)
    ae = len(coeff)*UNIT + sum(coeff)*err
    be, ce = UNIT + b*err, UNIT + c*err
    f0 = 1 + sum(w for r, w in shells) - tau*R**3/3

    def enclosure(k):
        if not k:
            return f0, f0
        j, h = k.numerator, k.denominator
        trig = powers(base(k/d), indices)
        co, si = trig[-1]
        a = sum(w*t[1] for w, t in zip(coeff, trig))
        den = UNIT**2 * j**3
        num = den + h*(j*j*a + j*h*b*co - h*h*c*si)
        rad = h*(j*j*ae + j*h*be + h*h*ce)
        return Q(num-rad, den), Q(num+rad, den)

    return enclosure


def certify(box, end, m2, target):
    lo, hi = Q(0), Q(end)
    stack = [(lo, hi, box(lo)[0], box(hi)[0], 0)]
    nodes, depth = 2, 0
    while stack:
        a, b, fa, fb, n = stack.pop()
        if min(fa, fb) >= target + m2*(b-a)**2/8:
            depth = max(depth, n)
            continue
        check(n < 60 and min(fa, fb) >= target, f'failed on {a}..{b}')
        mid = (a+b)/2
        fm = box(mid)[0]
        nodes += 1
        stack.extend([(a, mid, fa, fm, n+1), (mid, b, fm, fb, n+1)])
    print('Covered [0,', end, '] at', nodes, 'nodes; maximum depth', depth)


def dual(data):
    shells = sorted((Q(r), Q(w)) for r, w in data['shells'])
    R, tau = Q(data['R']), Q(data['tau'])
    check(R > 0 and tau >= 0 and all(0 < r <= R and w >= 0 for r, w in shells),
          'invalid shell or tail')
    low, high = Q('1.00326016176'), Q('1.00326016177')
    target = 1 - 1/low
    end = 256
    tail = 1 - sum(w/r for r, w in shells)/end - tau*(1+R*end)/end**3
    check(tail > target, 'tail')
    m2 = curvature(shells, R, tau)
    box = evaluator(shells, R, tau, end)
    print('Tail >=', decimal(tail), 'curvature <=', decimal(m2, up=True))
    witness = Q('60.0965623')
    left, right = box(witness)
    print('F at', witness, 'in', decimal(left, places=16), decimal(right, True, 16))
    check(right < 1-1/high, 'negative control did not fail')
    certify(box, end, m2, target)

    def moment(n):
        return sum(w/r**n for r, w in shells) + tau*R**(3-n)/(n-3)

    a6, a12 = moment(6), moment(12)
    print('A6, A12 rounded down', decimal(a6), decimal(a12))
    raw = a12/2 - a6
    tightened = -low*a6**2/(2*a12)
    print('Original upper bound', decimal(raw, up=True))
    print('Improved upper bound', decimal(tightened, up=True))
    check(raw <= Q('-8.847483574'), 'original upper bound')
    check(tightened <= Q('-8.878496067952'), 'new upper bound')


def control():
    # A unit shell at radius 1, with no exterior density, has F(1)=1+sin(1).
    box = evaluator([(Q(1), Q(1))], Q(1), Q(0), 3)
    lo, hi = box(Q(1))
    partial = 1 + sum(Q((-1)**i, factorial(2*i+1)) for i in range(10))
    check(partial < lo <= hi < partial + Q(1, factorial(21)), 'sine series')
    check(box(Q(0)) == (2, 2), 'unit shell mass')
    # A unit ball subtracted with tau=3 has F(0)=0.
    check(evaluator([], Q(1), Q(3), 3)(Q(0)) == (0, 0), 'ball mass')


if __name__ == '__main__':
    control()
    folder = Path(sys.argv[1])
    primal(json.loads((folder/'primal-d26.json').read_text(encoding='utf-8')))
    dual(json.loads((folder/'dual-R5.json').read_text(encoding='utf-8')))
