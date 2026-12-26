"""Rough reading of Fig. 4c box-plot extremes (essd-13-3239-2021-f04-web.png).
Frame of panel c located beforehand: x 227..2039, y 1853 (R=1) .. 2347 (R=0), web PNG 2067x2451.
For each coloured box (contiguous run of columns with saturated pixels) report the top and bottom
of the coloured ink (upper/lower whisker ends) in R units.  Usage: python fig4_whiskers.py PNG"""
import sys

import numpy as np
from PIL import Image

L, R, T, B = 227, 2039, 1853, 2347
im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)[T + 2:B - 1, L + 3:R - 2]
sat = (im.max(2) - im.min(2)) > 60
colhas = sat.sum(0) > 0
runs, start = [], None
for x, v in enumerate(colhas):
    if v and start is None:
        start = x
    if not v and start is not None:
        runs.append((start, x - 1))
        start = None
toR = lambda y: 1 - (y + 2) / (B - T)
months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# legend colours sampled from the panel-c legend squares
ref = {"NEM": (22, 187, 99), "NCM": (240, 132, 57), "SCM": (40, 189, 247),
       "SWH": (45, 46, 255), "NWA": (145, 78, 35), "QTP": (255, 29, 29)}
names = list(ref)
refa = np.array([ref[n] for n in names])
dist = np.sqrt(((im[:, :, None, :] - refa[None, None]) ** 2).sum(3))
cls = np.where(sat & (dist.min(2) < 60), dist.argmin(2), -1)
print("month runs found:", len(runs))
below, tops = 0, {}
for k, (a, b) in enumerate(runs):
    line = []
    for j, n in enumerate(names):
        ys = np.nonzero((cls[:, a:b + 1] == j).any(1))[0]
        top = toR(ys.min())
        tops[(months[k], n)] = top
        below += top < 0.64
        line.append(f"{n} {top:.2f}{'*' if top < 0.64 else ''}")
    print(months[k], " ".join(line))
print(f"region-months whose highest plotted R (upper whisker end) is below 0.64: {below} of {len(tops)}  (* marks them)")
low = sorted((v, k) for k, v in tops.items() if v < 0.64)
print("unrounded tops below 0.64:", ", ".join(f"{m} {n} {v:.4f}" for v, (m, n) in low))
print(f"unrounded tops <= 0.610: {sum(v <= 0.61 for v, _ in low)}; < 0.615 (display 0.61 or lower): "
      f"{sum(v < 0.615 for v, _ in low)}; one pixel = {1 / (B - T):.4f} R")
