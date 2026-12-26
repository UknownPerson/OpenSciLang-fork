# Independent recheck of legacy-cb82eb448265 (Newton 1701 cooling scale).
# Methods differ from the original record: mpmath tanh-sinh quadrature (30 digits)
# for cooling times, scipy DOP853 for trajectories, exact Fractions for the print.
from fractions import Fraction as F
import math
import mpmath as mp
from scipy.integrate import solve_ivp

mp.mp.dps = 30

# --- 1. Printed table, geometric rows 12|1..192|5 (pp. 824-827, read from scan;
#        the 5 air-temperature entries before 12|1 are not included): parts vs 12*2^(g-1)
rows = [(12, 1), (F(157, 11), F(5, 4)), (17, F(3, 2)), (F(222, 11), F(7, 4)), (24, 2),
        (F(314, 11), F(9, 4)), (34, F(5, 2)), (F(444, 11), F(11, 4)), (48, 3), (57, F(13, 4)),
        (68, F(7, 2)), (81, F(15, 4)), (96, 4), (114, F(17, 4)), (136, F(9, 2)),
        (161, F(19, 4)), (192, 5)]
print("1. table rows:", len(rows))
e11, eint = 0, 0
for p, g in rows:
    d = float(p) - 12 * 2 ** float(F(g) - 1)
    if F(p).denominator == 11:
        e11 = max(e11, abs(d))
    elif F(g) >= 3:
        eint = max(eint, abs(d))
    print(f"   g={str(g):5s} printed={float(p):9.4f} exact={12*2**float(F(g)-1):9.4f} diff={d:+.4f}")
print(f"   max|diff| /11 fractions={e11:.6f}; integers g>=3: {eint:.6f}")

# --- 2. p. 827-828 oil volumes and stated ratios
V0, Vb = 10000, 10256
print("2. oil thermometer")
for name, V, r, pr in [("body", 10256, F(40, 39), 12), ("water begins boil", 10705, F(15, 14), 33),
                       ("water boils vehemently", 10725, F(15, 14), 34),
                       ("tin begins to stiffen", 11516, F(15, 13), 72),
                       ("tin wholly stiff", 11496, F(23, 20), 70)]:
    pv = F(12 * (V - V0), Vb - V0)
    prr = 12 * (r - 1) / (F(40, 39) - 1)
    print(f"   {name:23s} V={V} -> {pv} = {float(pv):.4f}; ratio {r} -> {prr} = {float(prr):.4f}; "
          f"V/V0={V/V0:.5f} vs ratio {float(r):.5f}; printed {pr}")
print("   V needed for 72 parts:", V0 + F(72 * (Vb - V0), 12))

# --- 3. Lumped iron plate: radiation + convection, calibrate on 232->36 C
sig, eps, K = mp.mpf("5.67e-8"), mp.mpf("0.8"), mp.mpf("273.15")
mcA = mp.mpf(7870) * 450 * mp.mpf("0.005")


def q(T, Ta, h):  # heat flux per area, Kelvin
    return h * (T - Ta) + eps * sig * (T**4 - Ta**4)


def tcool(T1, T2, Ta, h):  # Celsius in, seconds out
    a, b, ta = T2 + K, T1 + K, Ta + K
    return mcA * mp.quad(lambda T: 1 / q(T, ta, h), [a, b])


def infer(Ttrue, Ta, h):
    k = mp.log((232 - Ta) / mp.mpf(36 - Ta)) / tcool(232, 36, Ta, h)
    return Ta + (232 - Ta) * mp.e ** (k * tcool(Ttrue, 232, Ta, h))


print("3. inferred T (Ta=10 C) for true Sb 631, Pb 327, Bi 271.4")
for h in (10, 25, 50, 100):
    print(f"   h={h:3d}: Sb={float(infer(631, 10, h)):.3f} Pb={float(infer(327, 10, h)):.3f} "
          f"Bi={float(infer(mp.mpf('271.4'), 10, h)):.3f}")
for h in (25, 50):
    print(f"   Ta sensitivity h={h}: " + ", ".join(
        f"Ta={Ta}:{float(infer(631, Ta, h)):.2f}" for Ta in (0, 5, 10, 15)))

print("   parts->C (12->36C, 33->100C, 34->100C):")
for p in (72, 81, 96, 146):
    print(f"     {p}: {p*3:.1f} {p*100/33:.1f} {p*100/34:.1f}")

# --- 4. flux criterion eta = h_rad/h <= 0.1
ta10 = 10 + K
hrad = lambda T: eps * sig * (T**2 + ta10**2) * (T + ta10)
print("4. flux criterion")
for h in (10, 25, 50, 100):
    eta0 = 4 * eps * sig * ta10**3 / h
    if eta0 >= mp.mpf("0.1"):
        print(f"   h={h}: eta(Ta)={float(eta0):.4f} -> no admissible T")
        continue
    Tc = mp.findroot(lambda T: hrad(T) / h - mp.mpf("0.1"), 400) - K
    tex = tcool(Tc, 20, 10, h)
    tcv = mcA / h * mp.log((Tc - 10) / 10)
    print(f"   h={h}: T_crit={float(Tc):.3f} C; time rel err (T_crit->20 C)={float(1-tex/tcv):.4f} "
          f"<= 1/11={1/11:.4f}")
    ra = tcool(1000, 20, 10, h) / (mcA / h * mp.log(mp.mpf(990) / 10))
    print(f"        t_ex/t_conv(1000->20)={float(ra):.5f}, bounds "
          f"[{float(1/(1+hrad(1000+K)/h)):.5f}, {float(1/(1+hrad(20+K)/h)):.5f}]")

h = 100.0
mcAf, ta, s, e = float(mcA), float(ta10), 5.67e-8, 0.8
sol = solve_ivp(lambda t, T: [-(h * (T[0] - ta) + e * s * (T[0]**4 - ta**4)) / mcAf],
                (0, 1000), [190 + 273.15], method="DOP853", rtol=1e-12, atol=1e-12,
                t_eval=[200, 500, 1000])
k = h / mcAf
print(f"   eta(190C)={float(hrad(190+K)/100):.5f}")
for t, T in zip(sol.t, sol.y[0]):
    rel = 1 - (T - ta) / (180 * math.exp(-k * t))
    print(f"   t={t:.0f}s kt={k*t:.3f}: rel err={rel:.4f}  envelope={1-math.exp(-0.1*k*t):.4f}")

# --- 5. pure natural convection h = C dT^(1/4), eps=0: closed form, no free parameter
print("5. natural convection only")
for Ta in (0, 10):
    d1, d2 = mp.mpf(232 - Ta), mp.mpf(36 - Ta)
    out = []
    for nm, Tt in (("Bi", mp.mpf("271.4")), ("Pb", 327), ("Sb", 631), ("1000", 1000)):
        dh = Tt - Ta
        # t ~ dT2^-1/4 - dT1^-1/4 ; k_cal = ln(d1/d2)/t_cal
        r = (d1**-0.25 - dh**-0.25) / (d2**-0.25 - d1**-0.25)
        out.append(f"{nm}:{float(Ta + d1 * (d1/d2)**r):.2f}")
    print(f"   Ta={Ta}: " + ", ".join(out))
# numerical cross-check of the closed form with an ODE solve (kappa arbitrary)
kap = 1e-3
f = lambda t, y: [-kap * y[0]**1.25]
ev = lambda lv: (lambda t, y: y[0] - lv)
sol = solve_ivp(f, (0, 1e7), [621.0], method="DOP853", rtol=1e-12, atol=1e-12,
                events=[ev(222.0), ev(26.0)])
t232, t36 = sol.t_events[0][0], sol.t_events[1][0]
kc = math.log(222 / 26) / (t36 - t232)
print(f"   ODE check Sb Ta=10: {10 + 222*math.exp(kc*t232):.3f}")

# --- 6. Section II.1 controls (Parts A-C), exact Fractions, built step by step
print("6. Parts A-C controls")
a0, a1 = F(4), F(2)
print(f"   from (4, 2): geometric next = {a1 * a1 / a0}, linear next = {2 * a1 - a0}")
for s in (F(0), F(27315, 100), F(-100)):
    Ta, x = 20 + s, [100 + s, 60 + s]  # two readings, ambient shifted with them
    while len(x) < 4:  # geometric in excess over ambient
        x.append(Ta + (x[-1] - Ta) ** 2 / (x[-2] - Ta))
    print(f"   shift {str(s):7s}: series minus shift = {[str(v - s) for v in x]}")
for kdt in (F(1, 2), F(1), F(3, 2), F(2), F(5, 2)):
    y = F(80)
    for _ in range(4):  # explicit Euler: y <- y - k*dt*y
        y -= kdt * y
    print(f"   Euler k*dt={str(kdt):3s}: 4 steps from 80 -> {y}")
