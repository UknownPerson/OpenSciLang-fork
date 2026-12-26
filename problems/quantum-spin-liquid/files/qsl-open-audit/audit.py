"""Recompute open squares without external data. Python 3.10+, NumPy, SciPy.
Run: python3 audit.py > independent.json  (one BLAS thread recommended).
dainuofei, CC BY 4.0. No input files, network, or user code are loaded.
"""

import json
import math
import sys
from itertools import combinations
from time import perf_counter

import numpy as np
from scipy import linalg as la
from scipy import sparse as sp


def require(ok, what):
    if not ok:
        raise ValueError(what)


def peak(x):
    return float(np.max(np.abs(x), initial=0))


def geometry(L):
    """All unordered pairs and their squared Euclidean distances."""
    r = np.array([(i % L, i // L) for i in range(L * L)])
    return {p: int(d @ d) for p in combinations(range(L * L), 2) for d in (r[p[0]] - r[p[1]],)}


def polynomial(a):
    """det(t I - a), descending coefficients, Newton identities in Python integers."""
    b = np.eye(len(a), dtype=object)
    c, traces = [1], [None]
    for k in range(1, len(a) + 1):
        b = b @ a
        traces.append(int(b.trace()))
        q, rem = divmod(-sum(c[k - j] * traces[j] for j in range(1, k + 1)), k)
        require(rem == 0, "Newton identity")
        c.append(q)
    return c


def four_sites():
    # In the full space 4 B_ij = 2 P_ij - I. No projection to fixed magnetization.
    eye = np.eye(16, dtype=object)

    def term(pair):
        i, j = pair
        out = -eye
        for z in range(16):
            a = list(f"{z:04b}")
            a[i], a[j] = a[j], a[i]
            out[int("".join(a), 2), z] += 2
        return out

    def compare(matrix, factors):
        poly = np.array([1], dtype=object)
        for f in factors:
            poly = np.convolve(poly, np.array(f, dtype=object))
        require(polynomial(matrix) == list(poly), "integer characteristic polynomial")

    geom = geometry(2)
    edges, diag = [[p for p in geom if geom[p] == t] for t in (1, 2)]
    x, y = [sum(map(term, pairs)) for pairs in (edges, diag)]
    # Each coefficient is a polynomial in g of degree <= 16.
    for g in range(17):
        levels = [-6 * g] + [-2 * g] * 6 + [2 * g - 8] + [2 * g - 4] * 3 + [2 * g + 4] * 5
        compare(x + g * y, [(1, -e) for e in levels])
    bad = x + term((0, 1))
    compare(bad, [(1, -5)] * 5 + [(1, -1)] * 3 + [(1, 6, 1)] * 3 + [(1, 10, -3)])
    return {
        "edges": edges,
        "diagonals": diag,
        "interpolation_points": 17,
        "g0": np.linalg.eigvalsh(x.astype(float) / 4).tolist(),
        "g0_double": np.linalg.eigvalsh(bad.astype(float) / 4).tolist(),
        "double_scaled_polynomial": polynomial(bad),
    }


def adjacent(n, spin):
    """Orthogonal path basis of spin-S multiplets. Site labels start at 0."""
    paths = [()]
    for i in range(n):
        left = n - i - 1
        paths = [
            p + (s,)
            for p in paths
            for s in (1, -1)
            if (h := sum(p) + s) >= 0 and abs(h - 2 * spin) <= left
        ]
    index = {p: k for k, p in enumerate(paths)}
    d = len(paths)
    require(
        d
        == math.comb(n, n // 2 - spin) - (math.comb(n, n // 2 - spin - 1) if spin < n // 2 else 0),
        "spin dimension",
    )
    t = []
    for i in range(n - 1):
        a = np.ones(d)
        rows, cols, vals = [], [], []
        for k, p in enumerate(paths):
            if p[i] != p[i + 1]:
                a[k] = -p[i] / (1 + sum(p[:i]))
                if abs(a[k]) < 1:
                    q = p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
                    rows.append(k)
                    cols.append(index[q])
                    vals.append(math.sqrt(1 - a[k] ** 2))
        swap = sp.diags(a, format="csr") + sp.csr_matrix((vals, (rows, cols)), (d, d))
        t.append(swap)

    # Test the full adjacent-transposition relations, independent of H.
    err = 0.0
    eye = sp.eye(d, format="csr")
    for i, a in enumerate(t):
        err = max(err, peak((a @ a - eye).data), peak((a - a.T).data))
        for j, b in enumerate(t[:i]):
            diff = a @ b @ a - b @ a @ b if j == i - 1 else a @ b - b @ a
            err = max(err, peak(diff.data))
    require(err < 1e-12, "permutation group relations")

    # A probe for sum_{i<j} B_ij = (S(S+1)-3N/4)/2.
    w = np.random.default_rng(701 + spin).normal(size=d)
    w /= la.norm(w)
    total = sum(action(t, p, w) for p in combinations(range(n), 2))
    err_s = peak(total - 0.5 * (spin * (spin + 1) - 0.75 * n) * w)
    require(err_s < 1e-11, "total spin")
    return t, (d, err, err_s)


def action(t, pair, w):
    """Apply B_ij by an adjacent word; no matrix products needed here."""
    i, j = pair
    z = w
    for k in range(i, j - 1):
        z = t[k] @ z
    for k in range(j - 1, i - 1, -1):
        z = t[k] @ z
    return 0.5 * z - 0.25 * w


def operators(t, geom):
    """Build sums of B for each distance by recursive sparse conjugation."""
    eye = sp.eye(t[0].shape[0], format="csr")
    parts = [0 * eye, 0 * eye]
    for i in range(len(t)):
        p = t[i]
        stop = max((b for (a, b), c in geom.items() if a == i and c in (1, 2)), default=i)
        for j in range(i + 1, stop + 1):
            if j > i + 1:
                p = t[j - 1] @ p @ t[j - 1]
            dist = geom.get((i, j))
            if dist in (1, 2):
                parts[dist - 1] = parts[dist - 1] + 0.5 * p - 0.25 * eye
    return parts


def solve(h, k):
    """Direct symmetric reduction, requesting a prefix, no Krylov start vector."""
    require(peak((h - h.T).data) < 1e-12, "Hermiticity")
    k = min(k, h.shape[0])
    e, v = la.eigh(
        h.toarray(order="F"),
        subset_by_index=(0, k - 1),
        driver="evr",
        overwrite_a=True,
        check_finite=False,
    )
    residual = la.norm(h @ v - v * e, axis=0)
    require(max(residual) < 1e-10 and peak(v.T @ v - np.eye(k)) < 1e-10, "eigenpairs")
    return e, v, residual


def symmetries():
    # Identity, R90, R180, R270, x mirror, y mirror, main and other diagonal.
    return np.array(
        [
            [
                x + 4 * y,
                3 - y + 4 * x,
                15 - x - 4 * y,
                y + 4 * (3 - x),
                3 - x + 4 * y,
                x + 4 * (3 - y),
                y + 4 * x,
                3 - y + 4 * (3 - x),
            ]
            for y in range(4)
            for x in range(4)
        ]
    ).T


def transform(t, perm, v):
    labels = list(range(16))
    for i, old in enumerate(np.argsort(perm)):
        j = labels.index(old)
        while j > i:
            labels[j - 1], labels[j] = labels[j], labels[j - 1]
            v = t[j - 1] @ v
            j -= 1
    return v


def spectrum(t, spin, e, v, r):
    """Return complete clusters (drop a possibly cut final cluster)."""
    cuts = np.flatnonzero(np.diff(e) > 1e-9) + 1
    blocks = np.split(np.arange(len(e)), cuts)
    if len(e) < v.shape[0]:
        blocks.pop()
    table = {
        "A1": [1, 1, 1, 1, 1],
        "A2": [1, 1, 1, -1, -1],
        "B1": [1, -1, 1, 1, -1],
        "B2": [1, -1, 1, -1, 1],
        "E": [2, 0, -2, 0, 0],
    }
    traces = np.array([(v * transform(t, p, v)).sum(axis=0) for p in symmetries()])
    out = []
    for block in blocks:
        tr = traces[:, block].sum(axis=1)
        require(
            peak(tr - np.rint(tr)) < 1e-8 and peak(tr[[1, 4, 6]] - tr[[3, 5, 7]]) < 1e-8,
            "character",
        )
        chars = np.rint(tr[[0, 1, 2, 4, 6]]).astype(int)
        ir = []
        for name, row in table.items():
            number, rem = divmod(int((chars * [1, 2, 1, 2, 2]) @ row), 8)
            require(rem == 0 and number >= 0, "character decomposition")
            ir.extend([name] * number)
        out.append(
            {
                "E": float(e[block].mean()),
                "S": spin,
                "d": len(block),
                "ir": "+".join(ir),
                "flip": (-1) ** spin * len(block),
                "chars": chars.tolist(),
                "residual": float(r[block].max()),
            }
        )
    return out


def observe(t, geom, psi, E, g, double=False):
    pairs = list(geom)
    a, b = np.array(pairs).T
    edge, diag = [np.array(list(geom.values())) == k for k in (1, 2)]
    j = edge + g * diag
    j[pairs.index((0, 1))] += int(double)
    z = np.column_stack([action(t, p, psi) for p in pairs])
    c = psi @ z
    C = 0.75 * np.eye(16)
    C[a, b] = C[b, a] = c
    w = z - np.outer(psi, c)
    D = w.T @ w
    incidence = ((np.arange(16)[:, None] == a) | (np.arange(16)[:, None] == b)).astype(float)
    # For equal or overlapping bonds use independent Pauli identities.
    same = peak(np.diag(D) - (3 / 16 - c / 2 - c * c))
    share = 0.0
    for i in range(16):
        m = incidence[i].astype(bool)
        other = (a + b)[m] - i
        mask = ~np.eye(len(other), dtype=bool)
        shared = D[np.ix_(m, m)] + np.outer(c[m], c[m]) - C[np.ix_(other, other)] / 4
        share = max(share, peak(shared[mask]))
    d4 = max(peak(C - C[np.ix_(p, p)]) for p in symmetries())
    pair_index = {p: k for k, p in enumerate(pairs)}
    d4d = 0.0
    for perm in symmetries():
        index = [pair_index[tuple(sorted((perm[i], perm[k])))] for i, k in pairs]
        d4d = max(d4d, peak(D - D[np.ix_(index, index)]))
    u = pairs.index((5, 6))
    I = np.arange(16)
    x, y = I % 4, I // 4

    def sf(f):
        phase = (-1) ** f
        return float(phase @ C @ phase / 16)

    checks = {
        "energy": abs(float(j @ c - E)),
        "S00": abs(sf(0 * x)),
        "Ci": peak(C.sum(axis=1)),
        "Di": peak(D @ incidence.T),
        "DH": peak(D @ j),
        "same": same,
        "share": share,
        "raw": peak(D + np.outer(c, c) - z.T @ z),
    }
    if not double:
        checks["D4"] = d4
        checks["D4_connected"] = d4d
    require(max(checks.values()) < 1e-10, f"sum rules {checks}")
    # A reflection-related position error passes both total and weighted sums.
    p, q = pairs.index((1, 2)), pairs.index((13, 14))
    fake = D[u].copy()
    fake[p], fake[q] = fake[q], fake[p]
    wrong = {
        "change": peak(fake - D[u]),
        "total": abs(float(fake.sum())),
        "energy": abs(float(fake @ j)),
        "local": peak(incidence @ fake),
    }
    if not double:
        require(wrong["local"] > 1e-5 and wrong["energy"] < 1e-10, "bad labels")

    # Infer couplings from the null space of centered bond actions.
    active = edge | diag
    s = la.svdvals(w)
    _, sa, vt = la.svd(w[:, active], full_matrices=False)
    coeff = vt[-1] / np.median(vt[-1, edge[active]])
    expected = j[active] / np.median(j[edge])
    X, Y = w[:, edge].sum(axis=1), w[:, diag].sum(axis=1)
    estimated = -float(X @ Y / (Y @ Y))
    require(
        sa[-2] > 1e-10 and sa[-1] < 1e-10 and peak(coeff - expected) < 1e-10, "coupling recovery"
    )
    inv = {
        "weights": coeff.tolist(),
        "rank120": int(sum(s > 1e-10)),
        "sigma103": s[102],
        "sigma104": s[103],
        "rank42": int(sum(sa > 1e-10)),
        "sigma41": sa[-2],
        "sigma42": sa[-1],
        "coeff_error": peak(coeff - expected),
        "g_ls": estimated,
        "varY": float(Y @ Y),
        "var_fit": float(la.norm(X + estimated * Y) ** 2),
        "var_nominal": float(la.norm(X + g * Y) ** 2),
        "row_X": float(D[u, edge].sum()),
        "row_Y": float(D[u, diag].sum()),
    }
    return {
        "E": float(E),
        "e": float(E / 16),
        "S00": sf(0 * x),
        "Spp": sf(x + y),
        "m2": sf(x + y) / 16,
        "Sp0": sf(x),
        "S0p": sf(y),
        "D4": d4,
        "checks": checks,
        "wrong": wrong,
        "inverse": inv,
        "pairs": [
            [i, k, float(c[l]), float(z[:, u] @ z[:, l]), float(D[u, l])]
            for l, (i, k) in enumerate(pairs)
        ],
        "D_upper": [row[i:].tolist() for i, row in enumerate(D)],
    }


def chain():
    # Fold the ring so all terms use short swap words.
    order = [0, 1, 15, 2, 14, 3, 13, 4, 12, 5, 11, 6, 10, 7, 9, 8]
    return {
        (i, j): min(abs(order[i] - order[j]), 16 - abs(order[i] - order[j]))
        for i, j in combinations(range(16), 2)
    }


def crossing():
    """Safeguarded Newton using slopes from the diagonal-bond operator."""
    blocks = []
    for s in (0, 1):
        t, _ = adjacent(16, s)
        blocks.append((t, *operators(t, geometry(4))))
    trace = []

    def sample(g):
        states = []
        for s, (t, x, y) in enumerate(blocks):
            e, v, r = solve(x + g * y, 6)
            if s == 0:
                ground = float(e[0])
            k = 1 - s
            slope = float(v[:, k] @ (y @ v[:, k]))
            state = spectrum(t, s, e, v, r)[k]
            require(state["d"] == 1 and abs(state["E"] - e[k]) < 1e-10, "crossing cluster")
            states.append(dict(**state, slope=slope, next_gap=float(e[k + 1] - e[k])))
        f = states[0]["E"] - states[1]["E"]
        df = states[0]["slope"] - states[1]["slope"]
        trace.append({"g": g, "f": f, "df": df, "E0": ground, "states": states})
        return f, df

    a, b = 0.50, 0.55
    fa, _ = sample(a)
    fb, _ = sample(b)
    require(fa * fb < 0, "bracket")
    g = (a + b) / 2
    for _ in range(12):
        f, df = sample(g)
        if abs(f) < 1e-13:
            break
        if fa * f > 0:
            a, fa = g, f
        else:
            b, fb = g, f
        step = g - f / df
        g = step if a < step < b else (a + b) / 2
    require(abs(f) < 1e-13, "Newton iteration")
    lo, hi = g - 1e-8, g + 1e-8
    require(sample(lo)[0] * sample(hi)[0] < 0, "local signs")
    return {"g": g, "f": f, "df": df, "trace": trace}


def compute():
    four = four_sites()
    geom = geometry(4)
    tests = []
    square = {key: {"levels": [], "tail": []} for key in ("0", "0.50", "0.55")}
    bad, mg, dims = {}, [], []
    for s in range(9):
        start = perf_counter()
        t, test = adjacent(16, s)
        dims.append(test[0])
        tests.append(test)
        x, y = operators(t, geom)
        for key, data in square.items():
            g = float(key)
            e, v, r = solve(x + g * y, 24)
            rows = spectrum(t, s, e, v, r)
            data["levels"].extend(rows)
            data["tail"].append(float(e[-1]) if len(e) < dims[-1] else None)
            if s == 0:
                data.update(observe(t, geom, v[:, 0], e[0], g))
        hbad = x + 0.5 * y + 0.5 * t[0] - 0.25 * sp.eye(dims[-1], format="csr")
        e, v, r = solve(hbad, 3)
        bad.setdefault("sectors", []).append(e.tolist())
        if s == 0:
            bad.update(observe(t, geom, v[:, 0], e[0], 0.5, double=True))
        del hbad, x, y
        x, y = operators(t, chain())
        e, v, r = solve(x + 0.5 * y, 3)
        mg.append(e.tolist())
        del x, y, t
        print(f"S={s}: d={dims[-1]}, {perf_counter() - start:.2f} s", file=sys.stderr)
    require(sum((2 * k + 1) * d for k, d in enumerate(dims)) == 65536, "dimension")
    require(min(row[0] for row in bad["sectors"][1:]) > bad["E"], "double edge spin")
    require(
        peak(np.array(mg[0][:2]) + 6) < 1e-10
        and mg[0][2] > -6 + 1e-6
        and min(row[0] for row in mg[1:]) > -6 + 1e-6,
        "chain control",
    )
    for data in square.values():
        levels = sorted(data.pop("levels"), key=lambda x: x["E"])
        require(levels[0]["S"] == 0 and levels[0]["d"] == 1, "singlet ground state")
        data["minS"] = [next(row["E"] for row in levels if row["S"] == s) for s in range(9)]
        data["max_residual"] = max(row["residual"] for row in levels)
        data["gap"] = levels[1]["E"] - levels[0]["E"]
        data["ratio"] = levels[0]["residual"] / data["gap"]
        data["gaps"] = [
            next(row["E"] for row in levels[1:] if row["S"] == s) - data["E"] for s in (0, 1, 2)
        ]
        # Preserve the union of the low prefixes in M=0,1,2 without splitting clusters.
        prefix = []
        for m in range(3):
            n = 0
            for row in levels:
                if row["S"] < m:
                    continue
                if row not in prefix:
                    prefix.append(row)
                n += row["d"]
                if n >= 19:
                    break
            require(
                n >= 19 and all(v is None or v > row["E"] + 1e-8 for v in data["tail"][m:]),
                "incomplete spectrum",
            )
        data["levels"] = sorted(prefix, key=lambda x: x["E"])
    return {
        "four": four,
        "sectors": tests,
        "square": square,
        "double": bad,
        "chain": mg,
        "crossing": crossing(),
    }


if __name__ == "__main__":
    # Break long lists at row boundaries, retaining round-trippable precision.
    line = json.dumps(compute(), allow_nan=False)
    print(line.replace("], [", "],\n[").replace("}, {", "},\n{").replace(']], "', ']],\n"'))
