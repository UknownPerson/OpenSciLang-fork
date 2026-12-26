"""Digitize Figs. 6-8 of Guinaldo et al. (2023, Ocean Sci. 19, 629-647).

Input: the embedded raster images extracted from the publisher PDF
(page 10 image 0 = Fig. 6 EC, page 10 image 1 = Fig. 7 BB, page 11 image 0 = Fig. 8 NWM).
Axis calibration uses the pixel rows of the grey grid lines (found separately) and the
tick labels read from the figures. Black pixels (all RGB channels < 70) are the black curves.

Outputs per figure:
  mean of the black curve in panel (a) (CTL net air-sea flux, W m-2)
  mean of the black curve in panel (b) (CTL-CLIM anomaly, W m-2)
  end value of the dashed curve in panel (c) (cumulative air-sea flux term, deg C)
  end value of the black curve in panel (d) (cumulative CTL-CLIM term, deg C)
Usage: python digitize_fig678.py FIG6.png FIG7.png FIG8.png
"""
import sys
import numpy as np
from PIL import Image

# (row of grid line A, value A, row of grid line B, value B), box rows (top, bottom)
CAL = {
    "EC (Fig. 6)": dict(
        a=(188.5, 200, 471.0, 0, 78, 561.5), b=(753.5, 100, 1141.5, -200, 658, 1141.5),
        c=(1285.5, 10, 1650.5, -5, 1238, 1721.5), d=(1863.5, 4, 2265.5, 0, 1818, 2301.5),
        h=None),
    "BB (Fig. 7)": dict(
        a=(178.5, 200, 513.0, 0, 78, 561.5), b=(781.0, 100, 1060.5, -100, 658, 1141.5),
        c=(1275.0, 20, 1616.0, -10, 1238, 1721.5), d=(1866.5, 8, 2259.0, 0, 1818, 2301.5),
        h=11.0),
    "NWM (Fig. 8)": dict(
        a=(235.0, 100, 475.0, -100, 77.5, 556), b=(663.0, 200, 1031.0, -100, 652, 1130.5),
        c=(1244.0, 20, 1621.0, -10, 1226, 1705), d=(1829.0, 15, 2255.5, 0, 1800.5, 2279),
        h=12.5),
}
LEGEND_A = (1395, 180)  # legend box in panel (a): x >= 1395 and row <= 180 is excluded


def val(cal, y):
    y1, v1, y2, v2 = cal[:4]
    return v1 + (y - y1) * (v2 - v1) / (y2 - y1)


def black(img):
    return (img.max(axis=2) < 70)


def curve_columns(mask, top, bot, xlo=None, legend=False):
    """Return {x: midpoint row of black pixels} inside the panel box."""
    out = {}
    t, b = int(top) + 5, int(bot) - 5
    for x in range(mask.shape[1]):
        ys = np.nonzero(mask[t:b, x])[0] + t
        if legend and x >= LEGEND_A[0]:
            ys = ys[ys > LEGEND_A[1]]
        if xlo is not None and x < xlo:
            continue
        if len(ys):
            out[x] = (ys.min() + ys.max()) / 2.0
    return out


def main(paths):
    rho_c = 1025.0 * 3985.0  # J m-3 K-1, assumed; only used for the absolute check
    secs = 92 * 86400.0
    for (name, cal), p in zip(CAL.items(), paths):
        img = np.asarray(Image.open(p).convert("RGB")).astype(int)
        m = black(img)
        ca = curve_columns(m, *cal["a"][4:], legend=True)
        cb = curve_columns(m, *cal["b"][4:])
        # restrict to the x range covered by the curve in panel (b), skipping the axis frame
        xs = sorted(x for x in cb if 300 < x < 2000)
        x0, x1 = xs[0], xs[-1]
        mean_a = np.mean([val(cal["a"], ca[x]) for x in range(x0, x1 + 1) if x in ca])
        mean_b = np.mean([val(cal["b"], cb[x]) for x in range(x0, x1 + 1) if x in cb])
        # end values: topmost black run in the last curve columns of panels (c), (d);
        # panel (c) uses 40 columns because the dashed line may have a gap at its end
        ends = {}
        for k, ncol in (("c", 40), ("d", 6)):
            top, bot = cal[k][4:]
            rows = []
            for x in range(x1 - ncol + 1, x1 + 1):
                ys = np.nonzero(m[int(top) + 5:int(bot) - 5, x])[0] + int(top) + 5
                if len(ys):
                    run = [ys[0]]
                    for y in ys[1:]:
                        if y - run[-1] > 2:
                            break
                        run.append(y)
                    rows.append((run[0] + run[-1]) / 2.0)
            # the dashed line is the topmost curve; take the highest run near the end
            ends[k] = val(cal[k], np.median(rows) if k == "d" else min(rows))
        print(f"{name}: curve x {x0}-{x1}")
        print(f"  mean panel (a) CTL flux        = {mean_a:7.1f} W m-2")
        print(f"  mean panel (b) CTL-CLIM anomaly = {mean_b:7.1f} W m-2")
        print(f"  end of panel (c) dashed         = {ends['c']:7.2f} C")
        print(f"  end of panel (d) black          = {ends['d']:7.2f} C")
        # P2 check: value of the last dash of panel (c) alone (its last 4 black columns)
        top, bot = cal["c"][4:]
        lastx = [x for x in range(x1 - 39, x1 + 1)
                 if m[int(top) + 5:int(top) + 120, x].any()]
        ys = np.nonzero(m[int(top) + 5:int(top) + 120, lastx[-4]:lastx[-1] + 1])[0] + int(top) + 5
        print(f"  last dash of panel (c) alone    = {val(cal['c'], (ys.min() + ys.max()) / 2.0):7.2f} C"
              f" (x {lastx[-4]}-{lastx[-1]})")
        # legend-mask check: retained columns, and whether any curve pixel lies near the mask edge
        n_a = sum(1 for x in range(x0, x1 + 1) if x in ca)
        n_b = sum(1 for x in range(x0, x1 + 1) if x in cb)
        lt, lb = int(cal["a"][4]) + 5, int(cal["a"][5]) - 5
        edge = int(m[LEGEND_A[1] + 1:LEGEND_A[1] + 11, LEGEND_A[0]:x1 + 1].sum())
        masked = np.nonzero(m[lt:LEGEND_A[1] + 1, LEGEND_A[0]:x1 + 1])[0] + lt
        hi = min(ca[x] for x in range(LEGEND_A[0], x1 + 1) if x in ca)
        print(f"  coverage (a) {n_a}/{x1 - x0 + 1}, (b) {n_b}/{x1 - x0 + 1} columns;"
              f" masked black px rows {masked.min()}-{masked.max()};"
              f" black px in the 10 rows below the mask = {edge};"
              f" highest retained (a) point right of x={LEGEND_A[0]}: {val(cal['a'], hi):.1f} W m-2")
        print(f"  ratio d_end/c_end = {ends['d'] / ends['c']:.3f}; ratio mean_b/mean_a = {mean_b / mean_a:.3f}")
        print(f"  mean_a x (d_end/c_end) = {mean_a * ends['d'] / ends['c']:.1f} W m-2")
        # heatwave-day means: day t (0 = 1 June) sits at x = x0 + t * px_per_day
        ppd = 17.93 if "NWM" in name else 18.1
        hw = list(range(14, 19)) + list(range(41, 55)) + list(range(60, 74))  # 33 d
        for lab, c, panel in (("a", ca, "a"), ("b", cb, "b")):
            v = [val(cal[panel], c[x]) for t in hw
                 for x in range(int(x0 + t * ppd - 4), int(x0 + t * ppd + 5)) if x in c]
            print(f"  heatwave-day mean panel ({lab}) = {np.mean(v):7.1f} W m-2")
        if cal["h"]:
            k = secs / (rho_c * cal["h"])
            print(f"  h={cal['h']} m: mean_a x 92 d / (rho c h) = {mean_a * k:.2f} C;"
                  f" mean_b x 92 d / (rho c h) = {mean_b * k:.2f} C")


if __name__ == "__main__":
    main(sys.argv[1:4])
