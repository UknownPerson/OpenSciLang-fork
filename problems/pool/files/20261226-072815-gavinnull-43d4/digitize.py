"""Digitize Han et al. (2021) ESSD Fig. 7 (essd-13-3513-2021-f07.png, 2067x1532 px).
Usage: python digitize.py f07.png > fig7_digitized.txt
y calibration: panel frame lines (a: +100/-100 mm, b: +40/-40 mm), zero line printed as a check.
Markers: binary erosion of each colour mask leaves the filled circles (radius ~8 px) and removes
polylines (~4 px wide). Occluded markers are recovered from the two polyline segments entering
the vertex: the line pixel at x_i -/+ 13..16 px is extrapolated from the neighbouring vertex."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
R, G, B = img[..., 0], img[..., 1], img[..., 2]
H, W = R.shape
masks = {
    'black': (R < 70) & (G < 70) & (B < 70),
    'red': (R > 190) & (G < 90) & (B < 90),
    'blue': (B > 190) & (R < 90) & (G < 90),
    'green': (G > 190) & (R < 120) & (B < 120),
    'cyan': (G > 190) & (B > 190) & (R < 120),
}
rowfrac = masks['black'][:, int(W * 0.1):int(W * 0.95)].mean(axis=1)
groups = []
for y in range(H):
    if rowfrac[y] > 0.8:
        if groups and y - groups[-1][-1] <= 1:
            groups[-1].append(y)
        else:
            groups.append([y])
hl = [float(np.mean(g)) for g in groups]
print('# horizontal lines (px):', [round(v, 1) for v in hl])
YEARS = list(range(2001, 2019))


def disk(r):
    a = np.arange(-r, r + 1) ** 2
    return np.add.outer(a, a) <= r * r


def digitize(color, ytop, ybot, vtop, vbot, legend):
    to_v = lambda y: vtop + (y - ytop) * (vbot - vtop) / (ybot - ytop)
    to_y = lambda v: ytop + (v - vtop) * (ybot - ytop) / (vbot - vtop)
    m = masks[color].copy()
    m[:int(ytop) + 3] = False
    m[int(ybot) - 2:] = False
    m[:, :int(W * 0.075)] = False
    lx, lv = legend
    yy, xx = np.mgrid[0:H, 0:W]
    m &= ~((xx < lx) & (yy > to_y(lv)))  # legend box
    lab, n = ndi.label(ndi.binary_erosion(m, structure=disk(5)))
    blobs = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        blobs.append((xs.mean(), ys.mean(), len(xs)))
    # year x positions from well-formed blobs (spacing ~108 px)
    return m, blobs, to_v, to_y


# x positions of the 18 years: from red panel-a markers (all 18 well separated except 2002)
def year_x(blobs):
    xs = sorted(b[0] for b in blobs if b[2] > 20)
    x0 = xs[0]
    k = np.array([round((x - x0) / 107.9) for x in xs])
    A = np.vstack([np.ones_like(k), k]).T
    c, s = np.linalg.lstsq(A, np.array(xs), rcond=None)[0]
    return [c + s * i for i in range(18)]


def line_y(m, x, yexp, tol=60):
    col = np.nonzero(m[:, int(round(x))])[0]
    col = col[np.abs(col - yexp) < tol]
    if len(col) == 0:
        return None
    # group runs, choose run nearest expected
    runs, cur = [], [col[0]]
    for y in col[1:]:
        if y - cur[-1] <= 1:
            cur.append(y)
        else:
            runs.append(cur)
            cur = [y]
    runs.append(cur)
    c = [np.mean(r) for r in runs]
    return min(c, key=lambda v: abs(v - yexp))


def series(color, ytop, ybot, vtop, vbot, legend, XS):
    m, blobs, to_v, to_y = digitize(color, ytop, ybot, vtop, vbot, legend)
    pts = {}
    for i, x in enumerate(XS):
        cand = [b for b in blobs if abs(b[0] - x) < 6 and b[2] >= 20]
        if cand:
            b = max(cand, key=lambda b: b[2])
            pts[i] = (b[1], 'marker')
    for _ in range(3):
        for i in range(18):
            if i in pts:
                continue
            est = []
            for nb, sgn in ((i - 1, -1), (i + 1, 1)):
                if nb in pts:
                    ynb = pts[nb][0]
                    for d in (13, 14, 15, 16):
                        xd = XS[i] + sgn * d
                        # expected: somewhere between neighbour and anywhere; use wide tolerance
                        yl = line_y(m, xd, ynb + (est[-1] - ynb) if est else ynb, tol=400)
                        if yl is None:
                            continue
                        f = (XS[i] - XS[nb]) / (xd - XS[nb])
                        est.append(ynb + (yl - ynb) * f)
            if len(est) >= 2:
                left = [e for e in est[:4]]
                pts[i] = (float(np.median(est)), f'line(n={len(est)},spread={np.ptp(est):.1f}px)')
    out = []
    for i in range(18):
        if i in pts:
            out.append((YEARS[i], to_v(pts[i][0]), pts[i][1]))
        else:
            out.append((YEARS[i], None, 'missing'))
    return out


ya_top, ya_zero, ya_bot, yb_top, yb_bot = hl[0], hl[1], hl[2], hl[3], hl[4]
print(f'# panel a zero line check: frame midpoint {0.5*(ya_top+ya_bot):.2f} px vs zero line {ya_zero:.2f} px')
_, rb, _, _ = digitize('red', ya_top, ya_bot, 100, -100, (460, -55))
XS = year_x(rb)
print('# year x (px):', [round(x, 1) for x in XS])
specs = [('a', 'black', 'Entire'), ('a', 'red', 'West'), ('a', 'blue', 'East'),
         ('b', 'green', 'Spring'), ('b', 'blue', 'Summer'), ('b', 'red', 'Autumn'), ('b', 'cyan', 'Winter')]
for panel, color, name in specs:
    if panel == 'a':
        s = series(color, ya_top, ya_bot, 100, -100, (460, -55), XS)
    else:
        s = series(color, yb_top, yb_bot, 40, -40, (700, -18), XS)
    for yr, v, how in s:
        print(f'{name}\t{yr}\t{"nan" if v is None else f"{v:.2f}"}\t{how}')
