"""Independent exact check of the lj-three-harmonic certificate (written from the
record's mathematical statement only; none of the author's scripts are imported).

Checks, all in exact rational/integer arithmetic:
  (P)  p(k) >= 0 for every k >= 0  (centred Taylor bounds with bisection on
       [0,1], and on the reversed polynomial in s=1/k for k >= 1)
  (Q)  q_0 > 0 and q_l >= 0
  (S)  r in (0, 7/10]:  V(7/10) >= H(0) + alpha*Q(1)
  (G)  r in [7/10, 2b]: V - H + q0*1_A - alpha*M >= 0, where on every y=r^2/4 box
       M is bounded above by max(0, Q at the two end cosines, Q on isolating
       intervals of the critical points of Q); positivity of a degree-90
       polynomial on each box by a centred Taylor expansion with all
       higher-order terms bounded in absolute value; adaptive bisection.
  (T)  r >= 2b:  V - H >= 0, as a polynomial in y on [b^2, 4] and, reversed,
       on y >= 4 (same Taylor bounds).  Sympy root isolation is used only for Q'.
Usage: python indep_check.py certificate.json [no_reward|p_down_1e-6|q_down_1e-3|scan]
"""
import json
import sys
import time
from fractions import Fraction as F
from math import comb, factorial, gcd

import sympy as sp

ALPHA = F(121, 100)
RSMALL = F(7, 10)


def padd(u, v):
    out = [0] * max(len(u), len(v))
    for i, x in enumerate(u):
        out[i] += x
    for i, x in enumerate(v):
        out[i] += x
    return out


def pmul(u, v):
    out = [0] * (len(u) + len(v) - 1)
    for i, x in enumerate(u):
        if x:
            for j, y in enumerate(v):
                out[i + j] += x * y
    return out


def ppow(u, n):
    out = [1]
    for _ in range(n):
        out = pmul(out, u)
    return out


def peval(u, x):
    val = 0
    for c in reversed(u):
        val = val * x + c
    return val


def taylor_shift(a, y):
    """coefficients of f(x + y), ascending; y may be int or Fraction"""
    a = list(a)
    n = len(a) - 1
    for i in range(n):
        for k in range(n - 1, i - 1, -1):
            a[k] += y * a[k + 1]
    return a


def box_lb_nonneg(G, lo, hi):
    """centred Taylor lower bound of integer polynomial G on [lo, hi] is >= 0"""
    y0, h = (lo + hi) / 2, (hi - lo) / 2
    D = y0.denominator * h.denominator // gcd(y0.denominator, h.denominator)
    Y, Hn = int(y0 * D), int(h * D)
    n = len(G) - 1
    S = taylor_shift([G[i] * D ** (n - i) for i in range(n + 1)], Y)
    lb = S[0]
    hp = 1
    for i in range(1, n + 1):
        hp *= Hn
        lb -= abs(S[i]) * hp
    return lb >= 0


def positive_on(G, lo, hi, maxdepth=60):
    """adaptive bisection; returns number of leaves or raises"""
    stack = [(lo, hi, 0)]
    leaves = 0
    while stack:
        l, h, d = stack.pop()
        if box_lb_nonneg(G, l, h):
            leaves += 1
            continue
        if d >= maxdepth:
            raise ValueError(f"positivity not certified near {float(l)}")
        m = (l + h) / 2
        stack += [(m, h, d + 1), (l, m, d + 1)]
    return leaves


def legendre_power(lmax):
    P = [[F(1)], [F(0), F(1)]]
    for l in range(1, lmax):
        nxt = padd(pmul([F(0), F(2 * l + 1)], P[l]), [-l * c for c in P[l - 1]])
        P.append([c / (l + 1) for c in nxt])
    return P[: lmax + 1]


def Rpoly(n):
    """Im[(1+i s)^n]/s as a polynomial in y=s^2"""
    return [comb(n, m) * (-1) ** ((m - 1) // 2) for m in range(1, n + 1, 2)]


def load(path, control=None):
    c = json.load(open(path, encoding="utf-8"))
    p = [F(x) for x in c["p"]]
    q = [F(x) for x in c["q"]]
    a, b, s = F(c["a"]), F(c["b"]), F(c["s"])
    assert s == 2, "formulas below are written for scale 2 (sinc(k r/2))"
    if control == "q_down_1e-3":
        q = [x * (1 - F(1, 1000)) for x in q]
    elif control == "p_down_1e-6":
        p = [x * (1 - F(1, 10**6)) for x in p]
    elif control in ("no_reward", "scan"):
        pass
    elif control is not None:
        raise SystemExit("unknown control")
    return p, q, a, b


def main():
    path = sys.argv[1]
    control = sys.argv[2] if len(sys.argv) > 2 else None
    t0 = time.time()
    p, q, a, b = load(path, control)
    reward_on = control != "no_reward"
    deg_p = len(p) - 1
    NN = deg_p + 4  # (1+y)^NN clears all denominators of H
    out = {"control": control}
    def rep(kk, vv):
        out[kk] = vv
        print(kk, vv, f"[{time.time()-t0:.1f}s]", flush=True)

    # (Q)
    assert q[0] > 0 and all(x >= 0 for x in q), "angular coefficients"
    Leg = legendre_power(len(q) - 1)
    Qc = [F(0)] * len(q)
    for l, ql in enumerate(q):
        for i, c in enumerate(Leg[l]):
            Qc[i] += ql * c
    Q1 = sum(q)
    assert peval(Qc, F(1)) == Q1
    H0 = sum(pj * factorial(j + 4) for j, pj in enumerate(p))
    cost = (H0 + Q1) / 2
    rep("cost_exact", f"{cost.numerator}/{cost.denominator}")
    rep("cost_float", float(cost))

    # (P) p >= 0 on [0, oo)
    rep("p0_positive", p[0] > 0)
    pden = 1
    for x in p:
        pden = pden * x.denominator // gcd(pden, x.denominator)
    pint = [int(x * pden) for x in p]
    lv1 = positive_on(pint, F(0), F(1))
    lv2 = positive_on(pint[::-1], F(0), F(1))  # k >= 1 via s = 1/k, s^80 p(1/s)
    rep("p_positive_[0,1]_leaves", lv1)
    rep("p_positive_[1,oo)_leaves", lv2)

    # build P(y) = 4096 y^6 (1+y)^NN (V - H),  W(y) = 4096 y^6 (1+y)^NN
    one_y = [1, 1]
    VP = pmul(ppow(one_y, NN), [1, 0, 0, -128])
    HP = [0]
    for j, pj in enumerate(p):
        n = j + 4
        term = pmul(Rpoly(n), ppow(one_y, NN - n))
        HP = padd(HP, [pj * factorial(n - 1) * c for c in term])
    HP = pmul([0] * 6 + [4096], HP)
    W = pmul([0] * 6 + [4096], ppow(one_y, NN))
    Pf = padd(VP, [-c for c in HP])
    den = 1
    for c in Pf:
        den = den * F(c).denominator // __import__("math").gcd(den, F(c).denominator)
    Pint = [int(F(c) * den) for c in Pf]
    while Pint[-1] == 0:
        Pint.pop()
    rep("deg_P_and_leading_sign", (len(Pint) - 1, Pint[-1] > 0))
    Wint = [c * den for c in W]

    # sanity: H(r) from the polynomial vs direct quadrature at a few r (floating)
    import mpmath as mp
    mp.mp.dps = 60
    pm = [mp.mpf(x.numerator) / x.denominator for x in p]
    qerr = 0
    for r in ("0.5", "0.975", "1.7", "3.1"):
        rr = mp.mpf(r)
        f = lambda kk: mp.e ** (-kk) * kk**4 * sum(c * kk**i for i, c in enumerate(pm)) * mp.sinc(kk * rr / 2)
        Hq = mp.quad(f, [0, 20, 60, 150, 400])
        yy = rr**2 / 4
        Hpoly = sum(mp.mpf(F(c).numerator) / F(c).denominator * yy**i for i, c in enumerate(HP)) / (4096 * yy**6 * (1 + yy) ** NN)
        qerr = max(qerr, abs(Hq - Hpoly))
    rep("H_poly_vs_quadrature_maxdiff", mp.nstr(qerr, 3))

    # (S) short range
    V7 = RSMALL**-12 - 2 * RSMALL**-6
    rep("short_slack", float(V7 - H0 - ALPHA * Q1))

    # (T) tail y >= b^2
    b2 = b * b
    rep("tail_y_[b^2,4]_leaves", positive_on(Pint, b2, F(4)))
    rep("tail_y_[4,oo)_leaves", positive_on(Pint[::-1], F(0), F(1, 4)))

    # critical points of Q in [-1,1]
    u = sp.Symbol("u")
    Qp = sp.Poly([sp.Rational(c.numerator, c.denominator) for c in reversed(Qc)], u).diff(u)
    crit = []
    for (lo, hi), _m in Qp.intervals(inf=-1, sup=1, eps=sp.Rational(1, 2**70)):
        lo, hi = F(int(lo.p), int(lo.q)), F(int(hi.p), int(hi.q))
        mid, w = (lo + hi) / 2, (hi - lo) / 2
        sh = taylor_shift(Qc, mid)
        up = sh[0] + sum(abs(c) * w**i for i, c in enumerate(sh) if i)
        crit.append((lo, hi, up))
    rep("Q_critical_points_in_[-1,1]", len(crit))

    def Mhat(y1, y2):
        Lo = max(F(-1), 1 - 2 * y2 / (a * a))
        Hi = 1 - 2 * y1 / (b * b)
        m = max(F(0), peval(Qc, Lo), peval(Qc, Hi))
        for lo, hi, up in crit:
            if hi >= Lo and lo <= Hi:
                m = max(m, up)
        return m

    # exact slack at one y, with M replaced by the values that the isosceles triangles (a,a,r), (b,b,r)
    # force on any admissible D; a negative value is a genuine violation of (2)
    def slack_forced(yc, rew):
        us = [1 - 2 * yc / (b * b)] + ([1 - 2 * yc / (a * a)] if 1 - 2 * yc / (a * a) >= -1 else [])
        mlow = max([F(0)] + [peval(Qc, uu) for uu in us])
        Wv = peval(Wint, yc)
        return (peval(Pint, yc) - (ALPHA * mlow - (q[0] if rew else 0)) * Wv) / Wv
    def box_ok(y1, y2, reward):
        c = ALPHA * Mhat(y1, y2) - (q[0] if reward else 0)
        n = max(len(Pint), len(Wint))
        Pp = Pint + [0] * (n - len(Pint))
        Wp = Wint + [0] * (n - len(Wint))
        G = [c.denominator * Pp[i] - c.numerator * Wp[i] for i in range(n)]
        return box_lb_nonneg(G, y1, y2)

    # (G) middle range, closed segments; reward only on [a, b]
    segs = [(RSMALL**2 / 4, a * a / 4, False), (a * a / 4, b * b / 4, reward_on), (b * b / 4, b * b, False)]
    leaves = 0
    maxdepth = 0
    failed = None
    for y1, y2, rew in segs:
        stack = [(y1, y2, 0)]
        while stack:
            lo, hi, dep = stack.pop()
            if box_ok(lo, hi, rew):
                leaves += 1
                maxdepth = max(maxdepth, dep)
                if leaves % 200 == 0:
                    print("  leaves", leaves, "at y", float(hi), f"[{time.time()-t0:.1f}s]", flush=True)
                continue
            if dep >= 40:
                yc = (lo + hi) / 2
                gval = slack_forced(yc, rew)
                failed = {"r": (4 * float(yc)) ** 0.5, "reward": rew, "exact_forced_slack_at_centre": float(gval)}
                break
            mid = (lo + hi) / 2
            stack.append((mid, hi, dep + 1))
            stack.append((lo, mid, dep + 1))
        if failed:
            break

    if control is not None:
        best = None
        for y1, y2, rew in segs:
            lo, hi = y1, y2
            for zoom in range(6):
                pts = [lo + (hi - lo) * F(2 * i + 1, 800) for i in range(400)]  # interior points only
                vals = [(slack_forced(yc, rew), yc) for yc in pts]
                v, yc = min(vals)
                if best is None or v < best[0]:
                    best = (v, yc, rew)
                w = (hi - lo) / 100
                lo, hi = max(y1, yc - w), min(y2, yc + w)
        v, yc, rew = best
        rep("control_scan_min_forced_slack", (float(v), "at y=r^2/4=%s (r~%.9f)" % (yc, (4 * float(yc)) ** 0.5), "reward", rew, "NEGATIVE_WITNESS", v < 0))
    rep("middle_leaves", leaves)
    rep("middle_maxdepth", maxdepth)
    rep("middle_failed_box", failed)
    ok = out["p0_positive"] and out["short_slack"] > 0 and failed is None  # other stages raise on failure
    rep("ALL_PASS", ok)
    rep("claimed_bound_ok", F("9.128074639673") < cost <= F("9.128074639674"))
    rep("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
