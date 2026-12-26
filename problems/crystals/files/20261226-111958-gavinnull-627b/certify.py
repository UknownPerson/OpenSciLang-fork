"""Exact check of a capped dual measure (standard library + mpmath interval arithmetic).

Data: JSON with fractions as strings
  R, tau          uniform density tau/(4 pi) on |x| >= R
  shells [[r,w]]  mass w on the sphere of radius r
  lam             multiplier for all non-origin mass (lam <= 1 allowed)
  cap_radius, K   claimed cap: lam * (mass with |x| <= cap_radius) <= K
Checks
  (1) w, tau >= 0, 0 < r, cap_radius < R
  (2) cap
  (3) F(k) = 1 + sum w sinc(k r) - tau (sin kR - kR cos kR)/k^3 >= 1 - 1/lam for all k >= 0
Prints the exact energy lam * (A12 - 2 A6) / 2, rounded up.
"""
import sys, json
from fractions import Fraction as Fr
from mpmath import iv, mp

iv.prec = 96

def I(x):
    x = Fr(x)
    return iv.mpf(x.numerator) / iv.mpf(x.denominator)

def load(path):
    d = json.load(open(path))
    R = Fr(d["R"]); tau = Fr(d["tau"]); lam = Fr(d["lam"])
    sh = [(Fr(a), Fr(b)) for a, b in d["shells"]]
    return R, tau, lam, sh, Fr(d["cap_radius"]), Fr(d["K"])

def ceil_dec(x, n=9):
    q = 10**n
    return -((-x.numerator * q) // x.denominator)

def energy(R, tau, lam, sh):
    A6 = sum(w / r**6 for r, w in sh) + tau * R**-3 / 3
    A12 = sum(w / r**12 for r, w in sh) + tau * R**-9 / 9
    return lam * (A12 - 2 * A6) / 2

def curvature(R, tau, sh):
    """Upper bound for |F''| = |int u^2 g(u) du| <= 2 int_0^inf u^2 |g(u)| du,
    g = projected density: sum_{r_i >= u} w_i/(2 r_i) - tau (R^2 - u^2)/4 on [0,R]."""
    pts = sorted(set([Fr(0), R] + [r for r, _ in sh]))
    def g(u, side):  # side=+1: right limit, -1: left limit
        s = sum((w / (2 * r) for r, w in sh if (r > u or (r == u and side < 0))), Fr(0))
        if u < R or (u == R and side < 0):
            s -= tau * (R * R - u * u) / 4
        return s
    tot = Fr(0)
    for a, b in zip(pts, pts[1:]):
        m = max(abs(g(a, 1)), abs(g(b, -1)))   # g is monotone on (a,b)
        tot += m * (b**3 - a**3) / 3
    # beyond max(R, r_max) g = 0
    return 2 * tot

def F_iv(k, R, tau, sh):
    k = I(k)
    s = iv.mpf(1)
    for r, w in sh:
        x = k * I(r)
        s += I(w) * iv.sin(x) / x
    kR = k * I(R)
    s -= I(tau) * (iv.sin(kR) - kR * iv.cos(kR)) / k**3
    return s

def main(path, K0=Fr(400), h0=Fr(1, 64)):
    R, tau, lam, sh, rc, K = load(path)
    assert tau >= 0 and lam > 0 and all(w >= 0 and r > 0 for r, w in sh) and 0 < rc < R
    capmass = lam * sum((w for r, w in sh if r <= rc), Fr(0))
    print("shells", len(sh), " cap: lam*mass(|x|<=%s) = %.9f <= K = %s :" % (rc, float(capmass), K), capmass <= K)
    assert capmass <= K
    target = 1 - 1 / lam
    # k = 0 and small k: F(0) exact, F even with F'(0)=0
    M2 = curvature(R, tau, sh)
    F0 = 1 + sum(w for _, w in sh) - tau * R**3 / 3
    print("F(0) = %.9f  target = %.3e  |F''| <= %.6f" % (float(F0), float(target), float(M2)))
    # tail k >= K0
    S1 = sum(w / r for r, w in sh)
    tail = 1 - S1 / K0 - tau * (1 + K0 * R) / K0**3
    print("tail k >= %s: F >= %.9f :" % (K0, float(tail)), tail > target)
    assert tail > target
    # small k: [0, k1] with F >= F0 - M2 k^2/2
    k1 = h0
    assert F0 - M2 * k1 * k1 / 2 > target
    # bisection on [k1, K0]
    tgt = I(target)
    cache = {}
    def lowF(k):
        if k not in cache:
            cache[k] = F_iv(k, R, tau, sh).a
        return cache[k]
    maxdepth = 0; worst = None
    x = k1
    grid = []
    while x < K0:
        grid.append((x, min(x + h0, K0), 0)); x += h0
    for a, b, dep in grid:
        stack = [(a, b, dep)]
        while stack:
            a, b, dep = stack.pop()
            lo = min(lowF(a), lowF(b)) - I(M2 * (b - a)**2 / 8)
            if lo.a > tgt.b:
                if worst is None or lo.a < worst[0]: worst = (lo.a, a)
                continue
            if dep > 40:
                raise SystemExit("FAILED near k = %s" % float(a))
            m = (a + b) / 2
            maxdepth = max(maxdepth, dep + 1)
            stack += [(a, m, dep + 1), (m, b, dep + 1)]
    print("covered [0, %s]: %d evaluation nodes, max depth %d, min certified lower bound %s near k=%.4f"
          % (K0, len(cache), maxdepth, mp.nstr(worst[0], 6), float(worst[1])))
    E = energy(R, tau, lam, sh)
    print("VALID. ceiling = lam*(A12 - 2*A6)/2 <= %.9f" % (ceil_dec(E) / 10**9))
    return E

if __name__ == "__main__":
    main(sys.argv[1])
