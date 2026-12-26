"""Rigorous bound on the contribution of far atoms, V(r) = r^-12 - 2 r^-6.

Setting: X a set of points in R^3 containing 0, all pairwise distances >= d.
For R > d/2 put a = R - d/2.  Then (proof in the record)

  sum_{x in X, |x| > R} V(|x|)  >=  -B(d, R),   B(d, R) = (24 / d^3) * I(a),
  I(a) = int_a^inf theta(w) w^2 dw,

theta = Yuhjtman's subharmonic majorant of h = -V (arXiv:1501.05248, Prop. 2.4):
  theta(w) = A/w - 25/11  (w <= rho),  theta(w) = 2 w^-6 - w^-12  (w > rho),
  rho^6 = 11/5,  A = (360/121) rho.
If a^6 >= 11/5:  I(a) = 2/(3 a^3) - 1/(9 a^9), so B is rational for rational d, R.
Cruder bound valid for every a > 0 (only V >= -2 r^-6 is used):  B1 = 16 / (d^3 a^3).

The script
  1. checks the lemma: theta >= h on (0, inf), theta is C^2 at rho, Laplacian >= 0;
  2. prints B(d, R) and B1(d, R) exactly (Fractions) or with mpmath interval
     arithmetic when a < rho; decimals are rounded so that -B is rounded DOWN;
  3. prints the local bound  sum_{x != 0} V(|x|) >= -(24/d^3) I(2^(-1/6) - d/2)
     (Yuhjtman Prop. 3.1 I with exact constants) and reproduces Yuhjtman's
     constants 26.95 and 24.05 as a control.

Usage: python tail_bound.py          (needs sympy, mpmath; runs in a few seconds)
"""
from fractions import Fraction as F
import math

import sympy as sp
from mpmath import iv, mpf

iv.dps = 50


def down(x, k=6):
    """Decimal string with k places, <= x (x a Fraction)."""
    n = math.floor(x * 10 ** k)
    s = f"{abs(n) // 10 ** k}.{abs(n) % 10 ** k:0{k}d}"
    return ("-" if n < 0 else "") + s


def check_lemma():
    r, s = sp.symbols("r s", positive=True)
    # q(s) = 121 s^12 (t - h) with r = rho s; t - h has a zero of order 3 at s = 1
    q = sp.Poly(-275 * s ** 12 + 360 * s ** 11 - 110 * s ** 6 + 25, s)
    t = sp.Rational(360, 121) / s - sp.Rational(25, 11)
    h = -sp.Rational(25, 121) * s ** -12 + sp.Rational(10, 11) * s ** -6
    same = sp.expand(121 * s ** 12 * (t - h) - q.as_expr()) == 0
    quo, rem = sp.div(q, sp.Poly((s - 1) ** 3, s))
    coeffs = [c for c in q.all_coeffs() if c != 0]
    changes = sum(1 for u, v in zip(coeffs, coeffs[1:]) if u * v < 0)
    other = quo.count_roots(0, None)            # positive roots of q / (s-1)^3
    sign_lo, sign_hi = sp.sign(q.eval(sp.Rational(1, 2))), sp.sign(q.eval(2))
    # Laplacian of a radial f in R^3 is r^-2 (r^2 f')'
    lap = lambda f: sp.simplify(sp.diff(r ** 2 * sp.diff(f, r), r) / r ** 2)
    lap_inner = lap(1 / r)                      # inner piece A/r - 25/11 is harmonic
    lap_h = sp.factor(lap(2 * r ** -6 - r ** -12))
    t_pos = sp.Rational(360, 121) - sp.Rational(25, 11)   # t at s = 1, t decreasing
    ok = (same and rem.is_zero and changes == 3 and other == 0
          and sign_lo > 0 and sign_hi < 0 and lap_inner == 0 and t_pos > 0)
    print("Lemma (theta >= h, C^2 junction, subharmonic):")
    print("  q(s) =", q.as_expr(), " = (s-1)^3 *", quo.as_expr())
    print(f"  Descartes sign changes = {changes}, positive roots of q/(s-1)^3 = {other}, "
          f"sign q(1/2) = {sign_lo}, sign q(2) = {sign_hi}")
    print(f"  Laplacian(1/r) = {lap_inner};  Laplacian(2r^-6 - r^-12) = {lap_h}"
          "  (>= 0 iff 5 r^6 >= 11)")
    print(f"  theta(rho) = {t_pos} > 0 and theta decreasing  ->  theta >= 0;  lemma ok: {ok}")
    return ok


def I_exact(a):
    """I(a) for rational a with a^6 >= 11/5."""
    assert a ** 6 >= F(11, 5)
    return F(2, 3) / a ** 3 - F(1, 9) / a ** 9


def I_interval(a):
    rho = (iv.mpf(11) / 5) ** (iv.mpf(1) / 6)
    A = iv.mpf(360) / 121 * rho
    outer = iv.mpf(2) / 3 / rho ** 3 - iv.mpf(1) / 9 / rho ** 9
    if a >= rho:
        return iv.mpf(2) / 3 / a ** 3 - iv.mpf(1) / 9 / a ** 9
    return A * (rho ** 2 - a ** 2) / 2 - iv.mpf(25) / 33 * (rho ** 3 - a ** 3) + outer


def to_iv(x):
    return iv.mpf(x.numerator) / x.denominator


def iv_lower(x):
    """Exact Fraction equal to the lower endpoint of an mpmath interval."""
    sign, man, exp, _ = x._mpi_[0]
    return (-1) ** sign * F(int(man)) * F(2) ** int(exp)


def B(d, R):
    a = R - d / 2
    assert a > 0
    if a ** 6 >= F(11, 5):
        return 24 / d ** 3 * I_exact(a), "exact"
    val = -(24 / to_iv(d) ** 3) * I_interval(to_iv(a))       # interval for -B
    return -iv_lower(val), "interval"


def main():
    ok = check_lemma()
    print()
    ds = [("0.684  Yuhjtman Cor. 3.3 (proved, refereed)", F(684, 1000)),
          ("0.7795 PC #2595 claim 7/8 in r^-12-r^-6 units (not reviewed)", F(7795, 10000)),
          ("0.7839 PC #2886 claim 22/25 in r^-12-r^-6 units (not reviewed)", F(7839, 10000)),
          ("0.9712 ~HCP nearest-neighbour distance (hypothetical)", F(9712, 10000))]
    # the two rational spacings are below the converted claims: (7/8)/2^(1/6), (22/25)/2^(1/6)
    assert 2 * F(7795, 10000) ** 6 <= F(7, 8) ** 6 and 2 * F(7839, 10000) ** 6 <= F(22, 25) ** 6
    print("unit check: 0.684 * 2^(1/6) =", iv.mpf("0.684") * iv.mpf(2) ** (iv.mpf(1) / 6),
          "(Kiessling-Wales quote 0.767764 in units with pair minimum at 2^(1/6))")
    Rs = [F(3, 2), F(2), F(3), F(4), F(6), F(10)]
    print("Lower bounds on sum_{|x|>R} V(|x|): -B(d,R) [theta]  and  -B1(d,R) = -16/(d^3 a^3)")
    for name, d in ds:
        print(f"  d = {name}")
        for R in Rs:
            b, how = B(d, R)
            b1 = F(16) / (d ** 3 * (R - d / 2) ** 3)
            print(f"    R = {float(R):<4g}  -B = {down(-b)}  ({how})   -B1 = {down(-b1)}"
                  f"   per atom (half): {down(-b / 2)}")
    print()
    print("Controls: Yuhjtman Prop. 3.1:  24*I(0.54) =", 24 * I_interval(iv.mpf("0.54")),
          " (paper: < 26.95);  24*I(0.64) =", 24 * I_interval(iv.mpf("0.64")), " (paper: < 24.05)")
    w = iv.mpf(2) ** (iv.mpf(-1) / 6)
    print("Local bound  sum_{x!=0} V(|x|) >= -(24/d^3) I(2^(-1/6) - d/2):")
    for name, d in ds:
        val = -(24 / to_iv(d) ** 3) * I_interval(w - to_iv(d) / 2)
        lo = iv_lower(val)
        print(f"  d = {float(d):<6g}: >= {down(lo)}   half (per-atom form): >= {down(lo / 2)}")
    print("all exact checks passed:", ok)


if __name__ == "__main__":
    main()
