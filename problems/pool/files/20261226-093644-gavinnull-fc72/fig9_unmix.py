# Fig. 9 (e), 1.00 m: locate the KG-NLNN (green, drawn last) and SA-NLNN (blue, underneath) lines by unmixing
# each pixel into white + a*blue + b*green. Needs Pillow and numpy.
# Usage: python fig9_unmix.py hess-30-2973-2026-f09.png   (full-size PNG from the article page, 1836x679)
import sys
import numpy as np
from PIL import Image
A = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
print("size", A.shape[1], A.shape[0])
def gridrow(r0, r1, x0=1500, x1=1700):   # darkness-weighted centre of a horizontal gridline (no curves here)
    d = 255 - A[r0:r1, x0:x1].mean(axis=(1, 2)); d -= d.min(); return (d * np.arange(r0, r1)).sum() / d.sum()
Y2, Y1 = gridrow(229, 241), gridrow(423, 436)
print("gridlines RMSE=2 row %.2f, RMSE=1 row %.2f, %.1f px per 1 %%" % (Y2, Y1, Y1 - Y2))
rm = lambda r: 1 + (Y1 - r) / (Y1 - Y2)
SA, KG = np.array([104, 200, 240.]), np.array([139, 184, 79.])   # legend colours
M = np.stack([SA - 255, KG - 255], 1)
GRID = {1192, 1193, 1269, 1270, 1423, 1424, 1540, 1541, 1617, 1618, 1773, 1774}
def col(x, r0, r1):
    P = A[r0:r1, x]; rows = np.arange(r0, r1)
    a = np.clip(np.linalg.lstsq(M, (P - 255).T, rcond=None)[0].T, 0, 1.2)
    a[P[:, 0] > P[:, 1] + 5] = 0                                                  # LSTM red/orange
    a[(abs(P[:, 0] - P[:, 1]) < 8) & (abs(P[:, 1] - P[:, 2]) < 8)] = 0          # grey/white
    b, g = a[:, 0].sum(), a[:, 1].sum(); gc = (a[:, 1] * rows).sum() / max(g, 1e-9)
    return b, g, gc, a[rows < gc, 0].sum()
def run(name, xs, r0, r1):
    return name, np.array([(x,) + col(x, r0, r1) for x in xs if x not in GRID])
# line widths (vertical px) where lines are isolated, panel (d)
for name, r in (run("SA isolated, panel d", range(1380, 1411), 360, 400), run("KG isolated, panel d", range(1300, 1381), 395, 460)):
    print("%s: vertical width %.2f px" % (name, r[:, 1 + (name[:2] == "KG")].mean()))
for tick, xtick, sides, r0, r1, mae in (("1 d", 1540.5, [range(1542, 1562)], 522, 560, 0.422),
                                         ("3 d", 1617.5, [range(1600, 1617), range(1619, 1636)], 488, 525, 0.641)):
    est = []
    for xs in sides:
        _, r = run(tick, xs, r0, r1); p = np.polyfit(r[:, 0], r[:, 3], 1)
        est.append((np.polyval(p, xtick), r[:, 1].mean(), r[:, 4].mean()))
    gc, b, up = np.mean(est, axis=0)
    print("%s: KG centre row %.2f -> RMSE %.4f; visible blue %.2f px below / %.2f px above KG centre;"
          " SA centre ~ KG centre + %.2f px -> RMSE %.4f; Table 2 SA-NLNN MAE %.3f (KG-centre bound is %.1f px below it)"
          % (tick, gc, rm(gc), b - up, up, b - up, rm(gc + b - up), mae, (mae - rm(gc)) * (Y1 - Y2)))
