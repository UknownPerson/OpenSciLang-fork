"""Global part of the HCP-profile check, exact integer/rational arithmetic only.

x = (c/(2a))^2, unit in-plane edge.  s = p/3 + q x (p = 3 rho^2, q = k^2).
Sums at rational x (all points with s <= R2, exact floor/ceil at scale 10^30,
plus a subharmonic-ball tail bound for s > R2):
  S_m = sum s^-m,  D_m = sum q s^-(m+1),  E_m = sum q^2 s^-(m+2),
  A = S_3, A' = -3 D_3, A'' = 12 E_3,  B = S_6, B' = -6 D_6, B'' = 42 E_6.
All of S_m, D_m, E_m are positive and decreasing in x, so on [l, h] each lies
between its values at h and l.  Checks:
  (1) J = A^2/(2B) < JT = 8.561 on (0, 0.60) and (0.73, inf)
  (2) P'' > CT = 30 on [0.60, 0.73],  P = -J.
Usage: python glob_check.py [R2] [JT] [CT] [NCURV]
"""
import math
import sys
from fractions import Fraction as F

R2 = int(sys.argv[1]) if len(sys.argv) > 1 else 400
JT = F(sys.argv[2]) if len(sys.argv) > 2 else F("8.561")
CT = F(sys.argv[3]) if len(sys.argv) > 3 else F(30)
NCURV = int(sys.argv[4]) if len(sys.argv) > 4 else 260
SC = 10 ** 30
XLO, XA, XB, XHI = F(1, 16), F(60, 100), F(73, 100), F(2)


def counts(R2):
    B = math.isqrt(4 * R2) + 3
    cnt = [{}, {}]
    for e in (0, 1):
        for i in range(-B, B + 1):
            for j in range(-B, B + 1):
                u, v = 3 * i + e, 3 * j + e
                p = (u * u + u * v + v * v) // 3
                if p <= 3 * R2:
                    cnt[e][p] = cnt[e].get(p, 0) + 1
    return cnt


CNT = counts(R2)


def sqrt_low(q, den=10 ** 12):
    """rational lower bound of sqrt(q)"""
    return F(math.isqrt(math.floor(q * den * den)), den)


def ball_tail(m, x):
    """upper bound of sum_{s > R2} s^-m: 24 (R - d/2)^(3-2m) / (d^3 (2m-3)), d = min distance"""
    d = sqrt_low(min(F(1), F(1, 3) + x, 4 * x))
    R = sqrt_low(F(R2))
    return 24 / ((R - d / 2) ** (2 * m - 3) * d ** 3 * (2 * m - 3))


CACHE = {}


def sums(x, deriv=False):
    """dict name -> (lo, hi) Fractions, for S3,S6 (and D3,D6,E3,E6 if deriv)."""
    key = (x, deriv)
    if key in CACHE:
        return CACHE[key]
    a, b = x.numerator, x.denominator
    names = ["S3", "S6"] + (["D3", "D6", "E3", "E6"] if deriv else [])
    acc = {n: [0, 0] for n in names}
    tb = 3 * b
    k = 0
    while k * k * x <= R2:
        e, f, q = k % 2, (1 if k == 0 else 2), k * k
        lim = 3 * (R2 - q * x)
        for p, c in CNT[e].items():
            if p > lim or (k == 0 and p == 0):
                continue
            N = p * b + 3 * q * a               # s = N / (3b)
            c *= f
            for m in (3, 6):
                num, den = SC * tb ** m, N ** m
                t = num // den
                acc["S%d" % m][0] += c * t
                acc["S%d" % m][1] += c * (t + 1)
                if deriv and q:
                    num, den = SC * q * tb ** (m + 1), N ** (m + 1)
                    t = num // den
                    acc["D%d" % m][0] += c * t
                    acc["D%d" % m][1] += c * (t + 1)
                    num, den = SC * q * q * tb ** (m + 2), N ** (m + 2)
                    t = num // den
                    acc["E%d" % m][0] += c * t
                    acc["E%d" % m][1] += c * (t + 1)
        k += 1
    out = {}
    for n in names:
        m = int(n[1])
        tail = ball_tail(m, x)
        if n[0] == "D":
            tail /= x                          # q s^-(m+1) <= s^-m / x
        if n[0] == "E":
            tail /= x * x
        out[n] = (F(acc[n][0], SC), F(acc[n][1], SC) + tail)
    CACHE[key] = out
    return out


def J_upper(l, h):
    """upper bound of J on [l, h] from monotonicity: A(l)^2 / (2 B(h))"""
    return sums(l)["S3"][1] ** 2 / (2 * sums(h)["S6"][0])


def cover(l, h, depth=0):
    """bisect [l, h] until J_upper < JT; return list of certified intervals or raise"""
    if J_upper(l, h) < JT:
        return [(l, h)]
    if depth > 14:
        raise RuntimeError("J cover failed near %s" % float(l))
    mid = (l + h) / 2
    return cover(l, mid, depth + 1) + cover(mid, h, depth + 1)


def check_J():
    ok = True
    # x <= 1/16: x^3 A(x) increasing in x, x^6 B(x) >= 2 * 4^-6 (points k = +-2, rho = 0)
    d = XLO
    Jsmall = (d ** 3 * sums(d)["S3"][1]) ** 2 / (2 * F(2, 4 ** 6))
    print("x <= 1/16: J <= %.10f" % float(Jsmall), Jsmall < JT)
    ok &= Jsmall < JT
    # x >= 2: A(x) <= A(2), B(x) >= in-plane partial sum (k = 0) >= 6
    Bplane = F(0)
    for p, c in CNT[0].items():
        if p:
            Bplane += c * F(1, 1) / F(p, 3) ** 6
    Jlarge = sums(XHI)["S3"][1] ** 2 / (2 * Bplane)
    print("x >= 2: J <= %.10f" % float(Jlarge), Jlarge < JT)
    ok &= Jlarge < JT
    for (l, h) in ((XLO, XA), (XB, XHI)):
        n0 = 40
        pieces = []
        for i in range(n0):
            pieces += cover(l + (h - l) * i / n0, l + (h - l) * (i + 1) / n0)
        jmax = max(J_upper(u, v) for u, v in pieces)
        # contiguity
        assert pieces[0][0] == l and pieces[-1][1] == h
        assert all(pieces[i][1] == pieces[i + 1][0] for i in range(len(pieces) - 1))
        print("[%s, %s]: %d contiguous closed pieces, max J upper bound %.10f" % (l, h, len(pieces), float(jmax)))
        ok &= jmax < JT
    return ok


def curvature():
    xs = [XA + (XB - XA) * i / NCURV for i in range(NCURV + 1)]
    S = [sums(x, True) for x in xs]
    worst = None
    for i in range(NCURV):
        lo, hi = S[i + 1], S[i]                  # values at right end are lower bounds
        A0, A1 = lo["S3"][0], hi["S3"][1]
        B0, B1 = lo["S6"][0], hi["S6"][1]
        dA0, dA1 = 3 * lo["D3"][0], 3 * hi["D3"][1]       # |A'|
        dB0, dB1 = 6 * lo["D6"][0], 6 * hi["D6"][1]       # |B'|
        ddA1 = 12 * hi["E3"][1]
        ddB0 = 42 * lo["E6"][0]
        # A'B - AB' = -|A'| B + A |B'|
        w0 = -dA1 * B1 + A0 * dB0
        w1 = -dA0 * B0 + A1 * dB1
        wsq = max(w0 * w0, w1 * w1) if w0 * w1 > 0 else max(w0 * w0, w1 * w1)
        low = A0 * A0 * ddB0 / (2 * B1 * B1) - A1 * ddA1 / B0 - wsq / B0 ** 3
        if worst is None or low < worst[0]:
            worst = (low, xs[i])
    print("P'' lower bound on [0.60,0.73] with %d pieces: %.10f (worst piece starts at %.5f)"
          % (NCURV, float(worst[0]), float(worst[1])), worst[0] > CT)
    return worst[0] > CT


def point_values():
    """two-sided enclosures of J and P'' at single points (controls)"""
    for x in (XA, F(2, 3), XB):
        S = sums(x, True)
        A0, A1 = S["S3"]; B0, B1 = S["S6"]
        dA0, dA1 = 3 * S["D3"][0], 3 * S["D3"][1]
        dB0, dB1 = 6 * S["D6"][0], 6 * S["D6"][1]
        ddA0, ddA1 = 12 * S["E3"][0], 12 * S["E3"][1]
        ddB0, ddB1 = 42 * S["E6"][0], 42 * S["E6"][1]
        w0, w1 = -dA1 * B1 + A0 * dB0, -dA0 * B0 + A1 * dB1
        assert w0 * w1 > 0
        wmin, wmax = min(w0 * w0, w1 * w1), max(w0 * w0, w1 * w1)
        plo = A0 * A0 * ddB0 / (2 * B1 * B1) - A1 * ddA1 / B0 - wmax / B0 ** 3
        phi = A1 * A1 * ddB1 / (2 * B0 * B0) - A0 * ddA0 / B1 - wmin / B1 ** 3
        print("x=%s: J in [%.6f, %.6f], P'' in [%.4f, %.4f]"
              % (x, float(A0 * A0 / (2 * B1)), float(A1 * A1 / (2 * B0)), float(plo), float(phi)))


if __name__ == "__main__":
    print("R2=%d JT=%s CT=%s NCURV=%d" % (R2, JT, CT, NCURV))
    point_values()
    okc = curvature()
    try:
        okj = check_J()
    except RuntimeError as err:
        print(err)
        okj = False
    print("RESULT: J bound %s, curvature bound %s" % ("PASS" if okj else "FAIL", "PASS" if okc else "FAIL"))
