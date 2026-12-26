"""Independent rigorous lower bound for the HCP energy over ALL axial ratios and scales.

Geometry (in-plane spacing 1, layer spacing gamma, g = gamma^2, ABAB stacking):
 site (i,j,k): eps = k mod 2, x = 3i+eps, y = 3j+eps, r^2 = X/9 + k^2 g, X = x^2+xy+y^2.
 Every pair distance has this form, so all distances are non-decreasing in g and the
 minimum distance is delta(g) = min(1, sqrt(1/3+g), 2 sqrt g).
Per-atom energy at scale t: A12/(2t^12) - A6/t^6, minimum over t is -A6^2/(2 A12),
A_p = sum_{y != 0} |y|^-p.  Claim: c*A12(g) - A6(g)^2 >= 0 for all g > 0, c = 2*8.616.

Tail: |y|^-6 is subharmonic on R^3\{0} (Laplacian = 30 r^-8), so each term is at most
its average over the ball of radius delta/2; these balls are disjoint and lie in
|y| > R - delta/2, giving sum_{|y|>R} |y|^-6 <= T = 8 / (delta^3 (R - delta/2)^3).

Middle range g in [gl, gr]: fix the finite set F = {r(gl) <= R}.  Points outside F have
r(g) > R on the whole interval.  Each term of A6_F, A12_F is convex in g, so
 A6(g) <= chord of A6_F + T(delta(gl)),   A12(g) >= tangent of A12_F at midpoint.
c*tangent - (chord + T)^2 is concave, so checking both endpoints covers the interval.
Ends: g >= G_HI uses A6 <= A6_F(G_HI)+T, A12 >= in-plane (k=0) terms only;
g <= G_LO uses the rescaled shape (layer spacing 1, in-plane lambda, L = lambda^2 = 1/g):
r^2 = X L/9 + k^2, A6 <= value at L0 + T, A12 >= same-column terms k even, X = 0.
All sums use exact integers with per-term floor/ceil at scale 10^-30.
usage: python hcp_cert.py [threshold]   (default 8.616)
"""
import sys
from fractions import Fraction as F
from math import isqrt

SC = 10 ** 30

def groups(Xmax, Kmax):
    """multiplicities of (X, |k|) over HCP sites, X <= Xmax, |k| <= Kmax, origin excluded."""
    cnt = [{}, {}]
    lim = isqrt(4 * Xmax // 3) + 3
    for eps in (0, 1):
        for i in range(-lim, lim + 1):
            x = 3 * i + eps
            for j in range(-lim, lim + 1):
                y = 3 * j + eps
                X = x * x + x * y + y * y
                if X <= Xmax:
                    cnt[eps][X] = cnt[eps].get(X, 0) + 1
    out = []
    for k in range(0, Kmax + 1):
        eps = k % 2
        mk = 1 if k == 0 else 2
        for X, c in cnt[eps].items():
            if X == 0 and k == 0:
                continue
            out.append((X, k * k, c * mk))
    return out

def isqrt_frac_lo(q):  # rational lower bound for sqrt(q)
    n = isqrt(q.numerator * 10 ** 12 // q.denominator)
    return F(n, 10 ** 6)

def sums(G, coef, gval, R2, p, deriv=False):
    """sum over groups with r^2 = coef(X,k2,g) <= R2 of r^-p (or |d/dg r^-p| = (p/2) k^2 r^-(p+2)).
    returns (lower, upper) integer bounds scaled by SC."""
    lo = hi = 0
    n, m = gval.numerator, gval.denominator
    for X, k2, c in G:
        N, M = coef(X, k2, n, m)  # r^2 = N/M
        if R2 is not None and N * R2.denominator > R2.numerator * M:
            continue
        if not deriv:
            e = p // 2
            num, den = SC * M ** e, N ** e
            fac = 1
        else:
            if k2 == 0:
                continue
            e = p // 2 + 1
            num, den = SC * (p // 2) * k2 * M ** e, N ** e
            fac = 1
        q, r = divmod(num, den)
        lo += c * q
        hi += c * (q + (1 if r else 0))
    return lo, hi

def coef_mid(X, k2, n, m):  # r^2 = X/9 + k2 * n/m
    return X * m + 9 * k2 * n, 9 * m

def coef_shape(X, k2, n, m):  # r^2 = X*L/9 + k2, L = n/m
    return X * n + 9 * k2 * m, 9 * m

def tail(delta, R):
    return F(8) / (delta ** 3 * (R - delta / 2) ** 3)

def delta_mid(g):
    d2 = min(F(1), F(1, 3) + g, 4 * g)
    return isqrt_frac_lo(d2)

def upper_energy(g, R):
    """rigorous e_HCP <= -A6_lo^2/(2 A12_hi) at one shape g: finite A6 floor, A12 ceil + r^-12 tail
    (|y|^-12 subharmonic: tail <= (24/delta^3) * a^-9 / 9, a = R - delta/2)."""
    K = isqrt(int(R * R / g)) + 1
    Gm = groups(int(9 * R * R), K)
    Fset = [t for t in Gm if F(t[0], 9) + t[1] * g <= R * R]
    a6 = F(sums(Fset, coef_mid, g, None, 6)[0], SC)
    d = delta_mid(g); a = R - d / 2
    a12 = F(sums(Fset, coef_mid, g, None, 12)[1], SC) + F(24) / d ** 3 / (9 * a ** 9)
    return -a6 ** 2 / (2 * a12)

def main():
    if sys.argv[1:2] == ["--upper"]:
        e = upper_energy(F(2, 3), F(20))
        up = F(-((-e.numerator * 10 ** 9) // e.denominator), 10 ** 9)  # round toward +inf
        assert e <= up
        print("rigorous: e_HCP <= %s (outward-rounded; exact bound ~%.13f) at c/a = sqrt(8/3)"
              % (f"{float(up):.9f}", float(e)), "(< -8.611:", e < F(-8611, 1000), ")")
        return
    thr = F(sys.argv[1]) if len(sys.argv) > 1 else F(8616, 1000)
    c = 2 * thr
    G_LO, G_HI = F(1, 25), F(4)
    report = {}
    # ---- large g end
    R = F(12)
    Gk = groups(9 * 144, 12)
    a6_hi = F(sums(Gk, coef_mid, G_HI, R * R, 6)[1], SC) + tail(F(1), R)
    a12_lo = F(sums([t for t in Gk if t[1] == 0], coef_mid, G_HI, None, 12)[0], SC)
    ok_hi = c * a12_lo - a6_hi ** 2 > 0
    report["g>=4"] = (float(a6_hi ** 2 / (2 * a12_lo)), ok_hi)
    # ---- small g end (shape coordinates, L >= 25, delta = min(lambda, sqrt(L/3+1), 2) = 2)
    L0 = 1 / G_LO
    R = F(12)
    Gs = groups(9 * 144 // 25 + 9, 12)
    a6_s = F(sums(Gs, coef_shape, L0, R * R, 6)[1], SC) + tail(F(2), R)
    a12_s = F(2 * sum(SC // (2 * mm) ** 12 for mm in range(1, 6)), SC)
    ok_lo = c * a12_s - a6_s ** 2 > 0
    report["g<=1/25"] = (float(a6_s ** 2 / (2 * a12_s)), ok_lo)
    # ---- middle range, adaptive
    cache = {}
    def ggroups(R, gl):
        K = isqrt(int(R * R / gl)) + 1
        key = (R, K)
        if key not in cache:
            cache[key] = groups(int(9 * R * R), K)
        return cache[key]
    stack = [(G_LO, G_HI)]
    done = []; worst = 0.0; evals = 0
    while stack:
        gl, gr = stack.pop()
        ok = False
        for R in (F(6), F(10), F(16), F(24)):
            Gm = ggroups(R, gl)
            R2 = R * R
            T = tail(delta_mid(gl), R)
            mid = (gl + gr) / 2; half = (gr - gl) / 2
            # finite set F fixed by r(gl) <= R
            gn, gd = gl.numerator, gl.denominator
            lim = 9 * R2.numerator * gd  # R is an integer, so R2.denominator == 1
            Fset = [t for t in Gm if t[0] * gd + 9 * t[1] * gn <= lim]
            def sel(g, p, deriv=False):
                return sums(Fset, coef_mid, g, None, p, deriv)
            A6l = F(sel(gl, 6)[1], SC) + T
            A6r = F(sel(gr, 6)[1], SC) + T
            A12m_lo = F(sel(mid, 12)[0], SC)
            D_lo, D_hi = (F(v, SC) for v in sel(mid, 12, True))  # |A12'| bounds
            tan_l = A12m_lo + D_lo * half
            tan_r = A12m_lo - D_hi * half
            evals += 1
            if tan_r > 0 and c * tan_l - A6l ** 2 > 0 and c * tan_r - A6r ** 2 > 0:
                worst = max(worst, float(A6l ** 2 / (2 * tan_l)), float(A6r ** 2 / (2 * tan_r)))
                done.append((gl, gr, R)); ok = True
                break
            if (gr - gl) > F(1, 50):  # wide intervals: split before trying expensive R
                break
        if not ok:
            if gr - gl < F(1, 10 ** 6):
                raise SystemExit(f"FAILED to certify near g={float(gl)} at threshold {thr}")
            stack += [((gl + gr) / 2, gr), (gl, (gl + gr) / 2)]
    done.sort()
    assert done[0][0] == G_LO and done[-1][1] == G_HI
    assert all(done[i][1] == done[i + 1][0] for i in range(len(done) - 1))
    print("threshold", float(thr))
    print("end g>=4: bound on A6^2/(2A12) = %.6f ok=%s" % report["g>=4"])
    print("end g<=1/25: bound on A6^2/(2A12) = %.6f ok=%s" % report["g<=1/25"])
    print("middle [1/25,4]: %d intervals, %d evaluations, max certified bound %.6f" % (len(done), evals, worst))
    from collections import Counter
    print("intervals per R:", dict(Counter(int(r) for _, _, r in done)))
    print("VERDICT:", "e_HCP >= -%s certified for all g>0" % float(thr) if ok_hi and ok_lo else "FAILED")

if __name__ == "__main__":
    main()
