"""Independent check of the two-gap model in Gupta et al., Front. Phys. 8:2 (2020),
doi:10.3389/fphy.2020.00002 (CC BY 4.0).

Part 1 solves Eqs. (8), (10) with the printed parameters and evaluates Eq. (9)+(14).
Part 2 reads Figs. 5, 6, 8 from the published PDF at pixel level (embedded raster
images; axis calibration from detected tick positions) and compares.

Usage: python check_gupta2020.py PAPER.pdf
Needs: scipy, numpy, pillow, pymupdf.
"""
import io
import math
import sys

import fitz
import numpy as np
from PIL import Image
from scipy.integrate import quad
from scipy.optimize import brentq, fsolve

KB = 0.08617333  # meV/K
WD = 37.0        # meV (Sec. 4.1)
L11, L22, L12 = 0.368, 0.315, 0.01
LAB, LABC = 18.9, 3.0  # lambda^-2(0) in um^-2 for lambda_ab, lambda_ab,c (Sec. 4.1)
W_PRINTED = (0.42, 0.85)


# ---------------- Part 1: model ----------------
def I(d, T, wd=WD):
    if T == 0:
        return math.asinh(wd / d)
    f = lambda E: math.tanh(math.hypot(E, d) / (2 * KB * T)) / math.hypot(E, d)
    return quad(f, 0, wd, limit=200)[0]


def gaps(T, guess=(5.2, 3.5)):
    def F(x):
        d1, d2 = abs(x[0]) + 1e-12, abs(x[1]) + 1e-12
        i1, i2 = I(d1, T), I(d2, T)
        return [L11 * d1 * i1 + L12 * d2 * i2 - d1, L12 * d1 * i1 + L22 * d2 * i2 - d2]
    s = fsolve(F, guess, xtol=1e-12)
    return abs(s[0]), abs(s[1])


def tc(l11=L11, l22=L22, l12=L12, wd=WD):
    eta = (l11 + l22) / 2 + math.sqrt(((l11 - l22) / 2) ** 2 + l12 ** 2)
    L = lambda T: quad(lambda E: math.tanh(E / (2 * KB * T)) / E, 0, wd, limit=200)[0]
    return brentq(lambda T: eta * L(T) - 1, 5, 60), (eta - l11) / l12


def rho(d, T):  # Eq. (10)
    a = 2 * KB * T
    f = lambda e: 1 / math.cosh(min(math.hypot(e, d) / a, 350)) ** 2
    return 1 - quad(f, 0, 60 * a + 10 * d, limit=200)[0] / a


def gamma(r1, r2, w):  # Eq. (9) inserted in Eq. (14)
    return (LAB / LABC) * (w[0] * r1 + (1 - w[0]) * r2) / (w[1] * r1 + (1 - w[1]) * r2)


# ---------------- Part 2: figure readout ----------------
def page_image(doc, pno):
    xref = doc[pno].get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.asarray(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")).astype(int)


def mask(a, kind):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return {
        "magenta": (R > 180) & (G < 120) & (B > 180),
        "blue": (R < 90) & (G < 90) & (B > 170),
        "red": (R > 180) & (G < 90) & (B < 90),
        "black": ((R + G + B) < 240) & (a.max(2) - a.min(2) < 40),
    }[kind]


def lin(p0, v0, p1, v1):
    return lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0)


def read(a, kind, xpix, Y, y0, y1):
    m = mask(a, kind)
    ys = [y for x in range(xpix - 2, xpix + 3) for y in range(y0, y1) if m[y, x]]
    return float(np.median([Y(y) for y in ys])) if ys else None


def curve_end(a, kind, X, Y, x0, x1, y0, y1):
    m = mask(a, kind)[y0:y1, x0:x1]
    c = np.where(m.any(0))[0].max()
    return X(x0 + c), Y(float(np.median(np.where(m[:, c])[0] + y0)))


def main(pdf):
    print("== Part 1: printed parameters (Sec. 4.1) ==")
    for name, w in (("printed omega (0.42, 0.85)", W_PRINTED),):
        lo = (LAB / LABC) * min(w[0] / w[1], (1 - w[0]) / (1 - w[1]))
        print(f"  {name}: gamma >= {lo:.5f} for all rho1, rho2 >= 0 (1323/425 = {1323/425:.5f}); gamma(0) = {LAB/LABC:.2f}")
    d0 = gaps(0)
    Tc, r = tc()
    print(f"  Delta1(0)={d0[0]:.4f} meV, Delta2(0)={d0[1]:.4f} meV, model Tc={Tc:.3f} K, Delta2/Delta1(Tc-)={r:.4f}")
    print(f"  2Delta/kTc at 33.7 K: {2*d0[0]/(KB*33.7):.3f}, {2*d0[1]/(KB*33.7):.3f} (paper 3.58, 2.41)")
    for l11, l22, l12, wd in [(0.3685, 0.3155, 0.015, 37.5), (0.3675, 0.3145, 0.005, 36.5)]:
        print(f"  Tc with L11={l11}, L22={l22}, L12={l12}, wD={wd}: {tc(l11, l22, l12, wd)[0]:.3f} K")

    doc = fitz.open(pdf)
    print("\n== Part 2: figure readout ==")
    a5 = page_image(doc, 5)   # Fig. 5
    X5 = lin(173, 0, 939, 30)
    Y5A, Y5B = lin(866.5, 0, 103, 20), lin(1814.5, 0, 1075.75, 3)
    xs = [int(round(173 + T * 766 / 30)) for T in (0.5, 2, 3)]
    w_fig, icpt = [], []
    for lab, Y, y0, y1 in (("5A lambda_ab^-2", Y5A, 12, 870), ("5B lambda_ab,c^-2", Y5B, 958, 1815)):
        m = np.median([read(a5, "magenta", x, Y, y0, y1) for x in xs])
        b = np.median([read(a5, "blue", x, Y, y0, y1) for x in xs])
        w_fig.append(m / (m + b))
        icpt.append((float(m), float(b)))
        print(f"  Fig {lab} at T->0: Delta1 part {m:.3f}, Delta2 part {b:.3f}, sum {m+b:.3f} um^-2, omega = {m/(m+b):.3f}")
    w_fig = (round(float(w_fig[0]), 3), round(float(w_fig[1]), 3))

    a6 = page_image(doc, 6)   # Fig. 6A gaps
    X6, Y6 = lin(219, 0, 1095.5, 30), lin(606.5, 2, 318, 4)
    print(f"  Fig 6A Delta1 curve reaches zero at T = {curve_end(a6, 'red', X6, Y6, 221, 1238, 34, 892)[0]:.2f} K")

    a8 = page_image(doc, 7)   # Fig. 8A
    X8, Y8 = lin(159, 0, 1035.5, 30), lin(740.5, 2, 207.5, 6)
    Te, ge = curve_end(a8, "black", X8, Y8, 175, 1165, 30, 850)
    print(f"  Fig 8A model curve ends at T = {Te:.2f} K, gamma = {ge:.3f}")
    ys, xs = np.where(mask(a8, "red")[:900, 1120:])  # rightmost red marker, panel A only
    cx, cy = 1120 + (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    print(f"  Fig 8A rightmost red point: centre px ({cx:.1f}, {cy:.1f}) -> T = {X8(cx):.2f} K, gamma = {Y8(cy):.3f}")
    for x in (int(round(cx)) - 1, int(round(cx))):  # error-bar column and its neighbour
        nw = a8[:900, x].sum(1) < 600
        edges = np.flatnonzero(np.diff(np.r_[0, nw.astype(int), 0]))
        runs = [(int(s), int(e) - 1) for s, e in zip(edges[::2], edges[1::2])]
        print(f"  column {x}: non-white runs (rows) {runs} -> gamma {[(round(Y8(e), 2), round(Y8(s), 2)) for s, e in runs]}")
    row8 = lin(2, 740.5, 6, 207.5)  # gamma -> pixel row
    for k, w in (("printed", W_PRINTED), ("Fig.5", w_fig)):
        v = gamma(1, r * r, w)
        y = int(round(row8(v)))
        print(f"  gamma(Tc-) {k} omega {v:.3f} -> row {y}, error-bar pixel RGB {tuple(int(c) for c in a8[y, int(round(cx))])}")
    print(f"\n  omega from Fig. 5 used below: {w_fig}")
    print("  T(K)  D1(model) D1(Fig6A) D2(model) D2(Fig6A)  g(printed) g(omega Fig5) g(Fig5 icpt) g(Fig8A curve)")
    g = d0
    dev_p, dev_f, dev_i = [], [], []
    for T in [11, 15, 19, 21, 23, 25, 27, 29, 31, 32]:
        g = gaps(T, guess=g)
        r1, r2 = rho(g[0], T), rho(g[1], T)
        x6 = int(round(219 + T * 876.5 / 30))
        x8 = int(round(159 + T * 876.5 / 30))
        f1 = read(a6, "red", x6, Y6, 34, 892)
        f2 = read(a6, "black", x6, Y6, 34, 892)
        gp, gf, g8 = gamma(r1, r2, W_PRINTED), gamma(r1, r2, w_fig), read(a8, "black", x8, Y8, 30, 850)
        gi = (icpt[0][0] * r1 + icpt[0][1] * r2) / (icpt[1][0] * r1 + icpt[1][1] * r2)  # Fig. 5 intercepts as read
        dev_p.append(gp - g8)
        dev_f.append(gf - g8)
        dev_i.append(gi - g8)
        print(f"  {T:4.0f} {g[0]:9.3f} {f1:9.3f} {g[1]:9.3f} {f2:9.3f} {gp:11.3f} {gf:13.3f} {gi:12.3f} {g8:14.3f}")
    rms = lambda v: math.sqrt(sum(x * x for x in v) / len(v))
    print(f"  RMS(model - Fig8A curve): printed omega {rms(dev_p):.4f}; Fig.5 omega with printed 18.9/3.0 {rms(dev_f):.4f}; "
          f"Fig.5 intercepts {rms(dev_i):.4f}")
    gti = (icpt[0][0] + icpt[0][1] * r * r) / (icpt[1][0] + icpt[1][1] * r * r)
    loi = min(icpt[0][0] / icpt[1][0], icpt[0][1] / icpt[1][1])
    print(f"  gamma(Tc-) with Fig.5 intercepts: {gti:.4f}; lower bound with Fig.5 intercepts: {loi:.4f}")
    print(f"  gamma(Tc-) analytic: printed {gamma(1, r*r, W_PRINTED):.4f}; Fig.5 omega {gamma(1, r*r, w_fig):.4f}")
    lo = (LAB / LABC) * min(w_fig[0] / w_fig[1], (1 - w_fig[0]) / (1 - w_fig[1]))
    print(f"  lower bound with Fig.5 omega: {lo:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
