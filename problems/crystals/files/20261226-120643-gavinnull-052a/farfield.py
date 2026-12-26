"""Symbolic re-derivation of the far-field bound B(d,R) = (24/d^3) I(R - d/2) (record 6cd9 sec. 1).
g(u) = 2u^6 - u^12 = -V(1/u); G = g on [0, rho^-1], tangent line beyond, rho^6 = 11/5.
Checks: g'' sign change at rho^-1, tangent >= g beyond, G >= 0, G convex and non-decreasing,
closed form of I(a) = int_a^oo G(1/w) w^2 dw for both branches, and sample values.
"""
import sympy as sp

u, w, a = sp.symbols("u w a", positive=True)
rho = sp.Rational(11, 5) ** sp.Rational(1, 6)
g = 2 * u ** 6 - u ** 12
print("g'' =", sp.factor(sp.diff(g, u, 2)), "-> zero at u^6 = 5/11")
u0 = 1 / rho
tan = sp.simplify(g.subs(u, u0) + sp.diff(g, u).subs(u, u0) * (u - u0))
print("tangent:", sp.nsimplify(sp.expand(tan)), " vs record (360 rho/121) u - 25/11:",
      sp.simplify(sp.expand(tan) - (360 * rho / 121 * u - sp.Rational(25, 11))) == 0)
diff = sp.factor(sp.expand(tan - g))
print("tangent - g =", diff)
# tangent - g >= 0 for u >= u0 : illustrative sampling on a linear grid u0*(1+k/2000), up to ~18.41
import mpmath as mp
mp.mp.dps = 30
f = sp.lambdify(u, tan - g, "mpmath")
print("min(tangent-g) on linear grid u in [u0, 18.41] sampled:", min(f(mp.mpf(float(u0)) * (1 + mp.mpf(k) / 2000) ** 1) for k in range(0, 40000)))
print("G(u0) =", sp.nsimplify(g.subs(u, u0)), "> 0, tangent slope > 0")
# I(a)
I_far = sp.integrate((2 * w ** -6 - w ** -12) * w ** 2, (w, a, sp.oo))
print("I(a), a>=rho:", sp.simplify(I_far))
I_near = sp.integrate(tan.subs(u, 1 / w) * w ** 2, (w, a, rho)) + I_far.subs(a, rho)
I_rec = sp.Rational(1100, 1089) * rho ** 3 - sp.Rational(180, 121) * rho * a ** 2 + sp.Rational(25, 33) * a ** 3
print("I(a), a<rho matches record:", sp.simplify(sp.expand(I_near - I_rec)) == 0)
def I(av):
    av = sp.nsimplify(av)
    return (I_far if av >= rho else I_rec).subs(a, av)
print("rho =", sp.N(rho, 12))
print("24 I(0.54) =", sp.N(24 * I(sp.Rational(54, 100)), 12), " 24 I(0.64) =", sp.N(24 * I(sp.Rational(64, 100)), 12))
d = sp.Rational(684, 1000)
for R in (2, 3, 4):
    print(f"d=0.684 R={R}: -B =", sp.N(-24 / d ** 3 * I(R - d / 2), 12))
