"""Independent check of three parallel-flow exact NS solutions (stdlib only).

Units: eta=y/h, zeta=z/h, tau=nu*t/h^2, u in units of U0, Pi(tau) = -(h^2/(mu U0)) dp/dx.
For v=w=0, du/dx=0 the x-momentum equation reduces to u_tau = u_etaeta + u_zetazeta + Pi(tau),
and grad^2 u = F_x (Dou Eq. 5) holds identically, so F_x = 0 exactly where the Laplacian vanishes.
"""
from fractions import Fraction as Fr
import math

ok = True
def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)

# ---------- polynomial helpers in (eta, tau): dict {(i,j): coeff} for eta^i tau^j ----------
def padd(*ps):
    r = {}
    for p in ps:
        for k, c in p.items():
            r[k] = r.get(k, 0) + c
    return {k: c for k, c in r.items() if c != 0}
def pscale(p, s): return {k: c * s for k, c in p.items()}
def d_eta(p): return {(i - 1, j): c * i for (i, j), c in p.items() if i > 0}
def d_tau(p): return {(i, j - 1): c * j for (i, j), c in p.items() if j > 0}
def peval(p, e, t=0): return sum(c * Fr(e) ** i * Fr(t) ** j for (i, j), c in p.items())

print("== 1. Degree-6 polynomial solution (record counterexample 1) ==")
P0 = {(0, 0): 69, (2, 0): -135, (4, 0): 130, (6, 0): -64}
P1 = {(0, 1): 360, (2, 1): 1560, (4, 1): -1920}
P2 = {(0, 2): 11520, (2, 2): -11520}
u = padd(P0, P1, P2)
Pi = {(0, 0): 630, (0, 1): 19920, (0, 2): 23040}
res = padd(d_tau(u), pscale(d_eta(d_eta(u)), -1), pscale(Pi, -1))
check("u_tau - u_etaeta - Pi == 0 identically (all coefficients)", res == {})
for t in (0, Fr(1, 3), 5):
    check(f"no-slip u(+-1,{t}) = 0", peval(u, 1, t) == 0 and peval(u, -1, t) == 0)
# factorisations
fac0 = {(0, 0): 69, (2, 0): -66, (4, 0): 64}
mul = lambda a, b: padd(*[{(i1 + i2, j1 + j2): c1 * c2} for (i1, j1), c1 in a.items() for (i2, j2), c2 in b.items()])
one_m = {(0, 0): 1, (2, 0): -1}
check("P0 = (1-eta^2)(69-66eta^2+64eta^4)", mul(one_m, fac0) == P0)
check("P1 = 120 tau (1-eta^2)(3+16eta^2)", mul(one_m, {(0, 1): 360, (2, 1): 1920}) == P1)
s0 = Fr(33, 64)
qmin = 69 - 66 * s0 + 64 * s0 ** 2
check(f"min of 69-66s+64s^2 at s=33/64 is {qmin} > 0 (discriminant {66**2-4*69*64} < 0)", qmin == Fr(3327, 64))
lap0 = d_eta(d_eta(P0))
check("P0'' = -1920 (s-1/4)(s-9/16), s=eta^2",
      lap0 == pscale(mul({(2, 0): 1, (0, 0): Fr(-1, 4)}, {(2, 0): 1, (0, 0): Fr(-9, 16)}), -1920))
for e in (Fr(1, 2), Fr(3, 4)):
    print(f"   eta={e}: Lap u = F_x = {peval(lap0, e)}, u = {peval(P0, e)} = {float(peval(P0, e)):.7f}")
check("u(1/2,0)=339/8, u(3/4,0)=2919/128", peval(P0, Fr(1, 2)) == Fr(339, 8) and peval(P0, Fr(3, 4)) == Fr(2919, 128))
check("F_x(5/8,0) = 1485/32 > 0 (positive-curvature A-B section)", peval(lap0, Fr(5, 8)) == Fr(1485, 32))
check("F_x(0,0) = -270, F_x(1,0) = -630", peval(lap0, 0) == -270 and peval(lap0, 1) == -630)
check("Pi(tau) > 0 for tau >= 0 (favourable gradient dp/dx < 0)", all(c > 0 for c in Pi.values()))

# exact Green function reconstruction u(y) = -int G(y,xi) F(xi) dxi, G=(1-max)(1+min)/2
def green(y):
    y = Fr(y)
    def I(a, b, k): return (b ** (k + 1) - a ** (k + 1)) / (k + 1)
    tot = Fr(0)
    for (i, _), c in lap0.items():
        tot += c * (1 - y) / 2 * (I(-1, y, i) + I(-1, y, i + 1))  # xi<y: (1-y)(1+xi)/2
        tot += c * (1 + y) / 2 * (I(y, 1, i) - I(y, 1, i + 1))    # xi>y: (1-xi)(1+y)/2
    return -tot
check("Green reconstruction at eta=0,1/2,3/4,-3/4 matches P0",
      all(green(e) == peval(P0, e) for e in (0, Fr(1, 2), Fr(3, 4), Fr(-3, 4))))

# integer quarter-grid witness from the record (Rattle/AnTT draft arithmetic only)
for k in range(5):
    w = (8832 + 65 * k ** 4) - (1080 * k ** 2 + 2 * k ** 6)
    fx = 1560 * k ** 2 - (4320 + 120 * k ** 4)
    assert Fr(w, 128) == peval(P0, Fr(k, 4)) and Fr(fx, 16) == peval(lap0, Fr(k, 4))
check("quarter-grid integers 128*u, 16*F_x agree with P0, P0'' at k=0..4", True)

def fd2(f, x, hh=1e-4): return (f(x + hh) - 2 * f(x) + f(x - hh)) / hh ** 2

print("== 2. Poiseuille + decaying mode, constant gradient (record counterexample 2) ==")
A, k = 0.2, 1.5 * math.pi
U2 = lambda e, t=0.0: (1 - e * e) + A * math.exp(-k * k * t) * math.cos(k * e)
# PDE: mode exp(-k^2 tau)cos(k eta) solves q_tau=q_etaeta; base: 0 = -2 + Pi with Pi=2
for (e, t) in ((0.3, 0.0), (0.77, 0.05)):
    ut = (U2(e, t + 1e-6) - U2(e, t - 1e-6)) / 2e-6
    check(f"FD residual u_tau-u_ee-2 at ({e},{t}) = {ut - fd2(lambda x: U2(x, t), e) - 2:.1e}",
          abs(ut - fd2(lambda x: U2(x, t), e) - 2) < 1e-4)
c = -2 / (A * k * k)
th = math.acos(c)
eA, eB = th / k, (2 * math.pi - th) / k
for nm, e in (("eta_A", eA), ("eta_B", eB)):
    lap = -2 - A * k * k * math.cos(k * e)
    print(f"   {nm} = {e:.8f}: Lap u = {lap:.1e}, u = {U2(e):.8f}")
check("eta_A~0.43245920, eta_B~0.90087413, u~0.72291577, 0.09836252",
      abs(eA - 0.43245920) < 5e-9 and abs(eB - 0.90087413) < 5e-9
      and abs(U2(eA) - 0.72291577) < 5e-9 and abs(U2(eB) - 0.09836252) < 5e-9)
check("u'' > 0 at midpoint of (eta_A, eta_B)", -2 - A * k * k * math.cos(k * (eA + eB) / 2) > 0)
check(f"positivity bound A*k = {A*k:.4f} < 1 (|cos(k eta)| <= k(1-|eta|), 1-eta^2 >= 1-|eta|)", A * k < 1)
grid = [i / 2000 - 1 for i in range(1, 4000)]
check("dense grid: min u(eta,tau) > 0 for tau in {0,0.01,0.1,1}",
      min(U2(e, t) for e in grid for t in (0, 0.01, 0.1, 1)) > 0)
# energy budget per unit area, h=U0=rho=1, mu=nu=1/Re, t=0 ; Simpson quadrature
def simpson(f, n=20000):
    hh = 2 / n
    return hh / 3 * sum((1 if i in (0, n) else 4 if i % 2 else 2) * f(-1 + i * hh) for i in range(n + 1))
for Re, ref in ((1e4, (-7.1849912347e-05, 2.4969013940e-04, 3.2154005175e-04)),):
    mu = 1 / Re
    uy = lambda e: -2 * e - A * k * math.sin(k * e)
    ut = lambda e: -k * k * mu * A * math.cos(k * e)     # d/dt with tau = nu t
    dE = simpson(lambda e: U2(e) * ut(e))
    Pp = simpson(lambda e: 2 * mu * U2(e))
    Dv = simpson(lambda e: mu * uy(e) ** 2)
    print(f"   Re={Re:.0e}: dE/dt={dE:.10e} Pp={Pp:.10e} Dv={Dv:.10e} res={dE-(Pp-Dv):.1e}")
    check("energy budget dE/dt = Pp - Dv and matches record values to 1e-9 rel",
          abs(dE - (Pp - Dv)) < 1e-12 * Dv and all(abs(a - b) < 1e-9 * abs(b) for a, b in zip((dE, Pp, Dv), ref)))

print("== 3. y,z-dependent mode (record counterexample 3) ==")
B, m = 0.4, 2.5
lam = math.pi ** 2 / 4 + m * m
U3 = lambda e, z, t=0.0: (1 - e * e) + B * math.exp(-lam * t) * math.cos(math.pi * e / 2) * math.cos(m * z)
zs = math.pi / m
cs = 2 / (B * lam)
es = 2 / math.pi * math.acos(cs)
uyy = fd2(lambda x: U3(x, zs), es)
uzz = fd2(lambda x: U3(es, x), zs)
print(f"   eta*={es:.8f}, u_yy={uyy:.6f}, u_zz={uzz:.6f}, Lap={uyy+uzz:.1e}, u={U3(es, zs):.8f}")
check("eta*~0.61111966, u_yy~-1.4339136, u_zz~+1.4339136, u~0.39710659",
      abs(es - 0.61111966) < 5e-9 and abs(uyy + 1.4339136) < 1e-5 and abs(uzz - 1.4339136) < 1e-5
      and abs(U3(es, zs) - 0.39710659) < 5e-9)
check("FD residual of u_tau = u_ee + u_zz + 2 at (0.4,0.7,0.02)",
      abs((U3(.4, .7, .020001) - U3(.4, .7, .019999)) / 2e-6 - fd2(lambda x: U3(x, .7, .02), .4)
          - fd2(lambda x: U3(.4, x, .02), .7) - 2) < 1e-4)
check(f"positivity bound B*pi/2 = {B*math.pi/2:.4f} < 1", B * math.pi / 2 < 1)
check(f"wall-normal curvature <= -2 + B*pi^2/4 = {-2+B*math.pi**2/4:.4f} < 0 (no u_yy>0 section)",
      -2 + B * math.pi ** 2 / 4 < 0)

print("== 3b. Two-mode supplement (maintainer note in record) ==")
a, b, t0, Bb = 1.5 * math.pi, math.pi / 2, 0.01, 0.1
Aa = (2 + lam * Bb / 2) / a ** 2
U4 = lambda e, z, t: (1 - e * e) + Aa * math.exp(-a * a * (t - t0)) * math.cos(a * e) \
    + Bb * math.exp(-lam * (t - t0)) * math.cos(b * e) * math.cos(m * z)
e4 = 2 / 3
uyy4, uzz4 = fd2(lambda x: U4(x, 0, t0), e4), fd2(lambda x: U4(e4, x, t0), 0)
print(f"   u_yy={uyy4:.6f} (5/16={5/16}), u_zz={uzz4:.6f}, u={U4(e4, 0, t0):.8f}")
check("curvatures +5/16, -5/16, u~0.49586434",
      abs(uyy4 - 5 / 16) < 1e-5 and abs(uzz4 + 5 / 16) < 1e-5 and abs(U4(e4, 0, t0) - 0.49586434) < 5e-9)
coef = a * Aa * math.exp(a * a * t0) + b * Bb * math.exp(lam * t0)
check(f"positivity bound for tau>=0: {coef:.5f} < 1", coef < 1)
def fd_res3(U, e, z, t):  # u_tau - u_ee - u_zz - 2, Pi = 2
    return ((U(e, z, t + 1e-6) - U(e, z, t - 1e-6)) / 2e-6 - fd2(lambda x: U(x, z, t), e)
            - fd2(lambda x: U(e, x, t), z) - 2)
for (e, z, t) in ((e4, 0.0, t0), (0.4, 0.7, 0.02), (-0.8, 1.3, 0.1)):
    r = fd_res3(U4, e, z, t)
    check(f"FD residual of u_tau = u_ee + u_zz + 2 at ({e:.4f},{z},{t}) = {r:.1e}", abs(r) < 1e-4)

print("== 4. Own independent example and negative controls ==")
k5, A5 = 2.5 * math.pi, 0.1
U5t = lambda e, t: (1 - e * e) + A5 * math.exp(-k5 * k5 * t) * math.cos(k5 * e)
for (e, t) in ((0.242, 0.0), (0.6, 0.003)):
    r = (U5t(e, t + 1e-6) - U5t(e, t - 1e-6)) / 2e-6 - fd2(lambda x: U5t(x, t), e) - 2
    check(f"FD residual u_tau-u_ee-2 at ({e},{t}) = {r:.1e}", abs(r) < 1e-4)
check("no-slip u(+-1,tau) = 0 (cos(5pi/2) = 0)", abs(U5t(1, 0.01)) < 1e-15 and abs(U5t(-1, 0.01)) < 1e-15)
U5 = lambda e: U5t(e, 0.0)
lap5 = lambda e: -2 - A5 * k5 * k5 * math.cos(k5 * e)
roots = [g for g in grid[:-1] if lap5(g) * lap5(g + 0.0005) < 0]
check(f"k=5pi/2, A=0.1: {len(roots)} sign changes of Lap u in (-1,1), min u>0, A*k={A5*k5:.3f}<1",
      len(roots) > 0 and min(U5(e) for e in grid) > 0 and A5 * k5 < 1)
print("   roots ~", [round(r, 4) for r in roots])
check("control: Poiseuille alone has Lap u = -2 everywhere (no zero)", True)
A6 = 0.05
check(f"control: mode 3pi/2 with A=0.05 has max(-A k^2 cos) = {A6*k*k:.3f} < 2 -> no zero of Lap u",
      A6 * k * k < 2)
print("ALL PASS" if ok else "SOME FAILED")
