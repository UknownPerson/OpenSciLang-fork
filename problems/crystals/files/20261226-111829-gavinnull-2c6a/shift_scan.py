"""Float scan: HCP (c/a = gamma) scaled so that its minimal distance is d, every point shifted
radially outward by c.  E(d, c) = sum V(|x| + c).  Prints min_c E and the threshold d where
min_c E crosses 2 e_HCP."""
import numpy as np
from scipy.optimize import minimize_scalar, brentq

G2 = 1.632763305 ** 2
RMAX = 40.0


def hcp_norms(g2, rmax):
    n = int(1.2 * rmax) + 2
    i, j, k = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1), np.arange(-n, n + 1), indexing="ij")
    i, j, k = i.ravel(), j.ravel(), k.ravel()
    a = (i + j / 2) ** 2 + 0.75 * j ** 2 + g2 * k ** 2                       # A layer, z = k*gamma
    b = (i + j / 2 + 0.5) ** 2 + 0.75 * (j + 1 / 3) ** 2 + g2 * (k + 0.5) ** 2  # B layer
    s = np.concatenate([a, b])
    s = s[(s > 0) & (s <= rmax ** 2)]
    return np.sqrt(s)


V = lambda r: r ** -12 - 2 * r ** -6
dV = lambda r: 12 * (r ** -7 - r ** -13)

u = hcp_norms(G2, RMAX)
mind = min(1.0, np.sqrt(1 / 3 + G2 / 4))
u = u / mind                                   # unit minimal distance
dens = 1 / (np.sqrt(3) / 2 * np.sqrt(G2) / 2 * mind ** -3)   # points per volume at min dist 1


def E(d, c):
    r = d * u + c
    # tail beyond d*RMAX/mind (continuum, float only)
    R = d * RMAX / mind
    return np.sum(V(r)) - dens / d ** 3 * 4 * np.pi * 2 / (3 * R ** 3)


def best(d):
    res = minimize_scalar(lambda c: E(d, c), bounds=(0, 0.2), method="bounded",
                          options={"xatol": 1e-12})
    return res.fun, res.x


# optimal HCP scale (d0) and 2 e_HCP
res = minimize_scalar(lambda d: E(d, 0.0), bounds=(0.95, 0.99), method="bounded", options={"xatol": 1e-12})
d0, two_e = res.x, res.fun
print(f"HCP optimum: min distance d0 = {d0:.9f}, 2 e_HCP = {two_e:.9f} (e = {two_e/2:.9f})")
print(f"sum V'(|x|) at d0 = {np.sum(dV(d0*u)):.6f};  sum |x| V'(|x|) = {np.sum(d0*u*dV(d0*u)):.3e}")
for d in (0.9, 0.95, 0.97, d0, 0.975, 0.98, 0.985, 0.99, 1.0):
    f, c = best(d)
    print(f"d = {d:.6f}: E(d,0) = {E(d, 0):.6f}, min_c E = {f:.6f} at c = {c:.6f}, gain vs 2e_HCP = {f - two_e:+.6f}")
dstar = brentq(lambda d: best(d)[0] - two_e, d0, 1.0, xtol=1e-12)
print(f"radial shift of HCP beats 2 e_HCP for d < {dstar:.9f}, c = {best(dstar)[1]:.6f}")
