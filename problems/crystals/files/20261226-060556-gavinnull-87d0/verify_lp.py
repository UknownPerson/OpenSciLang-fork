"""Independent exact check of the Perez-Sanchez certificate (paper.tex, commit 1e2843c).

Re-derived conditions (Cohn-Elkies-Kumar / Lemma 1 of the paper), with r = |x| > 0:
  W(k) = e^{-k} k^2 p(k) / D,  p(k) = sum a_n k^n,  D = 10^31
  H(r)/(4 pi) = (1/r) int_0^inf k sin(rk) W(k) dk
             = sum (a_n/D) Im[(n+3)! / (1 - i r)^(n+4)] / r          (own derivation)
  (A) p(k) >= 0 on [0, inf)
  (B) F(r) = V(s r) - H(r)/(4 pi) >= 0 for r > 0, s = 11/10
  bound  = H(0)/(2 * 4 pi) = sum (a_n/D) (n+4)! / 2
Nonnegativity is tested with an own Sturm sequence over exact rationals (distinct real
roots in (0, inf)) and cross-checked with sympy's count_roots. This is a different
technique from the paper's coefficient-sign test after Moebius substitution.
Usage: python verify_lp.py [record.json]   (optional: compare coefficients with a JSON file)
"""
import json, sys
from fractions import Fraction as Fr
from math import factorial
import sympy as sp
import mpmath as mp

# Table 1 of paper.tex (commit 1e2843c), integers a_0..a_22, denominator D = 10^31
A = [1253371652113744613576539064865, 728692167645114106420822581866,
     363339471537705936707143852233, -288382889239565910687085622518,
     406266078134794326468879649746, -358965950418926811502321450867,
     225315164782707862211658493786, -104005946049155880192910879259,
     35960866118480584145807773595, -9464809620195864117953979224,
     1917190077839288785678371536, -301032708195255246180995496,
     36790175998618343794311081, -3503620896905849136455407,
     259569471580564109321100, -14892026889272682059089,
     656221546153793605809, -21915153130036043919,
     543022730769622367, -9646952953368680,
     115902057588780, -841842249371, 2787014737]
D = 10**31
k, Y = sp.symbols('k Y', positive=True)


# ---------- own Sturm sequence over Fractions (coefficients low -> high) ----------
def trim(c):
    while c and c[-1] == 0:
        c.pop()
    return c

def deriv(c):
    return [i * c[i] for i in range(1, len(c))]

def prem(a, b):  # remainder of a / b
    a = a[:]
    while len(a) >= len(b) and a:
        q = a[-1] / b[-1]
        sh = len(a) - len(b)
        for i, bi in enumerate(b):
            a[sh + i] -= q * bi
        trim(a)
    return a

def sturm(c):
    c = trim([Fr(x) for x in c])
    seq = [c, trim(deriv(c))]
    while True:
        r = prem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-x for x in r])
    return seq

def sign_changes(vals):
    v = [x for x in vals if x != 0]
    return sum(1 for a, b in zip(v, v[1:]) if (a > 0) != (b > 0))

def ev(c, x):
    s = Fr(0)
    for a in reversed(c):
        s = s * x + a
    return s

def roots_in_open_0_inf(c):
    """number of distinct real roots in (0, inf), Sturm's theorem; requires c(0) != 0"""
    seq = sturm(c)
    at0 = sign_changes([ev(p, 0) for p in seq])
    atinf = sign_changes([p[-1] for p in seq])  # sign of leading coefficient
    return at0 - atinf


def poly_coeffs(expr, var):
    P = sp.Poly(sp.expand(expr), var)
    return [Fr(int(sp.numer(x)), int(sp.denom(x))) for x in reversed(P.all_coeffs())]


def check(a, s, label, verbose=False):
    a = [Fr(x) for x in a]
    # (A)
    pk = [x for x in a]
    nA = roots_in_open_0_inf(pk)
    okA = a[0] > 0 and nA == 0
    # (B): build F(r) * Y^6 * (1+Y)^26 as a polynomial in Y = r^2.
    # Im[(1+ir)^m] = r * S_m(Y): S_m(Y) = sum_j (-1)^j C(m, 2j+1) Y^j
    def S(m):
        return sum((-1)**j * sp.binomial(m, 2*j + 1) * Y**j for j in range((m - 1)//2 + 1))
    # H/(4pi) = sum a_n (n+3)! S_{n+4}(Y)/(1+Y)^{n+4}  (since Im[1/(1-ir)^m] = r S_m/(1+Y)^m)
    Hnum = sum(sp.Rational(x.numerator, x.denominator) * factorial(n + 3) * S(n + 4) * (1 + Y)**(22 - n)
               for n, x in enumerate(a))              # H/(4pi) * (1+Y)^26
    sr = sp.Rational(s.numerator, s.denominator)
    Vnum = (1 / sr**12 - 2 * Y**3 / sr**6) * (1 + Y)**26   # V(sr) * Y^6 * (1+Y)^26
    G = sp.expand(Vnum - Y**6 * Hnum)                    # = F(r) * Y^6 (1+Y)^26
    g = poly_coeffs(G, Y)
    nB = roots_in_open_0_inf(g)
    okB = g[0] > 0 and nB == 0 and g[-1] > 0
    if verbose:
        # cross-check with sympy's exact real-root counting
        PA = sp.Poly(sum(sp.Rational(x.numerator, x.denominator) * k**n for n, x in enumerate(a)), k)
        PB = sp.Poly(G, Y)
        print(f"  sympy count_roots: p on [0,oo): {PA.count_roots(0, sp.oo)}, G on [0,oo): {PB.count_roots(0, sp.oo)}")
        print(f"  deg p = {len(pk)-1}, deg G = {len(g)-1}, G(0) = {float(g[0]):.6g}, lead(G) = {float(g[-1]):.6g}")
        # paper's Q (eq. after (B)) equals 11^12 * D * G when s = 11/10 ?
        Q = sp.expand(D * (10**12 - 2 * 10**6 * 11**6 * Y**3) * (1 + Y)**26
                      - 11**12 * Y**6 * sum(int(x * D) * factorial(n + 3) * S(n + 4) * (1 + Y)**(22 - n)
                                            for n, x in enumerate(a)))
        print(f"  paper's Q == 11^12 * D * G (same polynomial): {sp.expand(Q - 11**12 * D * G) == 0}")
    bound = sum(x * factorial(n + 4) for n, x in enumerate(a)) / 2
    print(f"{label}: (A) p>=0 on [0,oo): {okA} (roots in (0,oo): {nA});  "
          f"(B) H<=V(s r): {okB} (roots in (0,oo): {nB});  bound = {float(-bound):.12f}")
    return okA, okB, bound, g


a0 = [Fr(x, D) for x in A]
print("== certificate as printed in paper.tex Table 1, s = 11/10 ==")
okA, okB, bound, g = check(a0, Fr(11, 10), "paper", verbose=True)
print(f"exact bound = -{bound.numerator}/{bound.denominator}")
digits = bound.numerator * 10**30 // bound.denominator    # exact truncation, 30 decimals
print(f"           = -{digits // 10**30}.{digits % 10**30:030d}...  ; below 9.1773: {bound < Fr(91773, 10000)}")
c12 = -(-bound * 10**12 // 1)                             # ceil(|bound| * 10^12)
print(f"  proved: sum_(i<j) V >= -{c12 // 10**12}.{c12 % 10**12:012d} * N"
      f"  (|bound| rounded up to 12 decimals; check: {Fr(c12, 10**12) >= bound})")

# ---------- margins (high-precision floating point, for information only) ----------
mp.mp.dps = 60
def p_val(x):
    return sum(mp.mpf(c.numerator) / c.denominator * x**n for n, c in enumerate(a0))
def H4pi(r):  # direct quadrature of (1/r) int k sin(rk) W(k) dk, independent of S_m
    f = lambda t: t * mp.sin(r * t) * mp.e**(-t) * t**2 * p_val(t)
    return mp.quad(f, mp.linspace(0, 200, 81)) / r
def H4pi_closed(r):
    return sum(mp.mpf(c.numerator) / c.denominator * mp.factorial(n + 3) *
               mp.im(1 / (1 - 1j * r)**(n + 4)) for n, c in enumerate(a0)) / r
def V(r):
    return r**-12 - 2 * r**-6
print("\nquadrature vs closed form of H/(4pi):")
for r in [mp.mpf('0.5'), mp.mpf('0.9'), mp.mpf('1.2'), mp.mpf('2.5')]:
    print(f"  r={mp.nstr(r,3)}: quad {mp.nstr(H4pi(r), 15)}, closed {mp.nstr(H4pi_closed(r), 15)}, V(1.1r) {mp.nstr(V(r*mp.mpf('1.1')), 15)}")

mp.mp.dps = 40
ks = [mp.mpf(i) / 100 for i in range(0, 8001)]
pmin = min((p_val(x), x) for x in ks)
print(f"\nmin p(k) on grid k in [0,80] step 0.01: {mp.nstr(pmin[0], 6)} at k = {mp.nstr(pmin[1], 5)}")
Ggrid = []
for i in range(1, 4001):
    r = mp.mpf(i) / 400  # r in (0, 10]
    Ggrid.append(((V(mp.mpf('1.1') * r) - H4pi_closed(r)) / abs(V(mp.mpf('1.1') * r)), r))
gm = sorted(Ggrid)[:1][0]
print(f"min of (V(1.1r)-H/4pi)/|V(1.1r)| on r in (0,10] step 0.0025: {mp.nstr(gm[0], 6)} at r = {mp.nstr(gm[1], 5)}")
# large-r behaviour: leading coefficients
print(f"r -> oo: r^6*H/(4pi) -> {mp.nstr(mp.mpf(24 * (A[1] - A[0])) / D, 12)}  vs r^6*V(1.1 r) -> {mp.nstr(-2 / mp.mpf('1.1')**6, 12)}")

# ---------- negative controls ----------
print("\n== controls (each should fail at least one condition, or give a larger bound) ==")
check(a0, Fr(111, 100), "s = 1.11")
check(a0, Fr(109, 100), "s = 1.09")
check([x * Fr(99, 100) for x in a0], Fr(11, 10), "p * 0.99")
check([x * Fr(101, 100) for x in a0], Fr(11, 10), "p * 1.01")
check([a0[0] - Fr(1, 10**4)] + a0[1:], Fr(11, 10), "a_0 - 1e-4")
check(a0[:-1] + [a0[-1] * Fr(1, 2)], Fr(11, 10), "a_22 / 2")

if len(sys.argv) > 1:
    rec = json.load(open(sys.argv[1]))
    same = [Fr(x) for x in rec["p"]] == a0 and Fr(rec["s"]) == Fr(11, 10)
    print(f"\ncoefficients in {sys.argv[1].split('/')[-1]} identical to paper Table 1: {same}")
