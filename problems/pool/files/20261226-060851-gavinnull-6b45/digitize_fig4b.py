"""Digitize Fig. 4(b) of Makar et al. (2021, ACP 21, 12291-12316, p. 12300).

Usage: python digitize_fig4b.py acp-21-12291-2021.pdf > fig4b_points.txt
Needs PyMuPDF, Pillow, NumPy. Reads the embedded raster of page 10 (largest image),
calibrates the axes from the light-gray gridlines, and prints the marker centre of
every series at each 0.5 m height as: series z_m K_m2s-1 run_width_px.
"""
import sys

import fitz
import numpy as np
from PIL import Image

doc = fitz.open(sys.argv[1])
page = doc[9]
xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
pix = fitz.Pixmap(doc, xref)
img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
a = np.asarray(img).astype(int)

# axis calibration from gridlines of panel (b) (x > 1100 px)
sub = a[:, 1100:]
gray = (abs(sub[..., 0] - sub[..., 1]) < 8) & (abs(sub[..., 1] - sub[..., 2]) < 8) \
    & (sub[..., 0] > 190) & (sub[..., 0] < 240)
rows = np.where(gray.sum(axis=1) > 300)[0]
cols = np.where(gray.sum(axis=0) > 250)[0] + 1100
print("# gridline rows px:", rows.tolist())
print("# gridline cols px:", cols.tolist())
# rows 601.5 (z=0) ... 37.5 (z=30): 18.8 px/m ; cols 1365.5 (K=10) ... 2035.5 (K=60): 13.4 px per m2/s
X0, SX, Y0, SY = 1231.5, 13.4, 601.5, 18.8
print(f"# calibration: x = {X0} + {SX}*K ; y = {Y0} - {SY}*z")

series = {  # RGB sampled at marker centres
    "cars": ((237, 122, 43), 45, 6, 14),
    "mid": ((163, 163, 163), 45, 6, 14),
    "trucks": ((252, 192, 10), 45, 6, 14),
    "combined": ((91, 155, 213), 60, 5, 16),
}
for name, (rgb, tol, mincnt, maxw) in series.items():
    m = np.abs(a - np.array(rgb)).sum(axis=2) < tol
    m[:, :1180] = False
    m[50:220, 1560:1960] = False  # legend box
    for i in range(1, 61):
        z = 0.5 * i
        y = int(round(Y0 - SY * z))
        cnt = m[y - 4:y + 5].sum(axis=0)
        xs = np.where(cnt >= mincnt)[0]
        if len(xs) == 0:
            continue
        for r in np.split(xs, np.where(np.diff(xs) > 2)[0] + 1):
            if 5 <= len(r) <= maxw:
                xc = (r * cnt[r]).sum() / cnt[r].sum()
                print("%s %.1f %.3f %d" % (name, z, (xc - X0) / SX, len(r)))
