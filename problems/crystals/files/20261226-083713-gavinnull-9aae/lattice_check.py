"""Numerical sanity check (floating point, not a proof) of the far-atom bound
    sum_{|x|>R} V(|x|) >= -B(d,R),  B = (8/d^3)(2 a^-3 - a^-9/3),  a = R - d/2  (a^6 >= 11/5)
against lattice sums, V(r) = r^-12 - 2 r^-6.

Lattices:
  HCP relaxed (c/a = 1.632763305) and FCC, each at its optimal scale;
  FCC scaled to nearest-neighbour distance exactly 0.684 (densest packing with spacing 0.684,
    so its tail shows how much any bound that uses only d = 0.684 could still gain);
  negative control: FCC at spacing 0.50 tested against B(0.684, R) (spacing assumption false).
Direct sum over |x| <= RC (lattice units, nearest neighbour ~1) plus the continuum estimate
-2 * density * 4 pi / (3 RC^3) for the rest.

Usage: python lattice_check.py      (numpy; about 10 s)
"""
import itertools
import numpy as np

RC = 40.0
CA = 1.632763305


def fcc(n):
    r = np.arange(-n, n + 1)
    p = np.array([v for v in itertools.product(r, r, r) if sum(v) % 2 == 0], float)
    return p / np.sqrt(2.0), np.sqrt(2.0)          # nn distance 1, density sqrt(2)


def hcp(n, ca):
    a1, a2, c = np.array([1.0, 0, 0]), np.array([0.5, np.sqrt(3) / 2, 0]), np.array([0, 0, ca])
    r = np.arange(-n, n + 1)
    g = np.array([i * a1 + j * a2 + k * c for i, j, k in itertools.product(r, r, r)])
    p = np.vstack([g, g + (a1 + a2) / 3 + c / 2])
    return p, 2 / (np.sqrt(3) / 2 * ca)             # two atoms per cell of volume (sqrt3/2) ca


def B(d, R):
    """(24/d^3) int_a^inf theta(w) w^2 dw, same formula as tail_bound.py (floats here)."""
    a, rho = R - d / 2, (11 / 5) ** (1 / 6)
    if a >= rho:
        return 8 / d ** 3 * (2 * a ** -3 - a ** -9 / 3)
    A = 360 / 121 * rho
    inner = A * (rho ** 2 - a ** 2) / 2 - 25 / 33 * (rho ** 3 - a ** 3)
    return 24 / d ** 3 * (inner + 2 / (3 * rho ** 3) - 1 / (9 * rho ** 9))


def radii(p):
    r = np.sqrt(np.einsum("ij,ij->i", p, p))
    return r[(r > 1e-9) & (r <= RC)]


def tail(r, rho, s, R):
    """sum_{s r > R} V(s r) for a lattice with unit-scale radii r and density rho, scaled by s."""
    x = s * r[s * r > R]
    return np.sum(x ** -12 - 2 * x ** -6) - 2 * (rho / s ** 3) * 4 * np.pi / (3 * (RC * s) ** 3)


def main():
    Rs = (1.5, 2, 3, 4, 6, 10)
    # index ranges cover |x| <= RC: FCC needs |i| <= RC sqrt2 < 57, HCP needs |i|,|j| <= RC/sin60 + 1 < 48
    data = {"FCC": fcc(60), f"HCP c/a={CA}": hcp(48, CA)}
    rad = {}
    for name, (p, rho) in data.items():
        r = radii(p)
        rad[name] = (r, rho)
        C6 = np.sum(r ** -6) + 4 * np.pi * rho / (3 * RC ** 3)
        C12 = np.sum(r ** -12)
        s = (C12 / C6) ** (1 / 6)
        print(f"{name}: optimal scale s = {s:.6f}, nn distance = {s * r.min():.6f}, "
              f"E/atom = {-C6 ** 2 / (2 * C12):.9f}")
        dn = s * r.min()
        for R in Rs:
            t = tail(r, rho, s, R)
            print(f"   R={R:<4} tail = {t:+.6f}   -B(d=nn)={-B(dn, R):+.6f} ok={t >= -B(dn, R)}"
                  f"   -B(0.684)={-B(0.684, R):+.6f} ok={t >= -B(0.684, R)}"
                  f"   tail/B(nn) = {t / -B(dn, R):.3f}")
    r, rho = rad["FCC"]
    for dd, label in ((0.684, "FCC at spacing 0.684 (spacing assumption holds)"),
                      (0.50, "NEGATIVE CONTROL: FCC at spacing 0.50 vs B(0.684)")):
        print(label)
        for R in Rs:
            t = tail(r, rho, dd, R)
            print(f"   R={R:<4} tail = {t:+.6f}   -B(0.684) = {-B(0.684, R):+.6f}  "
                  f"bound holds: {t >= -B(0.684, R)}   tail/B = {t / -B(0.684, R):.3f}")
    print("large-R limits: tail/B(d=nn) -> pi/sqrt(18) =", round(np.pi / np.sqrt(18), 4),
          "; HCP tail/B(0.684) -> (pi/sqrt18) (0.684/nn)^3")


if __name__ == "__main__":
    main()
