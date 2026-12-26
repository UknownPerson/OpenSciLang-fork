"""Relaxed 9R (Sm-type, stacking ABABCBCAC, 3 atoms per primitive cell) under V(r) = r^-12 - 2 r^-6.
By the R-3m symmetry the in-plane sites stay at A, B, C; free shape parameters are the layer step H and the
shift d of the two h-type layers (c-layer at height 0, h-layers at H + d and 2H - d), in-plane spacing 1.
Writes 9r.json (rational coordinates, scaled to the best scale) for crystal.py upper.
Usage: python r9.py"""
import json, math
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.optimize import minimize
from ew import best, sums

S3 = math.sqrt(3)

def struct(H, d):
    a1 = np.array([1.0, 0, 0]); a2 = np.array([0.5, S3 / 2, 0])
    sh = (a1 + a2) / 3
    cell = np.array([a1, a2, sh + [0, 0, 3 * H]])
    pos = np.array([[0, 0, 0], [sh[0], sh[1], H + d], [0, 0, 2 * H - d]])
    return cell, pos @ np.linalg.inv(cell)

def f(p):
    return best(*struct(*p))[0]

h0 = math.sqrt(2 / 3)
print("ideal 9R:", f([h0, 0.0]))
r = minimize(f, [h0, 0.0], method='Nelder-Mead', options={'xatol': 1e-12, 'fatol': 1e-15, 'maxiter': 5000})
H, d = r.x
e, t = best(*struct(H, d))
print(f"relaxed 9R: H = {H:.9f}, d = {d:.3e}, energy per atom = {e:.10f} at scale {t:.9f} (floating point)")
print(f"gaps c-h = {H + d:.9f}, h-h = {H - 2 * d:.9f}; c/a of the 9-layer hexagonal cell = {9 * H:.6f}, ideal {9 * h0:.6f}")
# rational version at the best scale: Cartesian cell, fractional atoms exact
q = lambda x: F(round(x * 10 ** 12), 10 ** 12)
T, Hq, dq = q(t), q(H), q(d)
s3 = q(S3)  # the in-plane cell need not be exactly hexagonal for an upper bound; any explicit arrangement will do
cell = [[T, 0, 0], [T / 2, T * s3 / 2, 0], [T / 2, T * s3 / 6, 3 * Hq * T]]
# Cartesian atom positions (0,0,0), (T/2, T s3/6, (H+d) T), (0,0,(2H-d) T); fractional = solve against cell
# atom 2 = cell[2] * (H+d)/(3H) + in-plane remainder; do it exactly
def frac_of(p):
    z = p[2] / cell[2][2]
    rx, ry = p[0] - z * cell[2][0], p[1] - z * cell[2][1]
    y = ry / cell[1][1]
    x = (rx - y * cell[1][0]) / cell[0][0]
    return [x, y, z]
atoms = [[0, 0, 0], frac_of([T / 2, T * s3 / 6, (Hq + dq) * T]), frac_of([0, 0, (2 * Hq - dq) * T])]
json.dump({"cell": [[str(x) for x in v] for v in cell], "atoms": [[str(x) for x in v] for v in atoms]}, open(Path(__file__).with_name("9r.json"), "w"), indent=1)
fl = [[float(x) for x in v] for v in cell]
a12, a6 = sums(np.array(fl), np.array([[float(x) for x in a] for a in atoms]))
print(f"rational file 9r.json, energy per atom at the scale written in the file = {a12 - 2 * a6:.10f} (floating point)")
