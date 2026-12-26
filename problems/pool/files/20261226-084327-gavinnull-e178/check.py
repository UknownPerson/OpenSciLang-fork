"""Independent recomputation of the M10A / M92B minimum companion masses.

Inputs transcribed from arXiv:2611.02397v1 Table 1 and Sec. III (M10A, Wang et al.)
and arXiv:2606.15639v1 Table 1 and its note (M92B, Yin et al.). Standard library only.
Masses in Msun, x in lt-s, Pb in days.
"""
from fractions import Fraction as Q
from math import pi, radians, sin

TSUN = 4.925490947e-6          # s, value quoted in Wang et al. Sec. III
DAY = 86400.0
C = 299792458.0


def massfn(x, pb, tsun=TSUN):
    return 4 * pi**2 * x**3 / ((pb * DAY) ** 2 * tsun)


def mtot_omdot(om_deg_yr, e, pb):
    w = radians(om_deg_yr) / (365.25 * DAY)
    return (w * (1 - e * e) / 3) ** 1.5 * (pb * DAY / (2 * pi)) ** 2.5 / TSUN


def mc_fixed_total(f, mt, inc=90.0):
    return (f * mt * mt) ** (1 / 3) / sin(radians(inc))


def mc_fixed_pulsar(f, mp, inc=90.0):
    s3 = sin(radians(inc)) ** 3
    lo, hi = 0.0, 10.0
    for _ in range(200):  # m^3 s^3/(mp+m)^2 increases strictly for m>0
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid**3 * s3 / (mp + mid) ** 2 < f else (lo, mid)
    return (lo + hi) / 2


print("== M10A (Wang et al. Table 1) ==")
FA = 0.0022196651
print("f_M recomputed = %.12f (printed 0.0022196651(14))" % massfn(14.246407, 37.3986270))
print("Pdot = -fdot/f^2 = %.4f e-21 (printed -3.456(11))" % (-1.542e-16 / 211.23477609966**2 * 1e21))
for om, lab in [(0.00101, "free PM+px, printed 3.0(5)"),
                (0.00079, "GC PM+px fixed, printed 2.1(4)"),
                (0.00090, "adopted, printed 2.5(6)"),
                (0.00077, "adopted -1 sigma"), (0.00103, "adopted +1 sigma")]:
    print("  omdot=%.5f -> Mtot=%.4f  [%s]" % (om, mtot_omdot(om, 0.1192287, 37.3986270), lab))
mt0 = mtot_omdot(0.00090, 0.1192287, 37.3986270)
sig = 1.5 * mt0 * 0.00013 / 0.00090
print("  linear propagation: Mtot = %.4f +- %.4f" % (mt0, sig))
for mt, lab in [(1.9, "printed 2.5-0.6"), (mt0 - sig, "linear -1s"),
                (mtot_omdot(0.00077, 0.1192287, 37.3986270), "omdot-1s"),
                (2.5, "printed centre"), (mt0, "unrounded centre"),
                (3.1, "printed 2.5+0.6"), (mt0 + sig, "linear +1s")]:
    m = mc_fixed_total(FA, mt)
    print("  Mtot=%.4f (%-16s): Mc,min(i=90)=%.6f  Mtot-Mc,min=%.4f" % (mt, lab, m, mt - m))
print("  Mtot range with Mc,min rounding to 0.20: [%.4f, %.4f)" % ((0.195**3 / FA) ** .5, (0.205**3 / FA) ** .5))
print("  printed Mp,max 2.9 vs 3.1-0.20 = %.2f" % (3.1 - 0.20))
# unrounded (omdot, sigma) on a 1e-7 grid that all print as 0.00090(13)
lin = sub = 0
for i in range(8950, 9050):
    for j in range(1250, 1350):
        om, s = i * 1e-7, j * 1e-7
        mt = mtot_omdot(om, 0.1192287, 37.3986270)
        lin += mc_fixed_total(FA, mt - 1.5 * mt * s / om) < 0.205
        sub += mc_fixed_total(FA, mtot_omdot(om - s, 0.1192287, 37.3986270)) < 0.205
print("  of 10000 grid inputs printing 0.00090(13), Mc,min shows 0.20: linear-1s %d, omdot-1s %d" % (lin, sub))
mt = mtot_omdot(0.000896, 0.1192287, 37.3986270)
sig = 1.5 * mt * 0.000134 / 0.000896
print("  e.g. omdot=0.000896(134): Mtot=%.4f +- %.4f, Mc,min=%.6f, (Mtot+s)-Mc,min=%.4f" % (
    mt, sig, mc_fixed_total(FA, mt - sig), mt + sig - mc_fixed_total(FA, mt - sig)))

print("== M92B (Yin et al. Table 1, Mp=1.35 fixed) ==")
FB = 0.0035502
fb = massfn(2.591407, 2.294099062)
print("f recomputed = %.12f (printed 3.5502e-3)" % fb)
print("f with x-0.5e-6, Pb+0.5e-9 = %.10f" % massfn(2.5914065, 2.2940990625))
print("f with x-3e-6 (1 sigma), Pb+1e-9 = %.10f" % massfn(2.591404, 2.294099063))
for G, M, lab in [(6.67430e-11, 1.98847e30, "G=6.67430e-11, Msun=1.98847e30"),
                  (6.674e-11, 1.989e30, "G=6.674e-11, Msun=1.989e30")]:
    print("  T_sun from %s: f=%.10f" % (lab, massfn(2.591407, 2.294099062, G * M / C**3)))
for f, lab in [(FB, "printed"), (fb, "recomputed")]:
    print("  %-10s f: Mc(i=90)=%.6f  Mc(i=60)=%.6f" % (lab, mc_fixed_pulsar(f, 1.35, 90), mc_fixed_pulsar(f, 1.35, 60)))
for mp in (1.25, 1.35, 1.45, 2.0):
    print("  Mp=%.2f -> Mc,min=%.4f" % (mp, mc_fixed_pulsar(FB, mp)))

print("== trial companion mass 0.210 (exact rationals; feasible iff f*Mtot^2 <= m^3) ==")
m = Q("0.210")
for lab, f, mt in [("M10A Mtot=2.5", Q("0.0022196651"), Q("2.5")),
                   ("M10A Mtot=1.9", Q("0.0022196651"), Q("1.9")),
                   ("M10A Mtot=3.1", Q("0.0022196651"), Q("3.1")),
                   ("M92B Mp=1.35", Q("0.0035502"), Q("1.35") + m)]:
    lhs = f * mt * mt
    print("  %-14s f*Mt^2=%.9f  m^3=%.6f  feasible=%s" % (lab, float(lhs), float(m**3), lhs <= m**3))
c = next(c for c in range(1, 2500) if Q(22196651, 10**10) * Q(25, 10) ** 2 <= Q(c, 1000) ** 3)
print("  M10A Mtot=2.5: smallest feasible companion on 0.001 grid = %.3f" % (c / 1000))
print("  boundary (f,t,c)=(2e7,2000,200): %s ; f+1: %s" % (
    2 * 10**7 * 2000**2 <= 10**7 * 200**3, (2 * 10**7 + 1) * 2000**2 <= 10**7 * 200**3))
print("  u64 bounds: lhs max %d, rhs max %d, u64 max %d" % ((2**32 - 1) * 3300**2, 10**7 * 1900**3, 2**64 - 1))
