"""Check decimal search outputs by finding and validating geometric witnesses.
CC BY 4.0, dainuofei. Python 3.12, python-flint 0.9.0, numpy 2.5.5.
python match.py runs.csv
"""

import csv
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np
from centers import A, center, require, sqrt3
from flint import arb_mat as Mat
from flint import fmpz_mat as Z
from geometry import cells


@lru_cache(None)
def template(name):
    layer, twist = cells[name]
    a, h, _ = center(name)
    H = sum(h)
    P = Mat([[a, 0, 0], [a / 2, a * sqrt3 / 2, 0], [twist * a / 2, twist * a * sqrt3 / 6, H]])
    basis = []
    for j, c in enumerate(layer):
        t = sum(h[:j]) / H
        x = (c - twist * t) / 3
        basis.append((x, x, t))
    return P, basis


# Heuristics use floats to propose witnesses. No numerical evidence from this
# part is trusted by the integer / Arb checks below.
@lru_cache(None)
def vectors(name):
    P, basis = template(name)
    v = np.array(list(product(range(-10, 11), repeat=3)), dtype=int)
    w = v @ np.array(P.tolist(), dtype=float)
    return v, w, (w * w).sum(axis=1), np.array(basis, dtype=float)


@lru_cache(None)
def candidates(name, key):
    G = np.array(key).reshape(3, 3)
    v, w, norms, _ = vectors(name)
    a, b, c = [np.flatnonzero(abs(norms - x) < 1.0e-5) for x in G.diagonal()]
    ans = []
    for i in a:
        row2 = b[abs(w[b] @ w[i] - G[0, 1]) < 1.0e-5]
        row3 = c[abs(w[c] @ w[i] - G[0, 2]) < 1.0e-5]
        for j in row2:
            for k in row3[abs(w[row3] @ w[j] - G[1, 2]) < 1.0e-5]:
                ans.append(v[[i, j, k]])
    return ans


def propose(name, B, f):
    L = vectors(name)[-1]
    b = np.array(B.tolist(), dtype=float)
    frac = np.array(f.tolist(), dtype=float)
    for K in candidates(name, tuple((b @ b.T).round(6).ravel())):
        for i in range(len(L)):
            d = (frac @ K + L[i])[:, None, :] - L
            n = np.rint(d).astype(int)
            err = abs(d - n).max(axis=2)
            js = err.argmin(axis=1)
            if err.min(axis=1).max() < 1.0e-6:
                return K.tolist(), js.tolist(), n[range(4), js].tolist()
    raise ArithmeticError("no witness found for " + name)


def check(name, B, f, witness):
    P, basis = template(name)
    K, js, n = witness
    require(len(js) == len(n) == 4 and all(0 <= j < len(basis) for j in js), "labels")
    require(all(type(x) is int for v in K + n for x in v), "integrality")
    d = 4 // len(basis)
    require(abs(Z(K).det()) == d, "index")
    for s, t in combinations(range(4), 2):
        if js[s] != js[t]:
            continue
        diff = [x - y for x, y in zip(n[s], n[t])]
        # Cramer's rule: diff is in row(K) over Z iff every replacement
        # determinant is divisible by det(K).
        require(
            any(Z(K[:k] + [diff] + K[k + 1 :]).det() % d for k in range(3)), "duplicate coset"
        )
    F = (Mat(K) * P).inv() * B
    E = F * F.transpose() - Mat([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    err = sum(x * x for x in E.entries())
    ref = Mat(
        [[n[i][k] + basis[js[i]][k] - basis[js[0]][k] for k in range(3)] for i in range(4)]
    )
    require(n[0] == [0, 0, 0], "origin")
    disp = f * B - ref * P * F
    shift = max(sum(x * x for x in row).upper() for row in disp.tolist())
    require(err < A("4e-18") and shift < A("4e-18"), "geometric residual")
    return err.upper(), shift


def matrices(row):
    x = [A(s) for s in row[5:]]
    return Mat([[x[0], 0, 0], [x[1], x[2], 0], x[3:6]]), Mat(
        [[0, 0, 0], x[6:9], x[9:12], x[12:15]]
    )


def verify(path):
    energies = {key: float(center(key)[2]) for key in cells}
    counts = Counter()
    err = disp = A(0)
    diff = norm = 0.0
    best = {}
    examples = {}
    with path.open(encoding="ascii", newline="") as handle:
        for i, row in enumerate(csv.reader(handle)):
            require(len(row) == 20 and int(row[0]) == i, "row index")
            require(0 <= int(row[1]) < 180 and 0 <= int(row[2]) < 180, "iteration status")
            e = float(row[3])
            require(math.isfinite(e) and 0 <= float(row[4]) < 1.0e-8, "numeric output")
            norm = max(norm, float(row[4]))
            name = min(energies, key=lambda k: abs(e - energies[k]))
            diff = max(diff, abs(e - energies[name]))
            B, f = matrices(row)
            witness = propose(name, B, f)
            r, d = check(name, B, f, witness)
            examples[name] = B, f, witness
            err = max(err, r)
            disp = max(disp, d)
            counts[name, i % 2] += 1
            best[name] = min(best.get(name, (0, -1)), (e, i))
    require(
        sum(counts.values()) == 12000 and norm < 1.0e-8 and diff < 1.0e-10,
        "run size or tolerance",
    )
    # Check that all four representative files identify the indicated rows.
    with path.open(encoding="ascii", newline="") as handle:
        chosen = {
            i: row
            for i, row in enumerate(csv.reader(handle))
            if i in {pair[1] for pair in best.values()}
        }
    for name in cells:
        if path.resolve() == Path(__file__).resolve().with_name("runs.csv"):
            data = json.loads(path.with_name(name + ".json").read_text(encoding="ascii"))
            x = list(map(Fraction, chosen[best[name][1]][5:]))
            B = [[x[0], 0, 0], [x[1], x[2], 0], x[3:6]]
            f = [[0] * 3] + [[t % 1 for t in x[k : k + 3]] for k in (6, 9, 12)]
            for key, expected in [("cell", B), ("atoms", f)]:
                require([list(map(Fraction, v)) for v in data[key]] == expected, key)
        print(name, "even", counts[name, 0], "odd", counts[name, 1], "min, index", best[name])
    eps = Fraction("7e-9")
    require(Fraction("2e-9") + Fraction("4e-9") / Fraction(".97") < eps, "bond bound")
    increase = 60 * Fraction("17.224") * eps**2 / (1 - eps) ** 14
    require(increase < Fraction("6e-14"), "energy bound")
    print("max Gram/position residuals", err.sqrt().str(8), disp.sqrt().str(8))
    print("max float discrepancies", diff, "max gradient norm", norm)
    B, f, witness = examples["hcp"]
    K, js, n = witness
    deformed = B * Mat([[1, 0, 0], [0, 1, 0], [0, 0, A("1.001")]])
    for b, bad in (
        (deformed, witness),
        (B, (K, [js[0]] * 4, [n[0]] * 4)),
        (B, ([K[0]] * 3, js, n)),
    ):
        try:
            check("hcp", b, f, bad)
        except ArithmeticError as exc:
            print("rejected:", exc)
        else:
            raise ArithmeticError("bad control accepted")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
