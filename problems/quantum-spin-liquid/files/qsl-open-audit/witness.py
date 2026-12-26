"""Integer variational witnesses for 2484 wrong bond lists. dainuofei, CC BY 4.0.
Run: python3 witness.py [path to bonds_4x4.csv]. Python >=3.10, standard library.
Only decimal input means and exact integers / fractions enter the comparisons.
"""

import csv
import sys
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "qsl-ed-2x2-4x4-open" / "bonds_4x4.csv"
SITES = range(16)


def distance(p):
    i, j = p
    return (i % 4 - j % 4) ** 2 + (i // 4 - j // 4) ** 2


PAIRS = [p for p in combinations(SITES, 2) if distance(p) in (1, 2)]
TYPES = [distance(p) for p in PAIRS]


def published(path):
    values = {a: {} for a in (0, 10, 11)}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            group = values[20 * Q(row["g"])]
            p = tuple(sorted((int(row["i"]), int(row["j"]))))
            if p in group or p not in PAIRS:
                raise ValueError(f"bad key {p}")
            group[p] = Q(row["SiSj"])
    if any(set(v) != set(PAIRS) for v in values.values()):
        raise ValueError("incomplete input")
    return {k: [v[p] for p in PAIRS] for k, v in values.items()}


def swaps():
    """Nontrivial 2-cycles of each site swap on the eight-up basis."""
    basis = {frozenset(s): n for n, s in enumerate(combinations(SITES, 8))}
    maps = [
        [
            (n, basis[s.symmetric_difference((i, j))])
            for s, n in basis.items()
            if i in s and j not in s
        ]
        for i, j in PAIRS
    ]
    if len(basis) != 12870 or any(len(m) != 3432 for m in maps):
        raise ValueError("basis")
    initial = [0] * len(basis)
    for k in (0, 1):
        initial[basis[frozenset(i for i in SITES if (i // 4 + i % 4) % 2 == k)]] = 1
    return initial, maps


def apply(v, maps, a):
    """B(a) = sum_b a_b (I-P_b) >= 0, a_b = 20 J_b."""
    w = [0] * len(v)
    for coeff, pairs in zip(a, maps):
        if coeff:
            for i, j in pairs:
                z = coeff * (v[i] - v[j])
                w[i] += z
                w[j] -= z
    return w


def trial(initial, maps, a, degree=56, bits=44, t=300):
    """Scaled Chebyshev filter. No convergence claim is needed for a witness."""
    prev = initial
    v = [x - t * y for x, y in zip(apply(prev, maps, a), prev)]
    for _ in range(2, degree + 1):
        w = apply(v, maps, a)
        v, prev = [2 * (x - t * y) - t * t * z for x, y, z in zip(w, v, prev)], v
    # Keep small integers for faster dot products. All bounds use this final v.
    shift = max(0, max(map(abs, v)).bit_length() - bits)
    return [x >> shift for x in v]


def dot(v, w):
    return sum(x * y for x, y in zip(v, w))


def errors(a):
    """Sparse changes in units of 1/20. A redirect preserves each type count."""
    for i, x in enumerate(a):
        if x:
            yield "omit", [(i, -x)]
            yield "repeat", [(i, x)]
            for j, kind in enumerate(TYPES):
                if TYPES[i] == kind and j != i:
                    yield "redirect", [(i, -x), (j, x)]


def certify(initial, maps, k, c):
    a = [20 if r == 1 else k for r in TYPES]
    v = trial(initial, maps, a)
    w = apply(v, maps, a)
    u, x, y = sum(a), dot(v, w), dot(w, w)
    tab = dot(c, a)
    effects, xv, xw = [], [], []
    for pairs in maps:
        r = [0] * len(v)
        for i, j in pairs:
            r[i], r[j] = v[i] - v[j], v[j] - v[i]
        effects.append(r)
        xv.append(dot(v, r))
        xw.append(dot(w, r))
    cross = {
        (i, j): dot(effects[i], effects[j])
        for i in range(len(a))
        for j in range(i, len(a))
        if TYPES[i] == TYPES[j]
    }

    def lower(changes, direct=False):
        # B'=B+sum d_i(I-P_i); update <v,B'v> and ||B'v||^2 exactly.
        U = u + sum(d for i, d in changes)
        X = x + sum(d * xv[i] for i, d in changes)
        Y = y + 2 * sum(d * xw[i] for i, d in changes)
        Y += sum(d * e * cross[min(i, j), max(i, j)] for i, d in changes for j, e in changes)
        if X <= 0 or U <= 0 or any(a[i] + d < 0 for i, d in changes):
            raise ValueError("invalid witness")
        T = tab + sum(d * c[i] for i, d in changes)
        if direct:
            changed = a.copy()
            for i, d in changes:
                changed[i] += d
            z = apply(v, maps, changed)
            if (sum(changed), dot(c, changed), dot(v, z), dot(z, z)) != (U, T, X, Y):
                raise ValueError("direct reassembly")
        # 80 H' = U I - 2 B'.  lambda_max(B') >= Y/X.
        # If a ground state reproduces c with max error eps, 4(T-U eps) <= 80 E0'.
        return (4 * T - U + Q(2 * Y, X)) / (4 * U)

    base = lower([])
    if base > Q(1, 10**8):
        raise ValueError("unperturbed positive control")
    print(f"20g={k:2}, unperturbed signed test = {float(base):.3e}")
    groups = {name: [] for name in ("omit", "repeat", "redirect")}
    for kind, changes in errors(a):
        bound = lower(changes)
        ids = [PAIRS[i] for i, _ in changes]
        if bound <= Q(1, 10**8):
            raise ValueError(f"inconclusive {kind} {ids}")
        groups[kind].append((bound, ids, changes))
    for kind, rows in groups.items():
        bound, ids, changes = min(rows)
        if lower(changes, direct=True) != bound or bound <= Q("0.000017055"):
            raise ValueError("minimum")
        digits = bound.numerator * 10**12 // bound.denominator
        print(f"  {kind:8} {len(rows):3} min >= 0.{digits:012d} at {ids}")
    return sum(map(len, groups.values()))


def main(path):
    initial, maps = swaps()
    total = sum(certify(initial, maps, k, c) for k, c in published(path).items())
    if total != 2484:
        raise ValueError("case count")
    print(f"Excluded {total} alternative Hamiltonians at tolerance 1e-8.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else CSV)
