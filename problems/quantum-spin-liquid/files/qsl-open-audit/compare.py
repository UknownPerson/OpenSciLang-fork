"""Compare independent.json against GavinNull's two CSVs, output files and tables.
Run python3 compare.py [path to independent.json] [original data directory].
Python >=3.10 and NumPy. Input files are data only. dainuofei, CC BY 4.0.
"""

import csv
import json
import math
import re
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "qsl-ed-2x2-4x4-open"
G = ("0", "0.50", "0.55")
PAIRS = list(combinations(range(16), 2))
NUM = r"[-+]?\d+\.\d+(?:e[+-]?\d+)?"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def kind(pair):
    i, j = pair
    d = (i % 4 - j % 4) ** 2 + (i // 4 - j // 4) ** 2
    return {1: "edge", 2: "diagonal"}.get(d, "other")


def read_table(path, bonds):
    with path.open(encoding="utf-8", newline="") as fp:
        table = csv.DictReader(fp)
        header = ["g"] + (["type"] if bonds else []) + ["i", "j", "xi", "yi", "xj", "yj", "SiSj"]
        check(table.fieldnames == header, f"{path.name}: columns")
        values = {g: {} for g in G}
        for row in table:
            g = {"0.00": "0", "0.50": "0.50", "0.55": "0.55"}[row["g"]]
            i, j = int(row["i"]), int(row["j"])
            xy = [int(row[k]) for k in ("xi", "yi", "xj", "yj")]
            p = tuple(sorted((i, j)))
            check(None not in row and xy == [i % 4, i // 4, j % 4, j // 4], f"{g} {p}: coordinates")
            check(
                p not in values[g] and (not bonds or row["type"] == kind(p)),
                f"{g} {p}: duplicate or wrong type",
            )
            if not bonds:
                check(i < j, f"{g} {p}: expected i < j")
            values[g][p] = float(row["SiSj"])
        expected = {p for p in PAIRS if not bonds or kind(p) != "other"}
        check(all(set(v) == expected for v in values.values()), f"{path.name}: coverage")
    return values


def one(pattern, text):
    hits = re.findall(pattern, text, re.MULTILINE)
    check(len(hits) == 1, f"expected one match for {pattern}")
    return hits[0]


def numbers(s):
    return [float(a) for a in re.findall(NUM, s)]


def unpack(data):
    """Read triangular rows in the pair order shared by all four runs."""
    check([tuple(row[:2]) for row in data["pairs"]] == PAIRS, "pair order")
    c, raw, connected = np.array(data["pairs"])[:, 2:].T
    d = np.zeros((120, 120))
    check(len(data["D_upper"]) == 120, "triangular rows")
    for i, row in enumerate(data["D_upper"]):
        check(len(row) == 120 - i, "triangular columns")
        d[i, i:] = d[i:, i] = row
    u = PAIRS.index((5, 6))
    check(
        np.max(abs(d[u] - connected)) < 1e-11 and np.max(abs(raw - d[u] - c[u] * c)) < 1e-11,
        "reference row / subtraction",
    )
    return c, d


def recover(data, g, double=False):
    """Use only the 42x42 submatrix, not the wavefunction or its SVD."""
    c, d = unpack(data)
    mask = np.array([kind(p) != "other" for p in PAIRS])
    edge = np.array([kind(p) == "edge" for p in PAIRS])[mask]
    vals, vecs = np.linalg.eigh(d[np.ix_(mask, mask)])
    w = vecs[:, 0] / np.median(vecs[edge, 0])
    expected = np.where(edge, 1.0, g)
    if double:
        expected[0] += 1
    err = np.max(abs(w - expected))
    check(abs(vals[0]) < 1e-10 < vals[1] and err < 1e-9, "inverting D")
    print(
        f"  D42: lambda1={vals[0]:.3e}, lambda2={vals[1]:.9e}, "
        f"max weight error={err:.3e}, J01={w[0]:.12f}"
    )
    return dict(zip(PAIRS, c)), dict(zip(PAIRS, d[PAIRS.index((5, 6))]))


def square_matrix(c):
    m = np.eye(16) * 0.75
    for (i, j), value in c.items():
        m[i, j] = m[j, i] = value
    return m


def sums(c, g):
    m = square_matrix(c)
    x = np.arange(16) % 4
    y = np.arange(16) // 4
    phases = (-1) ** np.array([0 * x, x + y, x, y])
    energy = sum(
        z * (1 if kind(p) == "edge" else g if kind(p) == "diagonal" else 0) for p, z in c.items()
    )
    s = [f @ m @ f / 16 for f in phases]
    dev = 0.0
    for i, j in [(x, y), (y, x)]:
        for u in (i, 3 - i):
            for v in (j, 3 - j):
                order = u + 4 * v
                dev = max(dev, float(np.max(abs(m - m[np.ix_(order, order)]))))
    return np.array([energy, *s, dev]), np.max(abs(m.sum(axis=1)))


def mutate(c):
    # Exchange both diagonals in all four corner plaquettes, maintaining D4.
    fake = c.copy()
    for i in (0, 2, 8, 10):
        p, q = (i, i + 5), (i + 1, i + 4)
        fake[p], fake[q] = fake[q], fake[p]
    return fake


def prefix(levels, n, m=0):
    return [row["E"] for row in levels if row["S"] >= m for _ in range(row["d"])][:n]


def section(g, data, chunk, corr, bonds):
    errors = defaultdict(list)

    def compare(label, printed, computed, digits, where=""):
        xs, ys = np.atleast_1d(printed), np.atleast_1d(computed)
        check(xs.shape == ys.shape, f"{label} shape")
        for i, delta in enumerate(abs(xs - ys)):
            check(delta <= 0.5 * 10 ** (-digits) + 5e-11, f"g={g} {label} {where} #{i}: {delta}")
            errors[label].append(float(delta))

    print(f"g={g}")
    c, d = recover(data, float(g))
    check(all(corr[p] == z for p, z in bonds.items()), "CSV intersection")
    for p, z in corr.items():
        compare("C120", z, c[p], 12, p)
    for p, z in bonds.items():
        compare(kind(p), z, c[p], 12, p)
    s, local = sums(corr, float(g))
    actual = np.array([data[key] for key in ("E", "S00", "Spp", "Sp0", "S0p", "D4")])
    check(max(abs(s - actual)) < 1e-10 and local < 1e-10, "CSV reconstruction")
    print(
        f"  CSV: |sum-E|={abs(s[0] - data['E']):.4e}, max |sum_j Cij|={local:.4e}, "
        f"max |delta S|={max(abs(s[1:5] - actual[1:5])):.4e}"
    )
    fake, local_fake = sums(mutate(corr), float(g))
    check(max(abs(s - fake)) < 1e-10 and local_fake > 1e-6, "corner swap")
    print(
        f"  swapped corner diagonals: global change={max(abs(s - fake)):.3e}, "
        f"max |sum_j Cij|={local_fake:.12g}"
    )

    # The original drops the entire last cluster among its 16 Sz=0 states.
    levels = data["levels"]
    rows = [row for row in levels if row["E"] < prefix(levels, 16)[-1] - 1e-8]
    lines = re.findall(r"^  E=.*$", chunk, re.MULTILINE)
    check(len(lines) == len(rows), "level count")
    for line, row in zip(lines, rows):
        E, n, spins, ir, chars, flip = one(
            r"E=(\S+)  deg_Sz0=(\d+)  S=\[(.*?)\]  D4=(\S+) chars\(E,C4,C2,sx,sd\)=\[(.*?)\]  flipTr=(\S+)  res=",
            line,
        )
        check(
            (int(n), numbers(spins), ir, numbers(chars), float(flip))
            == (row["d"], [row["S"]] * row["d"], row["ir"], row["chars"], row["flip"]),
            line,
        )
        compare("Sz0", float(E), row["E"], 12, line)
    print(f"  Sz=0: {len(rows)} groups, {sum(r['d'] for r in rows)} states, all labels agree")
    for m, n in [(1, 4), (2, 2)]:
        found = numbers(one(rf"^lowest Sz={m} levels: \[(.*?)\]", chunk))
        compare(f"Sz{m}", found, prefix(levels, n, m), 12)
    energies = numbers(one(r"^E0 = (.*?), bond-sum", chunk))
    compare("E,E/N", energies, [data["E"], data["e"]], 12)
    compare("gaps", numbers(one(r"^gaps: (.*)$", chunk)), [data["gap"], *data["gaps"][1:]], 10)
    compare(
        "S(q)",
        numbers(one(r"^  (S\(pi,pi\).*)$", chunk)),
        [data[k] for k in ("Spp", "Sp0", "S0p", "S00")],
        10,
    )
    compare("m2,zz", numbers(one(r"^  m\^2 =(.*)$", chunk)), [data["m2"], data["Spp"] / 3], 10)

    horiz, diag = (
        re.findall(r"^  y=(\d): (.*)$", chunk, re.MULTILINE)[:4],
        re.findall(r"^  y=(\d): (.*)$", chunk, re.MULTILINE)[4:],
    )
    for label, rows_, count in [
        ("horizontal", horiz, 4),
        ("diag", diag, 3),
        ("D", re.findall(r"^  horizontal y=(\d): (.*)$", chunk, re.MULTILINE), 4),
    ]:
        check([int(y) for y, _ in rows_] == list(range(count)), label)
        for y, vals in rows_:
            sites = [4 * int(y) + i for i in range(3)]
            if label == "D" and y == "1":
                check(vals.split() == ["(overlap)"] * 3, "overlap")
                continue
            if label == "diag":
                computed = [c[p] for i in sites for p in ((i, i + 5), (i + 1, i + 4))]
            else:
                computed = [(d if label == "D" else c)[i, i + 1] for i in sites]
            compare(label, numbers(vals), computed, 8 if label == "diag" else 10, y)
    for label, err in errors.items():
        print(f"  {label:10} {len(err):3} max |delta| = {max(err):.8e}")


def extras(doc, text):
    a, b = [doc["square"][k] for k in G[1:]]
    mg = numbers(one(r"^control MG .*?levels \[(.*?)\]", text))
    computed = sorted(x for sector in doc["chain"] for x in sector)[:4]
    check(len(mg) == 4 and max(abs(np.array(mg) - computed)) < 5.05e-11, "chain")
    print(f"chain: 4/4, max |delta| = {max(abs(np.array(mg) - computed)):.6e}")
    shape = [sum(d for d, _, _ in doc["sectors"][m:]) for m in range(3)]
    check(
        shape == list(map(int, one(r"^sector dims: Sz=0 (\d+), Sz=1 (\d+), Sz=2 (\d+)", text))),
        "dims",
    )
    e, correct, dev = map(
        float, one(r"^  E0 = (\S+) \(correct ([-.\d]+)\); max D4 .*? = (\S+)$", text)
    )
    bad = doc["double"]
    check(
        abs(e - bad["E"]) < 5.05e-11
        and abs(correct - a["E"]) < 5.05e-11
        and abs(dev - bad["D4"]) < 5e-5 + 5e-11,
        "double edge",
    )
    print(f"repeat (0,1): E={bad['E']:.13f} D4={bad['D4']:.10f}")
    recover(bad, 0.50, True)
    fa, fb, gx = map(
        float,
        one(
            r"^E\(lowest excited S=0\).*?: (\S+) at g=0.50, (\S+) at g=0.55; .* at g = (\S+)$", text
        ),
    )
    check(
        max(abs(row["gaps"][0] - row["gaps"][1] - z) for row, z in ((a, fa), (b, fb))) < 1e-10
        and abs(doc["crossing"]["g"] - gx) < 5.05e-9,
        "crossing",
    )
    print(f"crossing: {doc['crossing']['g']:.14f} |delta|={abs(doc['crossing']['g'] - gx):.5e}")
    for key, data in zip(G[1:], (a, b)):
        e, rest = one(
            r"^g=" + re.escape(key) + r": E0\(B\) = ([^,]+), .*next levels \[(.*?)\]", text
        )
        levels = data["levels"]
        distinct = [row["E"] for row in levels[:3]]
        full = [row["E"] for row in levels for _ in range(row["d"] * (2 * row["S"] + 1))][:3]
        other = [float(e), *numbers(rest)]
        check(
            len(other) == 3
            and abs(other[0] - distinct[0]) <= 5.05e-11
            and max(abs(np.array(other) - distinct)) < 1e-10,
            "method B energies",
        )
        print(
            f"method B g={key}: agrees as distinct levels, "
            f"max |delta| counting full multiplicity = {max(abs(np.array(other) - full)):.10f}"
        )


def four_sites(four, text):
    """Read only a closed set of printed expressions, never eval the file."""
    for key in ("edges", "diagonals"):
        labels = one(r"^" + key + r" *: (.+)$", text)
        pairs = [[int(i), int(j)] for i, j in re.findall(r"\((\d+), (\d+)\)", labels)]
        check(pairs == four[key], key)
    maps = re.findall(
        r"^  (?:16x16 eigenvalues|total-spin levels).*?: \{(.+)\}$", text, re.MULTILINE
    )
    check(len(maps) == 5, "2x2 maps")
    counts = []
    for field in maps:
        row = [s.split(": ") for s in field.split(", ")]
        counts.append({key: int(n) for key, n in row})
    check(
        counts[2]
        == counts[3]
        == {"-3*g/2": 1, "-g/2": 6, "g/2 + 1": 5, "g/2 - 1": 3, "g/2 - 2": 1},
        "symbolic factors",
    )
    check(counts[0] == counts[1], "2x2 controls")
    roots = {
        "-sqrt(7)/2 - 5/4": -1.25 - math.sqrt(7) / 2,
        "-5/4 + sqrt(7)/2": -1.25 + math.sqrt(7) / 2,
        "-3/4 - sqrt(2)/2": -0.75 - math.sqrt(2) / 2,
        "-3/4 + sqrt(2)/2": -0.75 + math.sqrt(2) / 2,
        "1/4": 0.25,
        "5/4": 1.25,
    }
    for row, convert, key in [
        (counts[0], float, "g0"),
        (counts[4], roots.__getitem__, "g0_double"),
    ]:
        es = sorted(convert(y) for y, n in row.items() for _ in range(n))
        check(len(es) == 16 and np.max(abs(np.array(es) - four[key])) < 5e-11, key)
    print("2x2: geometry, factors and both 16-state spectra agree")


def main_table(doc, text):
    table = text.split("**第 2 项（`out_4x4.txt`")[1].split("最低激发态在")[0]
    rows = [numbers(line.replace("−", "-")) for line in table.splitlines() if line.startswith("| ")]
    matrix = np.array([row for row in rows if len(row) == 3])
    check(matrix.shape == (8, 3), "main table")
    for key, col in zip(G, matrix.T):
        a = doc["square"][key]
        expected = [a[k] for k in ("E", "e", "Spp", "m2", "Sp0")] + [
            a["gaps"][i] for i in (1, 0, 2)
        ]
        check(np.all(abs(col - expected) <= np.array([5.05e-11] * 2 + [1e-10] * 6)), key)
    print("main 4x4 table: 24 quantities agree")


def other_table(doc, text):
    """Post hoc change of the dimer observable, using the saved covariance only."""
    table = text.split("**开边界基准。**")[1].split("二聚量沿用")[0]
    matrix = np.array(
        [
            numbers(line.replace("−", "-"))
            for line in table.splitlines()
            if line.startswith("| ") and "量" not in line
        ]
    )
    check(matrix.shape == (11, 2), "related benchmark")
    worst = 0.0
    for key, col in zip(G[1:], matrix.T):
        a = doc["square"][key]
        c, d = unpack(a)
        for stride, sites in [(1, (4, 6)), (4, (1, 9))]:
            lo, hi = [PAIRS.index((j, j + stride)) for j in sites]
            weights = np.array(
                [
                    (-1) ** ((i // stride) % 4) / 12
                    if j - i == stride and kind((i, j)) == "edge"
                    else 0
                    for i, j in PAIRS
                ]
            )
            moment, variance = weights @ c, weights @ d @ weights
            check(abs(c[lo] - c[hi]) < 1e-10, "sampled sites")
            expected = [
                a["e"],
                a["Spp"],
                a["m2"],
                moment,
                variance + moment**2,
                variance,
                c[lo],
                d[lo, hi] + c[lo] * c[hi],
                d[lo, hi],
                *a["gaps"][:2],
            ]
            worst = max(worst, max(abs(col - expected)))
    check(worst <= 5.5e-10, "other table")
    print(f"j1j2-edge-crossing: two directions, 11 quantities at each g, max |delta|={worst:.7e}")


def main(path, target):
    doc = json.loads(path.read_text(encoding="utf-8"))
    four_sites(doc["four"], (target / "out_2x2.txt").read_text(encoding="utf-8"))
    corr, bonds = [
        read_table(target / name, b)
        for name, b in (("corr_4x4.csv", False), ("bonds_4x4.csv", True))
    ]
    text = (target / "out_4x4.txt").read_text(encoding="utf-8")
    parts = re.split(r"^===== g = (\S+) =====", text, flags=re.MULTILINE)
    check(parts[1::2] == ["0.00", "0.50", "0.55"], "g values")
    for key, chunk in zip(G, parts[2::2]):
        section(key, doc["square"][key], chunk, corr[key], bonds[key])
    extras(doc, text)
    entries = target.parent.parent / "entries"
    if (entries / "qsl-ed-2x2-4x4-open.md").is_file():
        main_table(doc, (entries / "qsl-ed-2x2-4x4-open.md").read_text(encoding="utf-8"))
    if (entries / "j1j2-edge-crossing.md").is_file():
        other_table(doc, (entries / "j1j2-edge-crossing.md").read_text(encoding="utf-8"))
    print("PASS: CSVs, printed 4x4 physics quantities and controls (method B as distinct levels).")


if __name__ == "__main__":
    main(
        Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "independent.json",
        Path(sys.argv[2]) if len(sys.argv) > 2 else TARGET,
    )
