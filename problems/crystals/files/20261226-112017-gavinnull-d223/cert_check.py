"""Independent exact check of the lj-neighbor-shell certificate (data.json).

Written from the record's definitions, not from the author's verify.py.
  h(v) = int_0^inf e^-k k^4 p(k) sinc(kv) dk,  y = v^2 = (r/2)^2,
  int_0^inf e^-k k^n sin(kv) dk = n! Im (1+iv)^(n+1) / (1+v^2)^(n+1), hence
  h = H(y)/(1+y)^84,  H = sum_j p_j (j+3)! (1+y)^(80-j) I_(j+4)(y),
  I_n(y) = Im((1+i sqrt y)^n)/sqrt y = sum_{m odd} C(n,m) (-1)^((m-1)/2) y^((m-1)/2).
Space condition V(r)+G(r)-h(r/2) >= 0, multiplied by 4096 y^6 (1+y)^84 > 0:
  K(y) = (1 - 128 y^3 + 4096 y^6 G)(1+y)^84 - 4096 y^6 H(y) >= 0.
Certification: on [lo,hi] write K(lo+(hi-lo)s) = sum c_k s^k with exact integers;
for s in [0,1] it is >= c_0 + sum_{k>=1} min(c_k,0). If that is not > 0, bisect.
[z,inf) is mapped to t in [0,1] by y = z + (1-t)/t (times t^deg).
All arithmetic is exact (Python integers / fractions). Covers every r > 0, k >= 0.
Usage: python cert_check.py DATA.json [scale_p|shrink_w|no_shells|drop_one]
"""
import json, sys, time
from fractions import Fraction as Q
from math import comb, factorial, lcm
from mpmath import mp, mpf, quad, sin, exp, inf as mpinf

DELTA, CUT = Q('0.91'), Q('1.32')


def padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, z in enumerate(b):
                out[i + j] += x * z
    return out


def pscale(a, c):
    return [c * x for x in a]


def ppow1(n):                       # (1+y)^n
    return [comb(n, i) for i in range(n + 1)]


def Hpoly(p):
    top = len(p) - 1 + 4
    H = [Q(0)]
    for j, pj in enumerate(p):
        n = j + 4
        I = [0] * ((n - 1) // 2 + 1)
        for m in range(1, n + 1, 2):
            I[(m - 1) // 2] += comb(n, m) * (-1) ** ((m - 1) // 2)
        H = padd(H, pscale(pmul(ppow1(top - n), I), pj * factorial(j + 3)))
    return H, top


def G_of(rows, r):
    """sum_j lambda_j g_j(r); interval conventions exactly as in the record."""
    v = Q(0)
    for a, b, lo, hi, L, w in rows:
        if a <= r <= b: v += w
        if 0 < r < DELTA: v -= 15 * w
        if DELTA <= r < lo: v -= Q(5, 2) * w
        if hi < r < CUT: v -= Q(5, 2) * w
        if CUT <= r < L: v -= 2 * w
    return v


def to_int(poly):
    d = lcm(*[Q(c).denominator for c in poly])
    return [int(Q(c) * d) for c in poly]


def taylor_shift(c, a):             # coefficients of P(x+a), a integer
    c = list(c)
    n = len(c)
    for i in range(n):
        for k in range(n - 2, i - 1, -1):
            c[k] += a * c[k + 1]
    return c


def on_unit(c, stats, depth=0):
    """c: integer coefficients in s; prove sum c_k s^k > 0 for s in [0,1]."""
    stats['nodes'] += 1
    if c[0] + sum(x for x in c[1:] if x < 0) > 0:
        stats['leaves'] += 1
        stats['depth'] = max(stats['depth'], depth)
        return True
    if c[0] <= 0 or sum(c) <= 0 or depth > 60:
        return False
    n = len(c) - 1
    left = [x << (n - k) for k, x in enumerate(c)]           # s -> s/2, times 2^n
    right = taylor_shift(left, 1)                            # s -> (1+s)/2
    return on_unit(left, stats, depth + 1) and on_unit(right, stats, depth + 1)


def positive_on(poly, lo, hi, stats):
    """poly with rational coeffs > 0 on [lo,hi] (hi None means [lo,inf))."""
    P = to_int(poly)
    while P and P[-1] == 0: P.pop()
    n = len(P) - 1
    D = lo.denominator if hi is None else lcm(lo.denominator, hi.denominator)
    A = int(lo * D)
    Qx = [P[i] * D ** (n - i) for i in range(n + 1)]      # D^n P(x/D)
    Qx = taylor_shift(Qx, A)                               # D^n P((A+x)/D)
    if hi is not None:
        Wn = int((hi - lo) * D)
        c = [Qx[k] * Wn ** k for k in range(n + 1)]        # x = Wn s
    else:
        # sum_k Qx_k (x)^k with x = D(1-t)/t -> times t^n: sum_k Qx_k D^k (1-t)^k t^(n-k)
        c = [0] * (n + 1)
        for k in range(n + 1):
            coef = Qx[k] * D ** k
            if coef:
                for i in range(k + 1):
                    c[n - k + i] += coef * comb(k, i) * (-1) ** i
    return on_unit(c, stats)


def main():
    path = sys.argv[1]
    control = sys.argv[2] if len(sys.argv) > 2 else None
    d = json.load(open(path, encoding='utf-8'))
    s = Q(d['s'])
    p = [Q(x) for x in d['p']]
    rows = [tuple(Q(x) for x in r) for r in d['shells']]
    assert s == 2 and len(p) == 81
    if control == 'scale_p': p = [x * Q(10000001, 10000000) for x in p]
    if control == 'shrink_w': rows = [r[:5] + (r[5] * Q(999, 1000),) for r in rows]
    if control == 'no_shells': rows = []
    if control == 'drop_one':
        k = max(range(len(rows)), key=lambda i: rows[i][5])
        rows = rows[:k] + rows[k + 1:]
    if control: print('CONTROL:', control)
    t0 = time.time()
    assert all(r[5] > 0 for r in rows), 'multipliers must be positive'

    st = dict(nodes=0, leaves=0, depth=0)
    okp = positive_on(p, Q(0), None, st)
    print('p(k) > 0 on [0,inf):', okp, st)

    H, top = Hpoly(p)
    mp.dps = 80
    pf = [mpf(c.numerator) / c.denominator for c in p]
    for v in ['0.3', '0.4875', '0.7']:
        yy = Q(v) ** 2
        val = sum(c * yy ** i for i, c in enumerate(H)) / (1 + yy) ** top
        f = lambda k: exp(-k) * k ** 4 * sum(c * k ** i for i, c in enumerate(pf)) * sin(k * mpf(v)) / (k * mpf(v))
        print('  h(%s): closed form %.15g  quadrature %.15g' % (v, float(val), float(quad(f, [0, 10, 20, 40, 60, 90, 120, 160, 250, 400, mpinf]))))

    bps = sorted({DELTA, CUT} | {x for r in rows for x in r[:5]})
    edges = [Q(0)] + bps
    base = pmul([1, 0, 0, -128], ppow1(top))
    W = pmul([0] * 6 + [4096], ppow1(top))
    HY = pmul([0] * 6 + [4096], H)
    ok_space, st = True, dict(nodes=0, leaves=0, depth=0)
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        g = G_of(rows, (lo + hi) / 2 if hi is not None else lo + 1)
        K = padd(padd(base, pscale(W, g)), pscale(HY, -1))
        if not positive_on(K, (lo / s) ** 2, None if hi is None else (hi / s) ** 2, st):
            ok_space = False
            print('  not certified on r in [%s, %s], G=%.6g' % (float(lo), hi and float(hi), g))
            top_r = hi if hi is not None else lo + 2
            pts = [lo + (top_r - lo) * Q(k, 4000) for k in range(1, 4000)]
            vals = [(sum(cf * ((r / s) ** 2) ** j for j, cf in enumerate(K)), r) for r in pts]
            vmin, rmin = min(vals)
            if vmin < 0:
                print('  exact counterexample: K < 0 at r = %s (value %.3e)' % (rmin, vmin))
            break
        if lo > 0 and G_of(rows, lo) < min(G_of(rows, (edges[i - 1] + lo) / 2), g):
            ok_space = False
            print('  breakpoint value too small at', lo)
            break
    print('space condition for all r>0:', ok_space, 'pieces=%d' % (len(edges)), st)

    h0 = sum(c * factorial(i + 4) for i, c in enumerate(p))
    assert h0 == H[0]
    price = 5 * sum(r[5] for r in rows)
    bound = h0 / 2 + price
    print('h(0)/2 = %.13f  5*sum(lambda) = %.13f  total = %.13f' % (h0 / 2, price, bound))
    print('total <= 9.115582910 (exact):', bound <= Q('9.115582910'))
    print('certificate valid:', okp and ok_space, ' time %.1fs' % (time.time() - t0))


if __name__ == '__main__':
    main()
