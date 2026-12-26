"""Independent digitization of Fig. 5a-c of arXiv:2607.08003v1 (p. 10).

Usage: python digitize_fig5.py paper.pdf
Needs PyMuPDF, numpy, Pillow. Reads the Fig. 5 raster (image xref 80 with
soft mask 81, 1377x1095 px, about 220 ppi), composites it on white, calibrates
each y axis from its tick marks and reports bar/segment boundaries in percent.
Boundary = darkness-weighted centre of the outline/antialiased rows between
two fill runs (or between the last fill run and the white background).
"""
import sys
import hashlib
import fitz
import numpy as np

doc = fitz.open(sys.argv[1])
print("pdf sha256", hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())
pix = fitz.Pixmap(doc, 80)
print("raster", pix.width, pix.height, "samples sha256", hashlib.sha256(pix.samples).hexdigest())
rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(float)
m = fitz.Pixmap(doc, 81)
al = np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width).astype(float)[:, :, None] / 255
a = (rgb * al + 255 * (1 - al)).round().astype(int)
S = a.sum(axis=2)


def cls(y, x):
    r, g, b = a[y, x]
    s = r + g + b
    if s > 690: return "w"
    if s < 150: return "k"
    if b > 150 and r < 80: return "B"
    if g > 150 and r < 180 and b < 120: return "G"
    if r > 180 and g < 80: return "R"
    if abs(r - g) < 20 and abs(g - b) < 20 and s < 300: return "D"  # dark-grey fill
    return "?"


def ticks(ax, y0, y1):
    rows = [y for y in range(y0, y1) if (S[y, ax - 6:ax - 1] < 300).all()]
    groups = []
    for y in rows:
        if groups and y == groups[-1][-1] + 1: groups[-1].append(y)
        else: groups.append([y])
    return [sum(y * (765 - S[y, ax - 3]) for y in g) / sum(765 - S[y, ax - 3] for y in g) for g in groups]


def column(x, ytop, ybase):
    runs = []
    for y in range(ybase - 2, ytop, -1):
        c = cls(y, x)
        if runs and runs[-1][0] == c: runs[-1][2] = y
        else: runs.append([c, y, y])  # class, bottom row, top row
    out, fills = [], []
    for i, r in enumerate(runs):
        if r[0] == "w" and r[1] - r[2] >= 5:
            runs = runs[:i + 1]; break
    idx = [i for i, r in enumerate(runs) if r[0] in "BGRD" and r[1] - r[2] >= 2]
    for j, i in enumerate(idx):
        nxt = idx[j + 1] if j + 1 < len(idx) else len(runs) - 1
        between = [y for r in runs[i + 1:nxt] for y in range(r[1], r[2] - 1, -1)]
        if between:
            w = [765 - S[y, x] for y in between]
            yb = sum(y * wi for y, wi in zip(between, w)) / sum(w)
        else:
            yb = runs[i][2] - 0.5
        out.append((runs[i][0], yb))
    return out


panels = {"5a": (132, 638, 60, 480), "5b": (770, 1273, 60, 480), "5c": (127, 630, 605, 1025)}
tops = {"5a": 50, "5b": 120, "5c": 40}
labels = {"5a": ["4:1", "3:1", "2:1", "1:1"], "5b": ["4:1", "3:1", "2:1", "1:1"], "5c": ["HCO3-", "PO4^3-", "Cl-"]}
for name, (xl, xr, y0, y1) in panels.items():
    t = ticks(xl, y0, y1)
    ybase, ytop = max(t), min(t)
    scale = (ybase - ytop) / tops[name]
    print(f"\n{name}: ticks {[round(float(v), 2) for v in t]} baseline {ybase:.2f} px, {scale:.4f} px per pp")
    yb = int(round(ybase)) - 4
    cols = [x for x in range(xl + 4, xr - 4) if cls(yb, x) != "w"]
    spans = []
    for x in cols:
        if spans and x == spans[-1][1] + 1: spans[-1][1] = x
        else: spans.append([x, x])
    spans = [s for s in spans if s[1] - s[0] > 6]
    for lab, (s, e) in zip(labels[name], spans):
        for side, xc in (("left", s + 12), ("right", e - 12)):
            bnds = column(xc, int(ytop) - 3, int(round(ybase)))
            cum = [(c, (ybase - y) / scale) for c, y in bnds]
            segs, prev = [], 0.0
            for c, v in cum:
                segs.append(f"{c}={v - prev:.2f}")
                prev = v
            print(f"  {lab:7s} {side:5s} x={xc}: cumulative {[f'{c}:{v:.2f}' for c, v in cum]}  segments {segs}")
