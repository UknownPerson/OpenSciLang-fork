"""Post-comparison check of ground-state errors. dainuofei, CC BY 4.0.
Run python3 enclose.py [independent.json]. Needs NumPy, SciPy and local witness.py, stability.py.
Integer Gram test adapted in concept from UknownPerson, j1j2-edge-crossing,
bounds.md section 2. No third-party research files are imported or executed.
"""

import csv
import json
import re
import sys
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

import numpy as np
import scipy.linalg as la
import stability
from scipy import sparse as sp
from witness import CSV, PAIRS, SITES, TYPES, apply, dot, published, swaps, trial

SCALE = 1310720
UNIT = 4096


def require(ok, what):
    if not ok:
        raise ValueError(what)


def blocks():
    """Resolve flip, both axis mirrors and, for equal signs, the diagonal mirror."""
    basis = {frozenset(s): i for i, s in enumerate(combinations(SITES, 8))}
    space = frozenset(SITES)

    def perm(f):
        return np.array([basis[frozenset(f(i % 4, i // 4) for i in s)] for s in basis])

    flip = np.array([basis[space - s] for s in basis])
    mx = perm(lambda x, y: 3 - x + 4 * y)
    my = perm(lambda x, y: x + 4 * (3 - y))
    md = perm(lambda x, y: y + 4 * x)
    ident = np.arange(len(basis))
    result = []
    for f, x, y in product((1, -1), repeat=3):
        for d in (1, -1) if x == y else (0,):
            # Each step keeps one eigenspace of an involution on the
            # preceding subspace. md preserves the subspace when x=y.
            orbits = [(ident, 1)]
            for p, s in [(flip, f), (mx, x), (my, y), (md, d)]:
                if s:
                    orbits += [(p[z], a * s) for z, a in orbits]
            used = set()
            rows, cols, vals = [], [], []
            n = 0
            for i in range(len(basis)):
                if i in used:
                    continue
                signed = {(int(z[i]), a) for z, a in orbits}
                sites = {j for j, a in signed}
                used.update(sites)
                if len(signed) != len(sites):
                    continue
                for j, a in sorted(signed):
                    rows.append(j)
                    cols.append(n)
                    vals.append(a)
                n += 1
            r = sp.csc_matrix((vals, (rows, cols)), shape=(len(basis), n), dtype=np.int64)
            result.append(((f, x, y, d), r))
    full = sp.hstack([r for _, r in result], format="csc")
    gram = full.T @ full
    require(
        full.shape == (12870, 12870)
        and gram.nnz == 12870
        and min(gram.diagonal()) >= 1
        and max(gram.diagonal()) <= 16,
        "orthogonal basis",
    )
    return result


def ham80(maps, a):
    n = 12870
    A = sum(a) * sp.eye(n, format="csr", dtype=np.int64)
    for cycles, k in zip(maps, a):
        if not k:
            continue
        x, y = np.array(cycles).T
        i = np.r_[x, y]
        j = np.r_[y, x]
        # For a mixed pair the correction to U I is +2a on the
        # exchanged configuration and -2a on the original configuration.
        off = np.full(len(i), 2 * k, dtype=np.int64)
        A += sp.csr_matrix((np.r_[off, -off], (np.r_[i, i], np.r_[j, i])), shape=(n, n))
    return A


def check_hamiltonian(h, a):
    """Independent bit indexing and incidence Gram matrix for all 12870 columns."""
    states = {sum(1 << i for i in s): j for j, s in enumerate(combinations(SITES, 8))}
    n = len(states)
    identity = sp.eye(n, format="csr", dtype=np.int64)
    target = sum(a) * identity
    for (i, j), k in zip(PAIRS, a, strict=True):
        if not k:
            continue
        mask = (1 << i) | (1 << j)
        ends = [(index, states[z ^ mask]) for z, index in states.items() if (z & mask) == 1 << i]
        require(len(ends) == 3432, "swap incidence")
        columns = np.array(ends).ravel()
        rows = np.repeat(np.arange(len(ends)), 2)
        values = np.tile(np.array([1, -1], dtype=np.int64), len(ends))
        D = sp.csr_matrix((values, (rows, columns)), shape=(len(ends), n))
        target -= 2 * k * (D.T @ D)
    row_sum = h @ np.ones(n, dtype=np.int64)
    require((h - target).nnz == 0 and np.all(row_sum == sum(a)), "80H signs or entries")
    # A positive diagonal in place of the negative update has different row sums.
    flipped = h + 2 * sp.diags(sum(a) - h.diagonal(), format="csr", dtype=np.int64)
    require(
        (flipped - target).nnz > 0 and np.all(flipped.sum(axis=1).A1 > sum(a)), "wrong-sign control"
    )


def positive_test(P):
    """Certify P > 0 by exact strict diagonal dominance of P-LL^T."""
    n = len(P)
    require(n < 1700 and np.max(abs(P)) < 10**15 and P.dtype == np.int64, "P")
    approx = P.astype(float)
    approx[np.diag_indices(n)] -= SCALE**2 * 0.05
    L = la.cholesky(approx, lower=True, overwrite_a=True, check_finite=False)
    require(np.isfinite(L).all() and np.max(abs(L)) < 4 * 10**7 - 1, "triangular bound")
    L = np.rint(L).astype(np.int64)
    require(not np.triu(L, 1).any(), "triangular")
    # <1700 products bounded by (4e7)^2; subtraction stays below 2^63.
    # Compute one strip at a time; later columns of these rows vanish.
    margin = 10**18
    for start in range(0, n, 96):
        end = min(start + 96, n)
        diff = P[start:end] - np.einsum(
            "ik,jk->ij", L[start:end, :end], L[:, :end], optimize=False, dtype=np.int64
        )
        require(np.max(abs(diff)) < 10**13, "row bound")
        diag = diff[np.arange(end - start), np.arange(start, end)]
        margin = min(margin, int(min(2 * diag - abs(diff).sum(axis=1))))
    require(margin > 0, "positive certificate")
    return margin


def count(basis, maps, a, v, cut):
    """At most one eigenvalue below cut in M=0, by a single rank-one update."""
    n = len(v)
    h = ham80(maps, a)
    check_hamiltonian(h, a)
    require((h - h.T).nnz == 0 and (80 * cut).denominator == 1, "integer H")
    shifted = h - int(80 * cut) * sp.eye(n, format="csr", dtype=np.int64)
    unit = np.array(v, dtype=float)
    unit /= la.norm(unit)
    margins = []
    for key, r in basis:
        ar = shifted @ r
        p = (r.T @ ar).tocsr()
        sizes = (r.T @ r).diagonal()
        # Check invariance without trusting the geometric identification.
        reduced = p.copy()
        reduced.data //= np.repeat(sizes, np.diff(p.indptr))
        require((ar - r @ reduced).nnz == 0 and (p - p.T).nnz == 0, "invariance")
        require(max(abs(p.data)) < 100000, "scaling")
        P = p.toarray() * (SCALE**2 // 80)
        if key == (1, 1, 1, 1):
            candidate = UNIT * (r.T @ unit)
            require(np.max(abs(candidate)) <= 5 * UNIT, "rank vector")
            z = np.rint(candidate).astype(np.int64) * (SCALE // UNIT)
            P += np.outer(z, z)
        margins.append(positive_test(P))
    return min(margins)


def moments(v, maps, a):
    w = apply(v, maps, a)
    n, x, y = dot(v, v), dot(v, w), dot(w, w)
    rho = Q(sum(a) * n - 2 * x, 80 * n)
    variance = Q(n * y - x * x, 1600 * n * n)
    return rho, variance


def trial_correlations(v, data, eta):
    """Exact rational trial expectations. Every pair and every upper triangle entry."""
    sites = list(combinations(SITES, 2))
    require([tuple(row[:2]) for row in data["pairs"]] == sites, "pair order")
    basis = {sum(1 << i for i in s): j for j, s in enumerate(combinations(SITES, 8))}
    n = dot(v, v)
    images = []
    for i, j in sites:
        mask = (1 << i) | (1 << j)
        images.append(
            [v[basis[s]] if (s & mask) in (0, mask) else v[basis[s ^ mask]] for s in basis]
        )
    # 4B = 2P-I, D_ij = (<P_i v,P_j v> - <P_i><P_j>)/4 for normalized v.
    m = [dot(v, r) for r in images]
    c = {p: Q(2 * x - n, 4 * n) for p, x in zip(sites, m)}
    worst_c = max(abs(c[p] - Q(row[2])) for p, row in zip(sites, data["pairs"]))
    require(abs(12 + 2 * sum(c.values())) + 240 * eta < 1, "ground spin")
    u = sites.index((5, 6))
    worst_d = worst_raw = Q(0)
    ref = {}
    require(len(data["D_upper"]) == 120, "triangular shape")
    for i, row in enumerate(data["D_upper"]):
        require(len(row) == 120 - i, "triangular length")
        for j, value in enumerate(row, i):
            q = Q(n * dot(images[i], images[j]) - m[i] * m[j], 4 * n * n)
            worst_d = max(worst_d, abs(q - Q(value)))
            if u in (i, j):
                k = i + j - u
                ref[sites[k]] = q
                worst_d = max(worst_d, abs(q - Q(data["pairs"][k][4])))
                raw = q + c[sites[u]] * c[sites[k]]
                worst_raw = max(worst_raw, abs(raw - Q(data["pairs"][k][3])))
    bounds = [worst_c + eta, worst_d + 3 * eta / 2, worst_raw + 9 * eta / 8]
    print(
        "  saved C, D, raw (bounds to 7 significant digits):", *(f"{float(b):.6e}" for b in bounds)
    )
    require(max(bounds) < Q("5e-14"), "saved data")
    return c, ref


def rank_minors(data):
    """After checking all D to 5e-14, certify lower ranks using integer inverses."""
    scale, denom = 10**14, 10**7
    mat = np.zeros((120, 120), dtype=object)
    for i, row in enumerate(data["D_upper"]):
        mat[i, i:] = mat[i:, i] = [round(scale * Q(x)) for x in row]
    pairs = list(combinations(SITES, 2))
    active = [pairs.index(p) for p in PAIRS]
    for size, indices in [(41, active), (103, list(range(120)))]:
        # Floating pivot and inverse proposals. The proof uses only Python ints.
        basis = mat[np.ix_(indices, indices)]
        order = la.qr(basis.astype(float), mode="r", pivoting=True)[1][:size]
        require(len(set(order)) == size, "minor order")
        minor = basis[np.ix_(order, order)]
        prop = la.inv(minor.astype(float) / scale) * denom
        inv = np.array([[round(float(x)) for x in row] for row in prop], dtype=object)
        diff = denom * scale * np.eye(size, dtype=object) - inv @ minor
        # Each entry of scale*D differs from the integer by < 5 + 0.5 < 6.
        upper = max(abs(diff).sum(axis=1)) + 6 * size * max(abs(inv).sum(axis=1))
        require(type(upper) is int and upper * 100 < denom * scale, "minor certificate")
        print(f"  size {size} inverse test < 1/100, bound ~{upper / (denom * scale):.3e}")


def base_tables(c, ref, rho, rho_err, eta, csv120, csv42, chunk):
    require(set(csv120) == set(c) and set(csv42) == set(PAIRS), "coverage")
    dc = max(abs(c[p] - value) for table in [csv120, csv42] for p, value in table.items())
    de = max(
        abs(rho / Q(scale) - Q(value))
        for scale, value in zip(
            (1, 16), re.search(r"^E0 = ([-.0-9]+), E0/N = ([-.0-9]+)", chunk, re.MULTILINE).groups()
        )
    )
    rows = re.findall(r"^  horizontal y=([023]): (.*)$", chunk, re.MULTILINE)
    values = [
        ((4 * int(y) + x, 4 * int(y) + x + 1), Q(s))
        for y, line in rows
        for x, s in enumerate(line.split())
    ]
    require(len(values) == len(dict(values)) == 9, "reference row")
    dd = max(abs(ref[p] - value) for p, value in values)

    # The S=0 ground state has Szz=S/3; Q denotes Fraction, not momentum.
    def sf(k, l):
        return (
            Q(3, 4)
            + sum(
                (-1) ** (k * (i % 4 + j % 4) + l * (i // 4 + j // 4)) * a for (i, j), a in c.items()
            )
            / 8
        )

    targets = [sf(1, 1), sf(1, 0), sf(0, 1), sf(0, 0), sf(1, 1) / 16, sf(1, 1) / 3]
    found = [
        Q(v)
        for label in ("S(pi,pi)", "m^2")
        for line in chunk.splitlines()
        if line.startswith("  " + label)
        for v in re.findall(r"= ([-+]?\d+\.\d+)", line)
    ]
    require(len(found) == 6, "structure factors")
    ds = max(abs(x - y) for x, y in zip(targets, found))
    bounds = [dc + eta, de + rho_err, dd + 3 * eta / 2, ds + 15 * eta]
    print(
        "  printed C, E and E/N, D, S etc. (bounds to 7 significant digits):",
        *(f"{float(b):.6e}" for b in bounds),
    )
    require(max(bounds[:2]) < Q("5e-13") and max(bounds[2:]) < Q("5e-11"), "rounding")


def main(path, target):
    doc = json.loads(path.read_text(encoding="utf-8"), parse_float=str)
    b42 = {k: dict(zip(PAIRS, values)) for k, values in published(target / "bonds_4x4.csv").items()}
    c120 = {k: {} for k in b42}
    with (target / "corr_4x4.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            group = c120[20 * Q(row["g"])]
            p = int(row["i"]), int(row["j"])
            require(p not in group, "duplicate pair")
            group[p] = Q(row["SiSj"])
    text = (target / "out_4x4.txt").read_text(encoding="utf-8")
    require(SCALE**2 % 80 == SCALE % UNIT == 0, "exact scale")
    basis = blocks()
    initial, maps = swaps()
    for key in ("0", "0.50", "0.55"):
        k = int(20 * Q(key))
        a = [20 if h == 1 else k for h in TYPES]
        cut = Q("-7.1") if k else Q("-8.9")
        v = trial(initial, maps, a, degree=136, bits=80, t=300 if k else 280)
        rho, var = moments(v, maps, a)
        eta = Q("1e-18")
        require(rho < cut and 0 <= var < (eta * (cut - rho)) ** 2, "trial residual")
        margin = count(basis, maps, a, v, cut)
        print(f"g={key}, cut={cut}, min integer margin={margin}, variance={float(var):.6e}")
        c, ref = trial_correlations(v, doc["square"][key], eta)
        rank_minors(doc["square"][key])
        chunk = text.split(f"===== g = {float(key):.2f} =====")[1].split("=====")[0]
        base_tables(c, ref, rho, var / (cut - rho), eta, c120[k], b42[k], chunk)
        stability.certify(v, a, maps, eta, cut, rho)
    print(
        "PASS: two 80H constructions, wrong sign rejected, 36 positive blocks, angles, rounding and stability."
    )


if __name__ == "__main__":
    main(
        Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("independent.json"),
        Path(sys.argv[2]) if len(sys.argv) > 2 else CSV.parent,
    )
