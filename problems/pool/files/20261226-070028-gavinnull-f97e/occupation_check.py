# Independent recomputation of the Stokes thermal factor n+1 at T = 290 K, 100 cm^-1.
from math import pi, expm1, exp

h = 6.62607015e-34      # J s (exact, SI 2019)
c = 299792458.0         # m/s (exact)
kB = 1.380649e-23       # J/K (exact)
hbar = h / (2 * pi)
# CODATA 2018 atomic-unit conversions (Hartree): 1 Eh = 219474.6313632 cm^-1, 1 K = 3.1668115634556e-6 Eh
EH_CM = 219474.6313632
K_EH = 3.1668115634556e-6

T = 290.0
sig_cm = 100.0
sig_m = sig_cm * 100.0
f = c * sig_m             # ordinary frequency, Hz
Om = 2 * pi * f           # angular frequency, rad/s (eq 3 uses exp(-i Omega t))

x_si = hbar * Om / (kB * T)                     # route A: hbar*Omega with Omega in rad/s
x_c2 = (h * c / kB) * 100 * sig_cm / T          # route B: second radiation constant c2 (cm K)
x_au = (sig_cm / EH_CM) / (K_EH * T)            # route C: Hartree atomic units, hbar = 1
print("c2 [cm K] =", h * c / kB * 100)
print("x routes A/B/C:", x_si, x_c2, x_au)
print("max rel diff A-B, A-C:", abs(x_c2 / x_si - 1), abs(x_au / x_si - 1))

def row(label, y):
    n = 1 / expm1(y)
    print(f"{label:28s} x={y:.11f} n={n:.8f} n+1={n+1:.8f} n/(n+1)={n/(n+1):.8f} exp(-x)={exp(-y):.8f}")
    return n

n0 = row("correct hbar*2*pi*c*sigma", x_si)
n1 = row("hbar*c*sigma (missing 2pi)", x_si / (2 * pi))
n2 = row("h*2*pi*c*sigma (extra 2pi)", x_si * 2 * pi)
print("series 1/x - 1/2 + x/12 :", 1 / x_si - 0.5 + x_si / 12)
print("ratio (n+1) missing/correct:", (n1 + 1) / (n0 + 1))
# context: approximate 290 K peak positions read off Fig. 1c (omega1 ~ 45, omega5 ~ 85 cm^-1)
for s in (45.0, 85.0):
    y = (h * c / kB) * 100 * s / T
    print(f"sigma={s:5.1f} cm^-1  n correct={1/expm1(y):.4f}  n missing 2pi={1/expm1(y/(2*pi)):.4f}")
