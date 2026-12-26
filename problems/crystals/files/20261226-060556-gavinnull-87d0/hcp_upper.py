"""Direct truncated lattice sum for the periodic arrangement in crystal-baseline/hcp.json.

Energy per atom e = (1/(2*nb)) sum_{a in basis} sum_{y != a, y in arrangement} V(|y - a|).
For |y - a| > R >= 1 every term V < 0, so the truncated sum e_R (pairs with distance <= R)
satisfies e <= e_R.
Cartesian coordinates are exact rationals; L is the lcm of their denominators, so all
scaled coordinates and squared distances s are exact integers. Each term
V = (L^12 - 2 L^6 s^3) / s^6 is rounded UP to an integer multiple of 2^-K with exact integer
division, so the sum is an exact upper bound of e_R; it is printed rounded up as well.
Usage: python hcp_upper.py hcp.json [R]
"""
import json, sys, math
from fractions import Fraction as Fr

data = json.load(open(sys.argv[1]))
R = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr(40)
cell = [[Fr(x) for x in row] for row in data["cell"]]
atoms = [[Fr(x) for x in a] for a in data["atoms"]]
def cart_fr(f):
    return [sum(f[i] * cell[i][j] for i in range(3)) for j in range(3)]
cart_all = [cart_fr([1 if i == j else 0 for j in range(3)]) for i in range(3)] + [cart_fr(a) for a in atoms]
L = 1
for v in [x for c in cart_all for x in c]:
    L = L * v.denominator // math.gcd(L, v.denominator)
def scaled(c):  # integer Cartesian coordinates, scaled by L (exact: asserted)
    out = [x * L for x in c]
    assert all(x.denominator == 1 for x in out)
    return [int(x) for x in out]
C = [scaled(c) for c in cart_all[:3]]
B = [scaled(c) for c in cart_all[3:]]
K = 80
L6, L12 = L**6, L**12
R2 = R * R * L * L
# bounding range of lattice indices: |n_i| <= R / (distance between opposite cell faces) + 1
vol = abs(sum(cell[0][i] * (cell[1][(i+1) % 3] * cell[2][(i+2) % 3] - cell[1][(i+2) % 3] * cell[2][(i+1) % 3]) for i in range(3)))
def cross(u, v):
    return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
nmax = []
for i in range(3):
    cr = cross(cell[(i+1) % 3], cell[(i+2) % 3])
    h = vol / Fr(math.isqrt(int(sum(x*x for x in cr) * 10**36)) + 1, 10**18)  # under-estimates h -> safe
    nmax.append(int(R / h * Fr(101, 100)) + 2)
total = 0   # sum of ceil(V * 2^K), exact integer
count = 0
dmin2 = None
for a in B:
    for b in B:
        d0 = [b[j] - a[j] for j in range(3)]
        for n0 in range(-nmax[0], nmax[0] + 1):
            for n1 in range(-nmax[1], nmax[1] + 1):
                x0 = [d0[j] + n0 * C[0][j] + n1 * C[1][j] for j in range(3)]
                for n2 in range(-nmax[2], nmax[2] + 1):
                    x = [x0[j] + n2 * C[2][j] for j in range(3)]
                    s = x[0]*x[0] + x[1]*x[1] + x[2]*x[2]
                    if s == 0 or s > R2:
                        continue
                    if dmin2 is None or s < dmin2:
                        dmin2 = s
                    s3 = s * s * s
                    total += -((-(L12 - 2 * L6 * s3) << K) // (s3 * s3))   # ceil(V * 2^K)
                    count += 1
eR_up = Fr(total, (1 << K) * 2 * len(B))          # exact rational, >= e_R >= e
eR_up9 = -((-eR_up * 10**9).__floor__())          # ceil to 9 decimals
rho = len(B) / vol
tail = -4 * math.pi * float(rho) / (3 * float(R)**3)   # continuum estimate of the dropped -2 r^-6 tail
print(f"R = {float(R)}, L = {L}, nmax = {nmax}, pairs counted = {count}, min distance = {math.sqrt(dmin2) / L:.9f}")
print(f"density = {float(rho):.9f}, truncated energy per atom e_R <= {eR_up9 / 10**9:.9f}"
      f"  (rigorous upper bound: e <= e_R <= {eR_up9}e-9; rounding slack <= {count / 2**K / (2 * len(B)):.1e})")
print(f"continuum tail estimate {tail:.3e}; e_R + tail = {float(eR_up) + tail:.9f}  (estimate only)")
