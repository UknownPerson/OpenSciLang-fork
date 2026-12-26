"""Page-specific cross-checks on the pinned PDFs. dainuofei, CC BY 4.0.
No PDF, vector curve, or table is bundled. Coordinates are in PDF points.
"""

from itertools import pairwise, product

import numpy as np
import pymupdf
from modes import CMB, R, kernels


def words(page):
    return sorted(
        [(x, y, t) for x, y, _, _, t, *_ in page.get_text("words")], key=lambda v: (v[1], v[0])
    )


def row(words, y):
    return sorted([(x, t) for x, h, t in words if abs(y - h) < 2])


def frequencies(doc, q):
    names = [
        "1S11",
        "1S12",
        "1S13",
        "1S14",
        "1S15",
        "1S16",
        "2S14",
        "2S15",
        "2S16",
        "2S25",
        "3S25",
        "3S26",
    ]
    prem = [float(t) for x, y, t in words(doc[2]) if 355 < x < 357 and 625 < y < 730]
    table = dict(zip(names, prem, strict=True))
    diffs = {o.name: o.f - table[o.name] for o in q.sol if o.name in table}
    print("KDR13 Table 2, computed minus PREM (not observed frequencies), µHz")
    for name, d in diffs.items():
        print(name, round(d, 6))
    assert len(diffs) == 8 and max(abs(v) for v in diffs.values()) < 0.1


def curves(doc, q):
    paths = doc[2].get_drawings()
    hh = np.arange(10, 851, 5)
    print("KDR17 Fig. S3, density curve relative L2 mismatch after positive rescaling, s=0,2")
    sol = {o.name: o for o in q.sol}
    for n, name in enumerate(("1S12", "2S16", "2S17", "2S25", "3S26")):
        curve = paths[6 + 9 * n]
        assert (
            curve["color"][0] > 0.7
            and max(curve["color"][1:]) < 0.1
            and all(line[0] == "l" for line in curve["items"])
        )
        nodes = curve["items"]
        pts = np.array([list(a[1]) for a in nodes] + [list(nodes[-1][2])])
        h = (pts[0, 1] - pts[:, 1]) * R / (pts[0, 1] - pts[-1, 1]) - CMB
        assert np.min(np.diff(h)) >= -0.001 and min(abs(h)) < 0.01
        x = np.interp(hh, h, pts[:, 0] - pts[0, 0])
        err = []
        for s in (0, 2):
            k = np.interp(hh, q.h, kernels(sol[name], s)[0][2])
            scale = (k @ x) / (k @ k)
            assert scale > 0
            err.append(np.linalg.norm(x - scale * k) / np.linalg.norm(x))
        print(name, np.round(err, 6))
        assert max(err) < 0.06


def koelemeijer(doc, q):
    w = words(doc[16])
    bounds = [50, 90, 180, 280, 330, 370, 405, 480, 540]
    tables = {}
    for n, (low, high) in enumerate([(119, 309), (423, 613)], 3):
        rows = []
        for x, y, t in w:
            if not (x < 60 and low < y < high and t.endswith("km")):
                continue
            cells = row(w, y)
            items = [
                "".join(v for u, v in cells if a <= u < b and v != "–").removesuffix("km")
                for a, b in pairwise(bounds)
            ]
            rows.append([float(a) if a != "-" else np.nan for a in items])
        a = np.array(rows)
        assert a.shape == (14, 8)
        tables[n] = a
        print("KDR17 Table", n, "start end lift Rlow RLL RSR P L2")
        print(a)
        assert np.array_equal(a[-8:, 2], np.repeat([100, 200], 4))
        assert np.all(a[-8:, 1] - a[-8:, 0] == 391) and np.all(a[-8:, 1] + a[-8:, 2] == 2891)
        assert np.all(a[-8:, 3] == np.tile([0.3, -1, -2, -4], 2))
        for lift in (100, 200):
            t = a[a[:, 2] == lift]
            print("Lift, P range, L2 spread relative to min, ΔP & relative ΔL2 for -2 vs +0.3")
            print(
                lift,
                [t[:, 6].min(), t[:, 6].max()],
                np.ptp(t[:, 7]) / min(t[:, 7]),
                t[2, 6] - t[0, 6],
                t[2, 7] / t[0, 7] - 1,
            )
    # Eq. (2)-(4), assuming the printed real-component convention for t=-2,...,2.
    select = (q.s == 2) & (q.names == "2S16")
    e = q.err[select]
    hit = np.array(list(product((0, 1), repeat=5)), float)

    def probability(shift):
        wt = 1 / (e + shift * (2 * hit - 1))
        return np.sum(hit * wt, axis=1) / np.sum(wt, axis=1)

    p = probability(0)
    pmin, pmax = probability(0.005), probability(-0.005)
    print("Hit patterns [0 Re1 Im1 Re2 Im2] possible for each rounded P")
    for v in [0.86, 0.64]:
        keep = (pmin < v + 0.005) & (pmax >= v - 0.005)
        print(
            "P, number for exact file e, allowing e ±.005", v, np.sum(abs(p - v) < 0.005), sum(keep)
        )
        for mask, point, lower, upper in zip(
            hit[keep], p[keep], pmin[keep], pmax[keep], strict=True
        ):
            print(mask.astype(int), np.round([point, lower, upper], 7))
    return tables


def richards(doc):
    w = words(doc[8])
    s3 = {}
    for _x, y, t in w:
        if t not in ("S10", "F10V1", "F10V2") or y < 430:
            continue
        r = [v for u, v in row(w, y)]
        assert len(r) == 9
        s3[r[0], r[1]] = np.array(r[2:], float)
    assert len(s3) == 15
    print("Richards Table S3, model viscosity R(LUM to LLM) d(ULM,LLM) in %")
    for key, v in s3.items():
        print(*key, v)
    a = np.stack(list(s3.values()))
    ulm, llm = a[:, -2] <= 0.2, a[:, -1] >= 0.8
    print("ULM<=.2%, LLM>=.8%, both", sum(ulm), sum(llm), sum(ulm & llm))
    assert sum(llm) == 12 and sum(ulm) == 13
    assert np.allclose(s3["TX2011", "F10V1"], [0.2, 0.2, 0, 0.4, 0.1, 0, 1])
    w = words(doc[14])
    changes = []
    print("Richards Table S4, relative changes Δ/T (TC vs T), 4 metrics in table order")
    for x, y, t in w:
        if not (470 < y < 550 and x < 110 and (t, "S10") in s3):
            continue
        scores = np.array([float(v) for u, v in row(w, y) if u > 140]).reshape(4, 2)
        pct = 100 * (scores[:, 1] / scores[:, 0] - 1)
        changes.append(pct)
        print(t, np.round(pct, 3))
    assert len(changes) == 5
    print("Numbers improved", np.sum(np.array(changes) < 0, axis=0))


def check(root, q):
    with pymupdf.open(root / "k13.pdf") as d:
        frequencies(d, q)
    with pymupdf.open(root / "pmcsup.pdf") as d:
        curves(d, q)
        return koelemeijer(d, q)


def check_richards(root):
    with pymupdf.open(root / "richsup.pdf") as d:
        richards(d)
