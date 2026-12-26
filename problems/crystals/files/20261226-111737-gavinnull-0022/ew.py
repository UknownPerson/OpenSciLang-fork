"""Vectorised Ewald sums for V(r) = r^-12 - 2 r^-6, energy per atom at the best scale.
Same formulas as problems/crystals/tools/crystal.py (sums), written with numpy for speed."""
import itertools, math
import numpy as np
from scipy.special import erfc

def gamma_upper_vec(a, y):
    # a in {-3/2, -9/2}; recurrence from Gamma(1/2, y) = sqrt(pi) erfc(sqrt y)
    g = math.sqrt(math.pi) * erfc(np.sqrt(y))
    b = 0.5
    while b > a:
        b -= 1
        g = (g - y ** b * np.exp(-y)) / b
    return g

class TooLarge(Exception):
    pass

def _grid(cell, radius, limit=400000):
    vol = abs(np.linalg.det(cell))
    n = [int(math.ceil(radius * np.linalg.norm(np.cross(cell[(i + 1) % 3], cell[(i + 2) % 3])) / vol)) + 1 for i in range(3)]
    if math.prod(2 * k + 1 for k in n) > limit:
        raise TooLarge  # guard for memory; callers treat this as an excluded configuration
    m = np.array(list(itertools.product(*(range(-k, k + 1) for k in n))), dtype=float)
    return m

def sums(cell, frac, cut=45.0):
    cell = np.asarray(cell, float)
    frac = np.asarray(frac, float)
    n = len(frac)
    vol = abs(np.linalg.det(cell))
    alpha = math.pi / vol ** (2 / 3)
    real = math.sqrt(cut / alpha)
    place = frac @ cell
    shifts = _grid(cell, real + 2 * np.max(np.linalg.norm(place, axis=1))) @ cell
    d = (place[:, None, None, :] - place[None, :, None, :] + shifts[None, None, :, :]).reshape(-1, 3)
    r2 = np.einsum('ij,ij->i', d, d)
    if np.any(r2[r2 > 0] < 1e-12) or np.sum(r2 < 1e-12) > n:
        return None
    r2 = r2[(r2 > 1e-12)]
    x = alpha * r2
    keep = x < cut
    r2, x = r2[keep], x[keep]
    e = np.exp(-x)
    p3 = 1 + x + x * x / 2
    p6 = p3 + x ** 3 / 6 + x ** 4 / 24 + x ** 5 / 120
    s3 = np.sum(e * p3 / r2 ** 3)
    s6 = np.sum(e * p6 / r2 ** 6)
    recip = 2 * math.pi * np.linalg.inv(cell).T
    top = math.sqrt(4 * alpha * cut)
    G = _grid(recip, top) @ recip
    g2 = np.einsum('ij,ij->i', G, G)
    y = g2 / (4 * alpha)
    sel = (y <= cut) & (g2 > 0)
    G, g2, y = G[sel], g2[sel], y[sel]
    ph = G @ place.T
    S2 = np.sum(np.cos(ph), axis=1) ** 2 + np.sum(np.sin(ph), axis=1) ** 2
    for k in (3, 6):
        w = (g2 / 4) ** (k - 1.5) * gamma_upper_vec(1.5 - k, y)
        tot = np.sum(w * S2) + alpha ** (k - 1.5) / (k - 1.5) * n * n
        val = math.pi ** 1.5 / vol * tot / math.factorial(k - 1) - n * alpha ** k / math.factorial(k)
        if k == 3:
            s3 += val
        else:
            s6 += val
    return s6 / (2 * n), s3 / (2 * n)

def best(cell, frac, cut=45.0):
    try:
        s = sums(cell, frac, cut)
    except TooLarge:
        return 1e9, None
    if s is None:
        return 1e9, None
    a12, a6 = s
    if a12 <= 0:
        return 1e9, None
    return -a6 * a6 / a12, (a12 / a6) ** (1 / 6)
