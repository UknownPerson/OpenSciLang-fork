"""Independent check of the no-intercept quadratic fit described in Treu et al. (2024) Sect. 2.5.

Model (paper): annual means y(t) minus the 1900-1905 mean are fitted as b*t + a*t^2 with no intercept.
Test signal: a pure linear ramp of 2 mm/yr (zero true acceleration), t in years since 1900-01.
Annual-mean time of year k is k + 11/24 (mean of monthly centres k + m/12, m = 0..11).
"""
from fractions import Fraction as F

rate = F(2)
t = [F(k) + F(11, 24) for k in range(116)]          # 1900..2015
y = [rate * x for x in t]
off = sum(y[:6]) / 6                                 # 1900-1905 mean
z = [v - off for v in y]

s2 = sum(x**2 for x in t); s3 = sum(x**3 for x in t); s4 = sum(x**4 for x in t)
sy = sum(x * v for x, v in zip(t, z)); s2y = sum(x * x * v for x, v in zip(t, z))
det = s2 * s4 - s3 * s3
b = (s4 * sy - s3 * s2y) / det
a = (s2 * s2y - s3 * sy) / det
fit = lambda x: b * x + a * x * x
print(f"offset(1900-1905) = {float(off):.4f} mm (centre t = {float(off / rate):.4f} yr)")
print(f"b = {float(b):.5f} mm/yr, a = {float(a):+.7f} mm/yr^2")
print(f"fitted trend change 1900-1905 -> 2010-2015: {float(sum(fit(x) for x in t[-6:]) / 6 - sum(fit(x) for x in t[:6]) / 6):.3f} mm"
      f" (true {float(sum(z[-6:]) / 6 - sum(z[:6]) / 6):.3f} mm)")
print(f"residual (data - trend) at 2015: {float(z[-1] - fit(t[-1])):+.3f} mm; at 1900: {float(z[0] - fit(t[0])):+.3f} mm")
# control: same fit with an intercept recovers the ramp exactly
n = len(t); s1 = sum(t); s0y = sum(z)
import numpy as np
A = np.array([[1.0, float(x), float(x) ** 2] for x in t])
coef = np.linalg.lstsq(A, np.array([float(v) for v in z]), rcond=None)[0]
print(f"control with intercept: c={coef[0]:.4f}, b={coef[1]:.5f}, a={coef[2]:+.2e}")
