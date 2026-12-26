"""Exact validation of both ends of the d=80, s=2 interval. No dependencies."""
import json
from fractions import Fraction as Q
from math import factorial, lcm, comb, floor, ceil
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def times(p):
    """Multiply by (1 + y)."""
    return [a+b for a, b in zip([0]+p, p+[0])]


def clear(p):
    den = lcm(*(v.denominator for v in p))
    return [int(v*den) for v in p], den


def gap(p, den, s):
    """Numerator of V(s sqrt(y)) - h(sqrt(y)), after positive scaling."""
    degree = len(p)+3
    num = [0]
    prev, im = [0], [1]
    for j in range(1, degree+1):
        num = times(num)
        if j >= 4:
            c = factorial(j-1)*p[j-4]
            for i, v in enumerate(im):
                num[i] += c*v
        # im[j] = Im((1+i sqrt(y))^j)/sqrt(y)
        tmp = times(prev)
        prev, im = im, [2*(im[i] if i < len(im) else 0)-v for i,v in enumerate(tmp)]
    a, b = s.numerator, s.denominator
    out = [0]*(degree+7)
    for i in range(degree+1):
        c = comb(degree, i)*den
        out[i] += c*b**12
        out[i+3] -= 2*c*(a*b)**6
        out[i+6] -= num[i]*a**12
    return out


def split(v):
    """de Casteljau at 1/2. Multiply both lists by 2^n to avoid divisions."""
    n = len(v)-1
    left, right = [], []
    for j in range(n+1):
        left.append(v[0] << (n-j))
        right.append(v[-1] << (n-j))
        v = [a+b for a,b in zip(v, v[1:])]
    return left, right[::-1]


def bern(p):
    # Coefficients of (1-t)^n * p(t/(1-t)) in the Bernstein basis.
    factors = [comb(len(p)-1, i) for i in range(len(p))]
    common = lcm(*factors)
    return [v*(common//f) for v,f in zip(p, factors)]


def positive(p):
    todo = [(bern(p), 0)]
    leaves = 0
    while todo:
        v, depth = todo.pop()
        if min(v) >= 0:
            leaves += 1
            continue
        require(depth < 100 and min(v[0], v[-1]) >= 0, 'not certified')
        left, right = split(v)
        todo.extend([(left, depth+1), (right, depth+1)])
    return leaves


def lower(data):
    s = Q(data['s'])
    p = list(map(Q, data['p']))
    require(s == 2 and len(p) == 81, 'wrong primal family')
    co, den = clear(p)
    print('Bernstein intervals A, B:', positive(co), positive(gap(co, den, s)))
    return -sum(v*factorial(i+4) for i,v in enumerate(p))/2


def row(kind, x, d, s):
    """Unscaled rational row A a <= b, where a is the spectral vector."""
    if kind == 'k':
        require(x >= 0, 'negative frequency')
        # Evaluate -6 times the basis functions of p.
        v = [Q(-1), 1-x/2]
        for j in range(1, d):
            v.append(((2*x-2*j-4)*v[-1]-j*v[-2])/(j+4))
        return v, Q(0)
    if kind == 'inf':
        require(x == 0, 'leading coefficient marker')
        return [Q(0)]*d + [Q(-1)], Q(0)
    require(kind == 'x' and -1 <= x < 1, 'bad space variable')
    # h/(2t^3) row. x=-1 represents the limit at infinite distance.
    t = (1+x)/2
    z = 1/(s**6*(1-t)**3)
    u = [Q(1), 2*x]
    for _ in range(d):
        u.append(2*x*u[-1]-u[-2])
    return u[1:], z*(t**3*z/2-1)


def upper(data):
    d, s = data['d'], Q(data['s'])
    require(d == 80 and s == 2, 'wrong dual family')
    res = [Q(j+2) for j in range(d+1)]
    total = Q(0)
    for kind, point, weight in data['dual']:
        a, b = row(kind, Q(point), d, s)
        w = Q(weight)
        require(w >= 0, 'negative dual weight')
        total += w*b
        res = [r+w*v for r,v in zip(res, a)]
    cost = 2*(d+3)**6*sum(map(abs, res))
    require(cost < Q(1,10**40), 'large scaled residual')
    print('Dual rows:', len(data['dual']), 'scaled residual < 1e-40')
    return total/(1+cost)


def crosscheck(primal, dual):
    """Verify all support rows a second way in the raw monomial basis."""
    d, s = dual['d'], Q(dual['s'])
    p = list(map(Q, primal['p']))
    # Invert the alternating binomial transform for the polynomial coefficients.
    c = [v*factorial(i+3)/2**i for i,v in enumerate(p)]
    a = [sum(comb(j,i)*c[j] for j in range(i,d+1)) for i in range(d+1)]
    require(sum((i+2)*v for i,v in enumerate(a)) == sum(factorial(i+4)*v for i,v in enumerate(p))/2,
            'origin check')
    for kind, point, weight in dual['dual']:
        x = Q(point)
        u, b = row(kind, x, d, s)
        value = sum(r*t for r,t in zip(a,u))
        require(value <= b, 'violated row')
        if kind == 'k':
            require(value == -6*sum(t*x**i for i,t in enumerate(p)), 'Laguerre check')
        elif kind == 'x' and x != -1:
            y = (1-x)/(1+x)
            h = Q(0)
            for i, coef in enumerate(p):
                n = i+4
                im = sum(comb(n,2*j+1)*(-y)**j for j in range((n+1)//2))
                h += coef*factorial(n-1)*im/(1+y)**n
            require(h == value*2/(1+y)**3, 'radial check')
            r2 = s*s*y
            require(r2**-6 - 2*r2**-3 == b*2/(1+y)**3, 'potential check')
    print('Checked basis conversions at', len(dual['dual']), 'rows')


def decimal(q, up=False):
    n = (ceil if up else floor)(q * 10**21)
    return f"{'-' if n < 0 else ''}{abs(n)//10**21}.{abs(n)%10**21:021d}"


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    def read(name):
        return json.loads((here/name).read_text(encoding='utf8'))
    lo, hi = lower(read('lower.json')), upper(read('upper.json'))
    crosscheck(read('lower.json'), read('upper.json'))
    require(0 <= hi-lo < Q(1, 10**18), 'gap')
    print(decimal(lo), '<= L(80,2) <=', decimal(hi, True))
    print('width < 1e-18')
    # A factor <1 can invalidate B even though A survives. Dropping one
    # positive dual multiplier must destroy the small-residual certificate.
    p = [Q(t) * Q(999, 1000) for t in read('lower.json')['p']]
    for test, arg in [(positive, gap(*clear(p), Q(2))), (upper, read('upper.json'))]:
        if test is upper:
            arg['dual'].pop()
        try:
            test(arg)
        except ValueError as exc:
            print('Control rejected:', exc)
        else:
            raise ValueError('missed a broken certificate')
