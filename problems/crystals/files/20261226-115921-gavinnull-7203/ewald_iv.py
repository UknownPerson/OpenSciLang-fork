"""Independent interval check of the standard HCP profile at given rational x.

Geometry (unit in-plane edge, x = (c/(2a))^2): squared distances s = p/3 + q*x
with p = 3*rho^2 (integer), q = k^2.  S_m = sum s^-m, A = S_3, B = S_6,
P = -A^2/(2B).  Ewald split of Gamma(m) s^-m = int_0^inf z^(m-1) e^(-zs) dz at
z = alpha; every truncation is bounded explicitly (see record).  Arithmetic:
mpmath.iv (outward-rounded intervals).  Usage: python ewald_iv.py [R2] [alpha]
"""
import sys
from fractions import Fraction as F
from mpmath import iv, mp, mpf

iv.prec = 230
mp.prec = 230
R2 = int(sys.argv[1]) if len(sys.argv) > 1 else 1150     # real-space cutoff s <= R2
ALPHA = F(sys.argv[2]) if len(sys.argv) > 2 else F(1, 8)  # Ewald split

L = F("0.6664790024877772311734631736593136")
U = L + F(1, 10**34)


def I(q):
    return iv.mpf(q) if not isinstance(q, F) else iv.mpf(q.numerator) / q.denominator


def counts(R2):
    """cnt[e][p] = number of in-plane sites with 3*rho^2 = p <= 3*R2, layer parity e."""
    import math
    B = int(math.isqrt(4 * R2) // 1) + 3
    cnt = [{}, {}]
    for e in (0, 1):
        for i in range(-B, B + 1):
            u = 3 * i + e
            for j in range(-B, B + 1):
                v = 3 * j + e
                n = u * u + u * v + v * v
                assert n % 3 == 0
                p = n // 3                        # p = 3 rho^2
                if p <= 3 * R2:
                    cnt[e][p] = cnt[e].get(p, 0) + 1
    return cnt


CNT = counts(R2)
# completeness of the box: rho^2 >= (3/4) u^2/9 etc. is checked by asserting the
# boundary rows produce no p <= 3*R2
def _box_ok():
    import math
    B = int(math.isqrt(4 * R2)) + 3
    for e in (0, 1):
        for i in (-B, B):
            for j in range(-B, B + 1):
                for (a, b) in ((i, j), (j, i)):
                    u, v = 3 * a + e, 3 * b + e
                    assert (u * u + u * v + v * v) // 3 > 3 * R2
_box_ok()


def groups(x):
    """(p, q, multiplicity) for all non-centre points with s <= R2 (k and -k merged)."""
    out = []
    k = 0
    while k * k * x <= R2:
        e = k % 2
        f = 1 if k == 0 else 2
        lim = 3 * (R2 - k * k * x)
        for p, c in CNT[e].items():
            if p <= lim and not (k == 0 and p == 0):
                out.append((p, k * k, f * c))
        k += 1
    return out


def T(y, n):
    """sum_{i<=n} y^i/i!"""
    t, s = iv.mpf(1), iv.mpf(1)
    for i in range(1, n + 1):
        t = t * y / i
        s = s + t
    return s


def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def ball_tail(m, R, delta):
    """sum_{|v|>R} |v|^-2m <= 24 (R-delta/2)^(3-2m) / (delta^3 (2m-3))  (subharmonic balls)."""
    return 24 * (R - delta / 2) ** (3 - 2 * m) / (delta ** 3 * (2 * m - 3))


def profile(x):
    """Return interval enclosures dict for S3, S6, dS3/dx, dS6/dx at rational x."""
    xi = I(x)
    a = I(ALPHA)
    pi = iv.pi
    V = iv.sqrt(3 * xi)
    gs = groups(x)
    res = {}
    # minimum distance: delta^2 = min(1, 1/3 + x, 4x)
    d2 = min(F(1), F(1, 3) + x, 4 * x)
    delta = iv.sqrt(I(d2)).a                          # lower end
    R = iv.sqrt(iv.mpf(R2)).a
    # lattice-sum of the reciprocal nonzero modes: beta = pi^2/alpha
    beta = pi ** 2 / a
    q = iv.exp(-4 * beta / 3)
    qn = iv.exp(-beta / (4 * xi))
    theta_n = 1 + 2 * qn / (1 - qn)
    q0 = iv.exp(-beta / xi)
    sum_modes = 25 * q / (1 - q) ** 2 * theta_n + 2 * q0 / (1 - q0)
    sum_modes = sum_modes.b
    for m in (3, 6):
        # real space
        S = iv.mpf(0)
        dS = iv.mpf(0)
        for (p, qq, c) in gs:
            s = I(F(p, 3) + qq * x)
            y = a * s
            E = iv.exp(-y)
            sm = s ** (-m)
            S += c * sm * E * T(y, m - 1)
            if qq:
                dS -= c * m * qq * sm / s * E * T(y, m)
        yR = a * iv.mpf(R2)
        tail = ball_tail(m, R, delta)
        tS = (iv.exp(-yR) * T(yR, m - 1) * tail).b
        tD = (m / xi * iv.exp(-yR) * T(yR, m) * tail).b
        S += iv.mpf([0, tS])
        dS += iv.mpf([-tD, 0])
        # reciprocal zero mode and centre
        Z = 2 * pi ** 1.5 * a ** (m - 1.5) / (V * fact(m - 1) * (m - 1.5))
        S += Z - a ** m / fact(m)
        dS += -Z / (2 * xi)
        # nonzero reciprocal modes (bounds, both signs allowed for safety)
        nm = (2 * pi ** 1.5 * a ** (m - 0.5) / (V * fact(m - 1) * pi ** 2) * sum_modes).b
        nd = (2 * pi ** 1.5 / (V * fact(m - 1) * xi) * (a ** (m - 0.5) / (2 * pi ** 2) + a ** (m - 1.5)) * sum_modes).b
        S += iv.mpf([-nm, nm])
        dS += iv.mpf([-nd, nd])
        res[m] = (S, dS)
    A, dA = res[3]
    B, dB = res[6]
    P = -A ** 2 / (2 * B)
    dP = -A * dA / B + A ** 2 * dB / (2 * B ** 2)
    # record's G = 2 (DA) B - A (DB), D = -2x d/dx (comparison only)
    G = -2 * xi * (2 * dA * B - A * dB)
    return dict(A=A, B=B, dA=dA, dB=dB, P=P, dP=dP, G1e32=G * iv.mpf(10) ** 32, ngroups=len(gs))


def frac(v):
    """exact rational value of a point mpf"""
    sign, man, exp, _ = mpf(v)._mpf_
    return (-1) ** sign * F(man) * F(2) ** exp


def dec(q, digits, up):
    """outward decimal rounding of a Fraction"""
    import math
    n = q * 10 ** digits
    n = math.ceil(n) if up else math.floor(n)
    sgn = "-" if n < 0 else ""
    s = str(abs(n)).rjust(digits + 1, "0")
    return f"{sgn}{s[:-digits]}.{s[-digits:]}"


def show(name, v, digits=46):
    lo, hi = frac(v.a), frac(v.b)
    print(f"  {name}: [{dec(lo, digits, False)}, {dec(hi, digits, True)}]  width {float(hi - lo):.2e}")


if __name__ == "__main__":
    print(f"alpha={ALPHA} R2={R2} prec={iv.prec}")
    out = {}
    for name, x in (("L", L), ("U", U), ("L-1e-34", L - F(1, 10**34)), ("U+1e-34", U + F(1, 10**34)),
                    ("2/3", F(2, 3)), ("q=2.665916010154523025", F("2.665916010154523025") / 4)):
        r = profile(x)
        out[name] = r
        print(f"x = {name}  ({r['ngroups']} groups)")
        for key in ("A", "B", "dA", "dB", "P", "dP", "G1e32"):
            show(key, r[key])
    # sign of P' (= sign of G) at L and U, and at shifted (wrong) brackets
    for name in out:
        dP = out[name]["dP"]
        sgn = "<0" if dP.b < 0 else (">0" if dP.a > 0 else "undecided")
        print(f"sign P'({name}) {sgn}")
    print("root bracket [L,U] certified (P'(L)<0<P'(U)):", out["L"]["dP"].b < 0 < out["U"]["dP"].a)
    print("negative control [L-1e-34,L] has a sign change:", out["L-1e-34"]["dP"].b < 0 < out["L"]["dP"].a)
    print("negative control [U,U+1e-34] has a sign change:", out["U"]["dP"].b < 0 < out["U+1e-34"]["dP"].a)
    PL, dPL = out["L"]["P"], out["L"]["dP"]
    # e* <= P(L); with P'' >= 30 on [0.60,0.73] (glob_check.py) e* >= P(L) - P'(L)^2/60
    lo = PL.a - (dPL ** 2 / 60).b
    hi = PL.b
    show("e*", iv.mpf([lo, hi]), 46)
    clo = F("-8.6110704593713856049165582681121545903300")
    chi = F("-8.6110704593713856049165582681121545903299")
    ok = I(clo).b < lo and hi < I(chi).a
    print("claimed 1e-40 bracket contains enclosure:", ok)
    sh = F(1, 10**40)
    print("bracket shifted by +1e-40 contains enclosure (negative control):",
          I(clo + sh).b < lo and hi < I(chi + sh).a)
    print("bracket shifted by -1e-40 contains enclosure (negative control):",
          I(clo - sh).b < lo and hi < I(chi - sh).a)
    # derived quantities at x* in [L, U]
    for nm in ("L", "U"):
        r = out[nm]
        x = L if nm == "L" else U
        a6 = r["B"] / r["A"]
        a_ = a6 ** (iv.mpf(1) / 6)
        print(f"at {nm}:")
        show("c/a = 2 sqrt(x)", 2 * iv.sqrt(I(x)), 30)
        show("a = (B/A)^(1/6)", a_, 30)
        show("nearest = a sqrt(1/3+x)", a_ * iv.sqrt(I(F(1, 3) + x)), 30)
    gap = out["2/3"]["P"] - iv.mpf([lo, hi])
    show("P(2/3) - e*", gap, 30)
    gap2 = out["q=2.665916010154523025"]["P"] - iv.mpf([lo, hi])
    show("P(q=2.665916010154523025 /4) - e*", gap2, 30)
