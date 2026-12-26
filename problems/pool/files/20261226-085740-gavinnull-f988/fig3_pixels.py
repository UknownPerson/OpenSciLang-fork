"""Rough ink-weighted reading of Fig. 3 (essd-13-3239-2021-f03-web.png). Usage: python fig3_pixels.py PNG"""
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
dark = (r < 90) & (g < 90) & (b < 90)
blue = (b > 180) & (r < 90) & (g < 90)
H, W = dark.shape
print("image", W, H)


def frame(x0, x1, y0, y1):
    """Find the plot frame (long dark lines) inside a search window."""
    sub = dark[y0:y1, x0:x1]
    cols = np.where(sub.sum(0) > 0.6 * (y1 - y0) * 0.75)[0] + x0
    rows = np.where(sub.sum(1) > 0.6 * (x1 - x0) * 0.75)[0] + y0
    return cols.min(), cols.max(), rows.min(), rows.max()


# search windows: panel a top-left, b top-right, c bottom-centre (from the rendered figure)
panels = {"a": (150, 1060, 0, 860), "b": (1130, 2067, 0, 860), "c": (620, 1560, 1020, 1900)}
for p, (x0, x1, y0, y1) in panels.items():
    L, R, T, B = frame(x0, x1, y0, y1)
    m = np.zeros_like(blue)
    m[T + 3:B - 2, L + 3:R - 2] = blue[T + 3:B - 2, L + 3:R - 2]
    ys, xs = np.nonzero(m)
    xv = (xs - L) / (R - L) * 0.6
    yv = (B - ys) / (B - T) * 0.6
    print(f"panel {p}: frame L={L} R={R} T={T} B={B} blue px={len(xs)} "
          f"mean x={xv.mean():.4f} mean y={yv.mean():.4f} mean(y-x)={np.mean(yv - xv):+.4f}")
