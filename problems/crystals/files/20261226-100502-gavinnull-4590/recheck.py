"""Independent recheck of crystal-dual-rescale (primal-d26 and rescaled dual-R5).
Needs Python 3.9+ and mpmath. Usage: python recheck.py FOLDER_WITH_JSON
Primal: exact integer polynomials, positivity on (0,inf) by Descartes bisection
(no Sturm sequences). Dual: mpmath interval arithmetic, Taylor bound
F(k) >= F(m) - |F'(m)| h - M2 h^2/2 on [m-h, m+h], M2 = sum w r^2/3 + tau R^5/15.
"""
import json
import sys
from fractions import Fraction as Q
from math import comb, factorial, ceil, floor
from pathlib import Path
import mpmath
from mpmath import iv


def dec(q, up=False, places=12):
    n = (ceil if up else floor)(q * 10**places)
    s = '-' if n < 0 else ''
    n = abs(n)
    return f"{s}{n // 10**places}.{n % 10**places:0{places}d}"


# ---------- polynomials: integer lists, ascending ----------
def padd(p, q, c=1):
    a = list(p) + [0] * max(0, len(q) - len(p))
    for i, v in enumerate(q):
        a[i] += c * v
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def pmul(p, q):
    a = [0] * (len(p) + len(q) - 1)
    for i, u in enumerate(p):
        for j, v in enumerate(q):
            a[i + j] += u * v
    return a


def ppow(p, n):
    a = [1]
    for _ in range(n):
        a = pmul(a, p)
    return a


def taylor_shift(p, a):
    """coefficients of p(x + a), a integer or Fraction (Horner)."""
    out = [0]
    for c in reversed(p):
        out = padd(pmul(out, [a, 1]), [c])
    return out


def pval(p, x):
    v = 0
    for c in reversed(p):
        v = v * x + c
    return v


def no_sign_change(p):
    return all(c > 0 for c in p)


def positive_on(p, lo, hi):
    """Prove p > 0 on [lo, hi] (Fractions): substitute x = lo + (hi-lo) t/(1+t),
    multiply by (1+t)^deg; all coefficients > 0 => p > 0 on [lo, hi]."""
    n = len(p) - 1
    q = taylor_shift(p, lo)                       # p(lo + y)
    w = hi - lo
    q = [c * w**i for i, c in enumerate(q)]       # y = w u, u in [0,1]
    # u = t/(1+t): sum c_i t^i (1+t)^(n-i)
    r = [0]
    for i, c in enumerate(q):
        r = padd(r, [0] * i + ppow([1, 1], n - i), c)
    return no_sign_change(r)


def prove_positive(p, label, start=Q(0)):
    """p > 0 on [start, inf): find B with p(B+t) all coefficients > 0,
    then bisect [start, B]."""
    B = Q(1)
    while not no_sign_change(taylor_shift(p, B)):
        B *= 2
        if B > 2**40:
            return False, f'{label}: no positive tail'
    stack, pieces = [(start, B, 0)], 0
    while stack:
        a, b, d = stack.pop()
        if positive_on(p, a, b):
            pieces += 1
            continue
        if d > 40 or pval(p, a) <= 0:
            return False, f'{label}: not proved near {float(a)}'
        m = (a + b) / 2
        stack += [(a, m, d + 1), (m, b, d + 1)]
    return True, f'{label}: positive on [0,inf), degree {len(p)-1}, {pieces} pieces + tail from {B}'


def U(m):
    """Im[(1+ir)^m]/r as a polynomial in y = r^2 (binomial expansion)."""
    a = [0] * ((m + 1) // 2)
    for j in range(1, m + 1, 2):
        a[(j - 1) // 2] += comb(m, j) * (-1) ** ((j - 1) // 2)
    return a or [0]


def primal_poly(p, s):
    """D * s^12 y^6 (1+y)^N [V(sr) - h(r)], integer polynomial in y = r^2."""
    D = 1
    for c in p:
        D = D * c.denominator // __import__('math').gcd(D, c.denominator)
    P = [int(c * D) for c in p]
    N = len(P) + 3
    hp = [0]   # (1+y)^N h(r) * D
    for n, c in enumerate(P):
        hp = padd(hp, pmul(U(n + 4), ppow([1, 1], N - n - 4)), c * factorial(n + 3))
    a, b = s.numerator, s.denominator    # s^12 y^6 V(sr) = 1 - 2 s^6 y^3
    left = pmul(ppow([1, 1], N), padd([b**12], [0, 0, 0, -2 * a**6 * b**6]))
    left = [D * v for v in left]
    return padd(left, [0] * 6 + hp, -a**12), P, D


def primal(data):
    p = [Q(c) for c in data['p']]
    s = Q(data['s'])
    G, P, D = primal_poly(p, s)
    okA, msgA = prove_positive(P, 'A  p(k)')
    okB, msgB = prove_positive(G, 'B  V(sr)-h(r)')
    print(msgA)
    print(msgB)
    lb = Q(-sum(c * factorial(n + 4) for n, c in enumerate(P)), 2 * D)
    print('primal lower bound -h(0)/2 =', dec(lb), '(rounded down)')
    # positive control: closed form vs numerical quadrature at r = 0.7, 2.3
    mpmath.mp.dps = 30
    for r in (Q(7, 10), Q(23, 10)):
        closed = sum(c * factorial(n + 3) * Q(pval(U(n + 4), r * r)) / (1 + r * r) ** (n + 4)
                     for n, c in enumerate(p))
        mc = [mpmath.mpf(c.numerator) / c.denominator for c in p]
        rr = mpmath.mpf(r.numerator) / r.denominator
        quad = mpmath.quad(lambda k: k**4 * mpmath.exp(-k) * mpmath.polyval(mc[::-1], k)
                           * mpmath.sin(k * rr) / (k * rr), mpmath.linspace(0, 240, 25))
        print(f'control h({float(r)}): closed {float(closed):.12f} quad {float(quad):.12f}')
    # negative control: p * 999/1000 -> some r with G < 0
    Gbad, _, _ = primal_poly([c * Q(999, 1000) for c in p], s)
    neg = [r for r in (Q(i, 100) for i in range(50, 300)) if pval(Gbad, r * r) < 0]
    print('control p*0.999: B fails at', len(neg), 'grid points r in [0.5,3), first r =', neg[0] if neg else None)
    okbad, _ = prove_positive(Gbad, 'Bbad')
    assert okA and okB and neg and not okbad
    return lb


# ---------- dual ----------
class Dual:
    def __init__(self, data, scale=Q(1)):
        self.sh = [(Q(r), Q(w) * scale) for r, w in data['shells']]
        self.R, self.tau = Q(data['R']), Q(data['tau'])
        iv.prec = 120
        self.ish = [(iv.mpf([r.numerator, r.numerator]) / r.denominator,
                     iv.mpf(w.numerator) / w.denominator) for r, w in self.sh]
        self.iR = iv.mpf(self.R.numerator) / self.R.denominator
        self.itau = iv.mpf(self.tau.numerator) / self.tau.denominator
        self.F0 = 1 + sum(w for _, w in self.sh) - self.tau * self.R**3 / 3
        self.M2 = sum(w * r * r for r, w in self.sh) / 3 + self.tau * self.R**5 / 15
        self.S = sum(w / r for r, w in self.sh)

    def F(self, k):
        """interval enclosure of F and F' at rational k > 0."""
        k = iv.mpf(k.numerator) / k.denominator
        f, df = iv.mpf(1), iv.mpf(0)
        for r, w in self.ish:
            x = k * r
            sx, cx = iv.sin(x), iv.cos(x)
            f += w * sx / x
            df += w * r * (x * cx - sx) / (x * x)
        x = k * self.iR
        sx, cx = iv.sin(x), iv.cos(x)
        j = (sx - x * cx) / x**3
        dj = sx / x**2 - 3 * (sx - x * cx) / x**4
        f -= self.itau * self.iR**3 * j
        df -= self.itau * self.iR**4 * dj
        return f, df

    def tail_start(self, target):
        K = Q(1)
        while 1 - self.S / K - self.tau * (1 + K * self.R) / K**3 <= target:
            K *= 2
        return K

    def certify(self, target):
        """prove F(k) >= target for all k >= 0 (target a Fraction)."""
        it = iv.mpf(target.numerator) / target.denominator
        assert self.F0 > target
        k0 = Q(1, 256)          # F(k) >= F(0) - M2 k^2/2 on [0, k0] since F'(0) = 0
        assert self.F0 - self.M2 * k0**2 / 2 > target
        K = self.tail_start(target)
        M2 = iv.mpf(self.M2.numerator) / self.M2.denominator
        stack = [(k0 + (K - k0) * i / 64, k0 + (K - k0) * (i + 1) / 64, 0) for i in reversed(range(64))]
        evals, depth, worst = 0, 0, None
        while stack:
            a, b, d = stack.pop()
            m, h = (a + b) / 2, (b - a) / 2
            f, df = self.F(m)
            evals += 1
            ih = iv.mpf(h.numerator) / h.denominator
            low = f - abs(df) * ih - M2 * ih * ih / 2
            if low.a > it.b:
                depth = max(depth, d)
                continue
            if f.b < it.a:
                return False, f'fails at k = {m} (F <= {mpmath.mpf(f.b)})', evals
            if d > 60:
                return False, f'undecided near {float(m)}', evals
            stack += [(a, m, d + 1), (m, b, d + 1)]
        return True, f'F >= target on [0,{K}] ({evals} interval evaluations, depth {depth}); tail k >= {K}', evals


def fmin(dual):
    mpmath.mp.dps = 40
    sh = [(mpmath.mpf(r.numerator) / r.denominator, mpmath.mpf(w.numerator) / w.denominator) for r, w in dual.sh]
    R, tau = mpmath.mpf(dual.R.numerator) / dual.R.denominator, mpmath.mpf(dual.tau.numerator) / dual.tau.denominator

    def F(k):
        return 1 + sum(w * mpmath.sin(k * r) / (k * r) for r, w in sh) - tau * (mpmath.sin(k * R) - k * R * mpmath.cos(k * R)) / k**3
    from math import sin, cos
    fs = [(float(r), float(w)) for r, w in sh]
    fR, ft = float(R), float(tau)

    def f(k):
        return 1 + sum(w * sin(k * r) / (k * r) for r, w in fs) - ft * (sin(k * fR) - k * fR * cos(k * fR)) / k**3
    best = min((f(i / 200), i / 200) for i in range(1, 200 * 256))
    k = mpmath.findroot(lambda t: mpmath.diff(F, t), mpmath.mpf(best[1]))
    return k, F(k)


def dual(data):
    d = Dual(data)
    A = {n: sum(w / r**n for r, w in d.sh) + d.tau * d.R**(3 - n) / (n - 3) for n in (6, 12)}
    print('F(0) =', dec(d.F0), ' M2 =', dec(d.M2, True, 3), ' sum w/r =', dec(d.S, True, 3))
    print('A6 =', dec(A[6]), ' A12 =', dec(A[12]), '(rounded down)')
    print('E(lambda=1,c=1) = A12/2 - A6 =', dec(A[12] / 2 - A[6], True))
    k, m = fmin(d)
    lam_star = 1 / (1 - m)
    print('floating min F: k* =', mpmath.nstr(k, 15), ' F(k*) =', mpmath.nstr(m, 15),
          ' lambda* = 1/(1-F(k*)) =', mpmath.nstr(lam_star, 15))
    lo, hi = Q('1.00326016176'), Q('1.00326016177')
    ok, msg, _ = d.certify(1 - 1 / lo)
    print('lambda = 1.00326016176:', 'PROVED' if ok else 'NOT PROVED', msg)
    kw = Q('60.0965623')
    f, _ = d.F(kw)
    t = 1 - 1 / hi
    it = iv.mpf(t.numerator) / t.denominator
    print('control lambda = 1.00326016177: F(60.0965623) in', mpmath.nstr(f.a, 17), mpmath.nstr(f.b, 17),
          ' target', mpmath.nstr(mpmath.mpf(t.numerator) / t.denominator, 17), ' fails:', f.b < it.a)
    bound = -lo * A[6]**2 / (2 * A[12])
    print('upper bound -lambda A6^2/(2 A12) =', dec(bound, True), '(rounded up)')
    # negative control: weights * 1.01 must fail F >= 0
    ok2, msg2, _ = Dual(data, Q(101, 100)).certify(Q(0))
    print('control w*1.01, target 0:', 'PROVED' if ok2 else 'NOT PROVED', msg2)
    assert ok and f.b < it.a and not ok2
    return bound


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    primal(json.loads((folder / 'primal-d26.json').read_text(encoding='utf-8')))
    dual(json.loads((folder / 'dual-R5.json').read_text(encoding='utf-8')))
