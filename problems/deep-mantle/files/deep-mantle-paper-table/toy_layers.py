"""Toy two-layer weighted average for topic deep-mantle, gap 2.

THIS IS A SELF-MADE TOY. The weights are not sensitivity kernels of any
real observation (body tide, Stoneley mode, geoid). Anomalies are
relative density anomalies dln(rho) = (rho - rho_ref) / rho_ref in percent.

Average = w * bottom + (1 - w) * upper, w = bottom-layer weight.
Exact arithmetic with fractions; no random numbers, so no seed is needed.
Run: python toy_layers.py
"""
from fractions import Fraction as F
import sys

R_E, R_C = 6371, 3480          # km, PREM radii as quoted by Richards et al. 2023, Sec. 2.1.2


def avg(w, bottom, upper):
    return w * bottom + (1 - w) * upper


def shell(r0, r1):              # volume of a spherical shell, units of (4/3)pi km^3
    return r1 ** 3 - r0 ** 3


def pct(x):
    return f"{float(x):+.4f} %"


print(f"python {sys.version.split()[0]}")
print("A. Specified cases (topic gap 2)")
print("case        upper    bottom   w_bottom  average")
cases = [("layered", F(-2, 10), F(6, 10)), ("control", F(-2, 10), F(-2, 10))]
for name, up, bot in cases:
    for w in (F(1, 10), F(3, 4)):
        a = avg(w, bot, up)
        print(f"{name:10s} {float(up):+.2f} %  {float(bot):+.2f} %  {float(w):5.2f}    {pct(a)}  (= {a} %)")

up, bot = F(-2, 10), F(6, 10)
w_star = -up / (bot - up)
print("\nB. Bottom weight at which the layered average changes sign")
print(f"w* = -upper/(bottom - upper) = {w_star} = {float(w_star):.4f}")
for w in (F(0), F(1, 10), F(2, 10), F(1, 4), F(3, 10), F(1, 2), F(3, 4), F(1)):
    print(f"  w = {float(w):4.2f}  average = {pct(avg(w, bot, up))}")

print("\nC. Bottom anomaly needed to reach a zero average for a given weight (upper fixed at -0.2 %)")
for w in (F(1, 10), F(3, 4)):
    print(f"  w = {float(w):4.2f}  bottom_zero = {pct(-(1 - w) * up / w)}")

print("\nD. Geometric fractions only (NOT kernel weights): 100 km base layer")
for label, h_top in (("column 0-391 km above CMB (Koelemeijer et al. 2017: below 2,500 km depth)", 391),
                     ("column 0-891 km above CMB (Richards et al. 2023: below 2,000 km depth)", 891)):
    thick = F(100, h_top)
    vol = F(shell(R_C, R_C + 100), shell(R_C, R_C + h_top))
    print(f"  {label}")
    print(f"    thickness fraction = {float(thick):.4f}, shell-volume fraction = {float(vol):.4f}")

print("\nE. Arithmetic on two descriptions of Lau et al. 2017 (same lateral mask assumed)")
h_two_thirds = F(2, 3) * 1000          # abstract: LLSVPs extend ~1,000 km; 'bottom two-thirds'
m_abs = F(5, 1000) * shell(R_C, R_C + h_two_thirds)
m_rich = F(1, 100) * shell(R_C, R_C + 350)  # Richards et al. 2023 p.2: ~1 % within bottom ~350 km
print(f"  0.5 % over 0-{float(h_two_thirds):.0f} km : {float(m_abs):.4e}  (units: fractional anomaly x (4/3)pi km^3)")
print(f"  1.0 % over 0-350 km : {float(m_rich):.4e}")
print(f"  ratio (Richards description / abstract) = {float(m_rich / m_abs):.3f}")
print("  (geometric proxy; equals an excess-mass ratio only for constant reference density)")
m_rich_10 = F(11, 10) * m_rich
m_abs_10 = F(5, 1000) * (shell(R_C, R_C + h_two_thirds) + F(1, 10) * shell(R_C, R_C + 350))
print(f"  ratio if reference density is 10 % higher below 350 km = {float(m_rich_10 / m_abs_10):.3f}")
