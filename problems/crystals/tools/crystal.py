#!/usr/bin/env python3
"""Lennard-Jones crystals: energy of a periodic arrangement, and exact check of a lower bound.
计算周期排列的能量，精确检查能量下界。只使用 Python 标准库，支持 3.9 及以上版本。

The potential is V(r) = r^-12 - 2 r^-6. Every pair is counted once.

  crystal.py energy hcp            energy per atom at the best scale (floating point)
  crystal.py energy FILE           the same for an arrangement of your own
  crystal.py upper FILE            rigorous upper bound on the energy per atom, at the scale in the file
  crystal.py bound FILE            exact check of a lower bound obtained by linear programming

Format of an arrangement. Numbers may be decimals or fractions in quotes. atoms are fractional coordinates.
  {"cell": [["1", "0", "0"], ["0", "1", "0"], ["0", "0", "1"]], "atoms": [["0", "0", "0"], ["1/2", "1/2", "1/2"]]}

Format of a lower bound: {"s": "11/10", "p": ["...", ...]}, where p lists the coefficients of a polynomial, lowest first.
  With W(k) = exp(-k) k^2 p(k) and H(r) = (1/r) * integral of k sin(rk) W(k) over k > 0, the program checks
  (A) p(k) >= 0 for k >= 0 and (B) H(r) <= V(s r) for r > 0. Then the energy of N points is at least -H(0)/2 * N.
"""
import argparse, itertools, json, math, sys
from fractions import Fraction as F
from pathlib import Path

BUILT_IN = ("hcp", "hcp-ideal", "fcc", "bcc", "sc")


# ---------- energy of a periodic arrangement ----------

def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def built_in(name, ratio=None):
    """Return (cell, atoms). ratio is c/a of the hexagonal close-packed arrangement."""
    if name.startswith("hcp"):
        c = ratio or math.sqrt(8 / 3)
        return [[1, 0, 0], [0.5, math.sqrt(3) / 2, 0], [0, 0, c]], [[0, 0, 0], [1 / 3, 1 / 3, 0.5]]
    cell = {"fcc": [[0, 1, 1], [1, 0, 1], [1, 1, 0]], "bcc": [[-1, 1, 1], [1, -1, 1], [1, 1, -1]], "sc": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}[name]
    return [[float(x) for x in v] for v in cell], [[0, 0, 0]]


def gamma_upper(a, y):
    """Incomplete gamma function for a = -3/2 or -9/2 and y > 0."""
    if y < 1:
        b, g = 0.5, math.sqrt(math.pi) * math.erfc(math.sqrt(y))
        while b > a:
            b -= 1
            g = (g - y ** b * math.exp(-y)) / b
        return g
    b = y + 1 - a  # continued fraction
    c, d = 1e300, 1 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = 1 / (an * d + b)
        c = b + an / c
        h *= d * c
        if abs(d * c - 1) < 1e-16:
            break
    return math.exp(-y) * y ** a * h


def points(cell, radius):
    """Integer coordinates of all lattice vectors that can be within radius of a point of the unit cell."""
    vol = abs(dot(cell[0], cross(cell[1], cell[2])))
    reach = [int(math.ceil(radius * math.sqrt(dot(n, n)) / vol)) + 1 for n in (cross(cell[1], cell[2]), cross(cell[2], cell[0]), cross(cell[0], cell[1]))]
    return itertools.product(*(range(-n, n + 1) for n in reach))


def sums(cell, atoms):
    """Return (A12, A6), where the energy per atom at scale t is A12 / t^12 - 2 A6 / t^6. Ewald summation."""
    vol = abs(dot(cell[0], cross(cell[1], cell[2])))
    alpha = math.pi / vol ** (2 / 3)
    real = math.sqrt(45 / alpha)
    recip = [[2 * math.pi * x / vol for x in cross(cell[(i + 1) % 3], cell[(i + 2) % 3])] for i in range(3)]
    out, n = {6: 0.0, 3: 0.0}, len(atoms)
    place = [[sum(f[i] * cell[i][k] for i in range(3)) for k in range(3)] for f in atoms]
    shifts = [[sum(m[i] * cell[i][k] for i in range(3)) for k in range(3)] for m in points(cell, real)]
    for p, q in itertools.product(place, place):
        for v in shifts:
            r2 = sum((v[k] + p[k] - q[k]) ** 2 for k in range(3))
            x = alpha * r2
            if 1e-18 < r2 and x < 45:
                e, term, total = math.exp(-x), 1.0, 0.0
                for j in range(6):
                    total += term
                    term *= x / (j + 1)
                    if j == 2:
                        out[3] += e * total / r2 ** 3
                out[6] += e * total / r2 ** 6
            elif r2 <= 1e-18 and p is not q:
                raise SystemExit("two atoms are at the same position")
    top = math.sqrt(4 * alpha * 45)
    for m in points(recip, top):
        g = [sum(m[i] * recip[i][k] for i in range(3)) for k in range(3)]
        g2 = dot(g, g)
        y = g2 / (4 * alpha)
        if y > 45:
            continue
        s2 = sum(math.cos(dot(g, p)) for p in place) ** 2 + sum(math.sin(dot(g, p)) for p in place) ** 2
        for k in (3, 6):
            w = alpha ** (k - 1.5) / (k - 1.5) if g2 == 0 else (g2 / 4) ** (k - 1.5) * gamma_upper(1.5 - k, y)
            out[k] += math.pi ** 1.5 / vol * w * s2 / math.factorial(k - 1)
    for k in (3, 6):
        out[k] -= n * alpha ** k / math.factorial(k)
    return out[6] / (2 * n), out[3] / (2 * n)


def best(cell, atoms):
    """Return (lowest energy per atom over all scales, scale)."""
    a12, a6 = sums(cell, atoms)
    return -a6 * a6 / a12, (a12 / a6) ** (1 / 6)


def relaxed_hcp():
    lo, hi, g = 1.62, 1.64, (math.sqrt(5) - 1) / 2
    while hi - lo > 1e-7:
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if best(*built_in("hcp", a))[0] < best(*built_in("hcp", b))[0]:
            hi = b
        else:
            lo = a
    return (lo + hi) / 2


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cell = [[F(str(x)) for x in v] for v in data["cell"]]
    atoms = [[F(str(x)) for x in v] for v in data["atoms"]]
    if [len(v) for v in cell] != [3, 3, 3] or not atoms or any(len(a) != 3 for a in atoms) or dot(cell[0], cross(cell[1], cell[2])) == 0:
        raise SystemExit("cell needs three independent vectors, and atoms at least one position")
    return cell, atoms


def upper(cell, atoms, radius):
    """Rigorous upper bound. Beyond r = 1 every pair lowers the energy, so leaving out distant pairs can only raise the result.
    Distances are exact integers over a common denominator, and every term is rounded upwards."""
    place = [[sum(f[i] * cell[i][k] for i in range(3)) for k in range(3)] for f in atoms]
    den = math.lcm(*(x.denominator for v in cell + place for x in v))
    ic, ip = ([[int(x * den) for x in v] for v in w] for w in (cell, place))
    d6, one, far, total = den ** 6, 1 << 100, (radius * den) ** 2, 0
    shifts = [[sum(m[i] * ic[i][k] for i in range(3)) for k in range(3)] for m in points([[float(x) for x in v] for v in cell], radius + 2 * max(math.sqrt(float(dot(p, p))) for p in place))]
    for p, q in itertools.product(range(len(ip)), repeat=2):
        d = [ip[p][k] - ip[q][k] for k in range(3)]
        for v in shifts:
            r2 = (v[0] + d[0]) ** 2 + (v[1] + d[1]) ** 2 + (v[2] + d[2]) ** 2
            if r2 == 0:
                if p != q:
                    raise SystemExit("two atoms are at the same position")
                continue
            if r2 <= far or r2 <= den * den:
                r6 = r2 ** 3
                total += -((one * d6 * (2 * r6 - d6)) // (r6 * r6))
    return F(total, 2 * len(ip) * one)


# ---------- exact check of a lower bound ----------

def add(a, b):
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(max(len(a), len(b)))]


def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def power(a, n):
    out = [1]
    for _ in range(n):
        out = mul(out, a)
    return out


def value(a, x):
    out = 0
    for c in reversed(a):
        out = out * x + c
    return out


def moved(a, lo, hi):
    """Coefficients in u after x = (lo + hi u) / (1 + u), or x = lo + u when hi is None. All >= 0 proves a >= 0 there."""
    num, den = ([lo, 1], [1]) if hi is None else ([lo, hi], [1, 1])
    out, scale = [0], [1]
    for c in reversed(a):
        out = add(mul(out, num), [c * x for x in scale])
        scale = mul(scale, den)
    return out


def non_negative(a):
    """Return the number of intervals that prove a(x) >= 0 for all x >= 0, or raise ValueError."""
    den = math.lcm(*(F(x).denominator for x in a))
    a = [int(x * den) for x in a]
    end = F(1)
    while min(moved(a, end, None)) < 0:
        end *= 2
        if end > 10 ** 7:
            raise ValueError("not proved for large values")
    todo, done = [(F(0), end, 0)], 1
    while todo:
        lo, hi, depth = todo.pop()
        mid = (lo + hi) / 2
        for x in (lo, mid, hi):
            if value(a, x) < 0:
                raise ValueError(f"negative at {float(x):.6g}")
        if min(moved(a, lo, hi)) >= 0:
            done += 1
        elif depth > 40:
            raise ValueError(f"not decided near {float(mid):.6g}")
        else:
            todo += [(lo, mid, depth + 1), (mid, hi, depth + 1)]
    return done


def bound(s, p):
    """Check (A) and (B) with exact fractions and return the proved lower bound per atom."""
    if s <= 0 or not p:
        raise ValueError("s must be positive and p must not be empty")
    try:
        a = non_negative(p)
    except ValueError as e:
        raise ValueError(f"condition (A) fails: p(k) is {e}")
    # The integral of k^m exp(-k) sin(rk) is m! r S(r^2) / (1 + r^2)^(m+1), where r S(r^2) is the imaginary part of (1 + ir)^(m+1).
    top, y1 = len(p) + 3, [1, 1]
    total = [0]
    for n, c in enumerate(p):
        m = n + 4
        odd = [(-1) ** j * math.comb(m, 2 * j + 1) for j in range((m + 1) // 2)]
        total = add(total, [c * math.factorial(n + 3) * x for x in mul(odd, power(y1, top - m))])
    left = mul([1, 0, 0, -2 * s ** 6], power(y1, top))
    try:
        b = non_negative(add(left, [-(s ** 12) * x for x in [0] * 6 + total]))
    except ValueError as e:
        raise ValueError(f"condition (B) fails: V(s r) - H(r), as a function of r^2, is {e}")
    return -sum(c * math.factorial(n + 4) for n, c in enumerate(p)) / 2, a, b


def decimal(x, up=False, digits=9):
    """Decimal text, rounded so that the printed bound is still valid: downwards, or upwards if up is set."""
    n = (math.ceil if up else math.floor)(x * 10 ** digits)
    return f"{'-' if n < 0 else ''}{abs(n) // 10 ** digits}.{abs(n) % 10 ** digits:0{digits}d}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("energy").add_argument("what", help=f"{', '.join(BUILT_IN)} or a file")
    up = sub.add_parser("upper")
    up.add_argument("file")
    up.add_argument("--radius", type=int, default=20, help="leave out pairs farther apart than this")
    sub.add_parser("bound").add_argument("file")
    a = ap.parse_args()
    if a.do == "energy":
        if a.what in BUILT_IN:
            ratio = relaxed_hcp() if a.what == "hcp" else None
            cell, atoms = built_in(a.what, ratio)
            if ratio:
                print(f"c/a = {ratio:.6f} (ideal: {math.sqrt(8 / 3):.6f})")
        else:
            cell, atoms = ([[float(x) for x in v] for v in w] for w in load(a.what))
        e, t = best(cell, atoms)
        print(f"energy per atom = {e:.9f} at scale {t:.9f} (floating point, not a proof)")
    elif a.do == "upper":
        e = upper(*load(a.file), a.radius)
        print(f"energy per atom <= {decimal(e, up=True)} (rigorous)")
    else:
        data = json.loads(Path(a.file).read_text(encoding="utf-8"))
        try:
            e, m, n = bound(F(str(data["s"])), [F(str(x)) for x in data["p"]])
        except ValueError as err:
            raise SystemExit(f"NOT VALID: {err}")
        print(f"(A) proved on {m} intervals, (B) proved on {n} intervals\nVALID: energy per atom >= {decimal(e)} for any number of points")


if __name__ == "__main__":
    main()
