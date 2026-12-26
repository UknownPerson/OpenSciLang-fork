"""West/East (90 E) share of the TP mask in Han et al. (2021) Fig. 3 (essd-13-3513-2021-f03.png).
Usage: python fig3_area.py f03.png
Assumes the map is a plain lon-lat (equirectangular) plot; calibrates lon/lat from the frame tick marks."""
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
dark = (R < 90) & (G < 90) & (B < 90) & (abs(R - G) < 20) & (abs(G - B) < 20)
# frame: long dark vertical / horizontal lines
colfrac = dark.mean(axis=0)
rowfrac = dark.mean(axis=1)
vcols = [x for x in range(W) if colfrac[x] > 0.8]
hrows = [y for y in range(H) if rowfrac[y] > 0.6]
print('vertical frame cols', vcols[:3], vcols[-3:], 'horizontal frame rows', hrows[:3], hrows[-3:])
xl, xr = min(vcols), [x for x in vcols if x < W * 0.92][-1]
yt, yb = min(hrows), max(hrows)
# bottom-frame tick marks (short dark vertical runs just above bottom frame)
band = dark[yb - 14:yb - 4, xl + 4:xr - 3].mean(axis=0)
ticks = []
for i, v in enumerate(band):
    if v > 0.8:
        x = i + xl + 4
        if ticks and x - ticks[-1][-1] <= 1:
            ticks[-1].append(x)
        else:
            ticks.append([x])
tx = [np.mean(t) for t in ticks]
print('lon tick x (px):', [round(t, 1) for t in tx])  # expect 75,80,...,100 E
lons = 75 + 5 * np.arange(len(tx))
a, b = np.polyfit(tx, lons, 1)
band = dark[yt + 4:yb - 4, xl + 4:xl + 14].mean(axis=1)
ticks = []
for i, v in enumerate(band):
    if v > 0.8:
        y = i + yt + 4
        if ticks and y - ticks[-1][-1] <= 1:
            ticks[-1].append(y)
        else:
            ticks.append([y])
ty = [np.mean(t) for t in ticks]
print('lat tick y (px):', [round(t, 1) for t in ty])  # expect 40,35,30,25 N
lats = 40 - 5 * np.arange(len(ty))
c, d = np.polyfit(ty, lats, 1)
print(f'lon = {a:.5f} x + {b:.3f}; lat = {c:.5f} y + {d:.3f}; deg/px lon {a:.5f}, lat {-c:.5f}')

sat = im.max(axis=2) - im.min(axis=2)
mask = (sat > 60)
mask[:yt + 3] = False
mask[yb - 2:] = False
mask[:, :xl + 3] = False
mask[:, xr - 2:] = False
ys, xs = np.nonzero(mask)
lon = a * xs + b
lat = c * ys + d
w = np.cos(np.radians(lat))
west = lon < 90
px_area = abs(a * c) * (111.195 ** 2)  # km2 per image pixel at equator
print(f'mask pixels: {len(xs)}; lon range {lon.min():.2f}-{lon.max():.2f}, lat range {lat.min():.2f}-{lat.max():.2f}')
print(f'pixel-count share west of 90E: {west.mean():.3f}')
print(f'area-weighted share west of 90E: {w[west].sum() / w.sum():.3f}')
print(f'total area ~ {w.sum() * px_area / 1e6:.3f} million km2 (west {w[west].sum() * px_area / 1e6:.3f}, east {w[~west].sum() * px_area / 1e6:.3f})')
order = np.argsort(lon)
cum = np.cumsum(w[order]) / w.sum()
print(f'longitude splitting area 50/50: {lon[order][np.searchsorted(cum, 0.5)]:.2f} E')
