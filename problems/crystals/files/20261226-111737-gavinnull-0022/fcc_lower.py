"""Rigorous lower bound on the energy per atom of FCC at its best scale, V(r) = r^-12 - 2 r^-6, pairs counted once.

FCC = {(a, b, c) in Z^3 : a + b + c even} (nearest distance sqrt 2). With n = |v|^2, A6 = sum' n^-3, A12 = sum' n^-6,
and the energy per atom at scale t is (A12 t^-12 - 2 A6 t^-6) / 2, whose minimum over t is -A6^2 / (2 A12).
Lower bound: A12 >= exact partial sum over n <= R^2 (all terms positive);
A6 <= partial sum + tail, tail <= 2 pi [ (R-2)^-3/3 + (R-2)^-4/2 + (R-2)^-5/5 ]
(each lattice point v with |v| > R owns its Voronoi cell, volume 2, circumradius 1, and |v|^-6 <= (|x|-1)^-6 on it).
All arithmetic is exact (integers and fractions); pi < 355/113.
Usage: python fcc_lower.py [R]"""
import sys
from fractions import Fraction as F
import numpy as np

R = int(sys.argv[1]) if len(sys.argv) > 1 else 80
R2 = R * R
count = np.zeros(R2 + 1, dtype=np.int64)
r = np.arange(-R, R + 1, dtype=np.int64)
B, C = np.meshgrid(r, r, indexing='ij')
for a in range(-R, R + 1):
    n = a * a + B * B + C * C
    ok = ((a + B + C) % 2 == 0) & (n <= R2) & (n > 0)
    count += np.bincount(n[ok], minlength=R2 + 1)
ns = [int(n) for n in np.nonzero(count)[0]]
assert all(n % 2 == 0 for n in ns) and int(count[2]) == 12 and int(count[4]) == 6
K = 1 << 256  # fixed-point scale; round partial sums in the safe direction
a6_up = sum(-((-int(count[n]) * K) // n ** 3) for n in ns)   # ceil
a12_lo = sum((int(count[n]) * K) // n ** 6 for n in ns)      # floor
u = F(R - 2)
pi_up = F(355, 113)
tail = 2 * pi_up * (u ** -3 / 3 + u ** -4 / 2 + u ** -5 / 5)
A6 = F(a6_up, K) + tail
A12 = F(a12_lo, K)
E = -A6 * A6 / (2 * A12)
import math

def dec(x, digits, up):
    # positive x, rounded so that the printed inequality stays true
    n = (math.ceil if up else math.floor)(x * 10 ** digits)
    return f"{n // 10 ** digits}.{n % 10 ** digits:0{digits}d}"

print(f"R = {R}: {sum(int(count[n]) for n in ns)} lattice points with 0 < |v|^2 <= {R2}")
print(f"A6 <= {dec(A6, 12, True)} (tail part {float(tail):.3e}), A12 >= {dec(A12, 12, False)}  (nearest distance sqrt 2)")
print(f"in nearest-distance units: A6 <= {dec(A6 * 8, 9, True)}, A12 >= {dec(A12 * 64, 9, False)}")
lo = math.floor(E * 10 ** 9)  # exact floor of the fraction
print(f"FCC energy per atom at its best scale >= -{-lo // 10 ** 9}.{-lo % 10 ** 9:09d} (rigorous)")
assert E > F(-8611, 1000)
