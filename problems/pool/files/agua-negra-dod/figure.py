"""Optional quantitative check of Fig. 2B, Stammler et al. (2026), CC BY 4.0.
Read a local 500 dpi crop rendered as described in methods.md. No network or GUI.
Never use this to infer exact author settings. Pixel uncertainty is a stress test.
"""
import argparse
import itertools
import json
import os
from pathlib import Path

for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key]="1"

import numpy as np
from PIL import Image


def tick(profile, nominal):
    q = np.arange(nominal-6,nominal+7)
    weight = 255-profile[q]
    if weight.max()<10:
        raise ValueError("gridline not found")
    return float(np.average(q,weights=weight))


def read(image):
    with Image.open(image) as im:
        a = np.asarray(im.convert("RGB"),dtype=np.int16)
    if a.shape!=(1200,1120,3):
        raise ValueError("wrong crop")
    # Above the tightly packed rock-glacier cluster, estimate each vertical
    # gridline by its darkness-weighted centre after columnwise median filtering.
    x = [tick(np.median(a[130:350,:,0],axis=0),q) for q in (306,580,854)]
    y = [tick(np.median(a[:,130:1030,0],axis=1),q) for q in (154,376,598,819)]
    if abs(x[1]-(x[0]+x[2])/2)>.75 or np.ptp(np.diff(y))>1:
        raise ValueError("nonlinear ticks")
    # Figure B has a logarithmic area ordinate and a linear horizontal axis.
    annual = lambda c,l=x[0],r=x[2]: -2+4*(c-l)/(r-l)
    dy = (y[3]-y[0])/3
    expected = float(y[1]-np.log10(1.09577031435)*dy)
    row = round(expected)
    lo,hi = row-20,row+20
    panel = a[lo:hi,130:1030]
    result = {"grid_x_minus2_0_plus2":x,"grid_y_10_1_01_001":y,
              "expected_row":expected,"x_for_minus2_4":x[0]-.4*(x[2]-x[0])/4,
              "thresholds":{}}
    all_diamond = []
    for level in (75,110,145):
        # Scan the entire band, without anchoring the four x positions to rates.
        blue = (panel[:,:,2]-panel[:,:,0]>level) & (panel[:,:,2]>145)
        cols = np.flatnonzero(blue.any(axis=0))
        runs = np.split(cols,np.where(np.diff(cols)>1)[0]+1)
        if len(runs)!=4:
            raise ValueError("ambiguous blue components")
        entries = []
        for g in runs:
            j,i = np.nonzero(blue[:,g])
            cx,cy = float(g[i].mean()+130),float(j.mean()+lo)
            widths = np.bincount(j)[j.min():].tolist()
            if abs(cy-expected)>3 or j.min()==0 or j.max()==hi-lo-1:
                raise ValueError("marker outside expected row or clipped")
            entries.append(dict(x=cx,y=cy,left=int(g[0]+130),right=int(g[-1]+130),
                                widths=widths,rate=annual(cx)))
        # From left to right the glyphs are diamond, up triangle, down
        # triangle and square. Check against row widths and the printed legend.
        diamond,up,down,square = [p["widths"] for p in entries]
        if not (max(diamond)>2*max(diamond[0],diamond[-1]) and
                up[-1]>2*up[0] and down[0]>2*down[-1] and
                min(square)>.7*max(square)):
            raise ValueError("ambiguous glyphs")
        result["thresholds"][str(level)] = entries
        for dp,dl,dr in itertools.product((-3,3),repeat=3):
            all_diamond.append(annual(entries[0]["x"]+dp,x[0]+dl,x[2]+dr))
    result["diamond_pm3px"]=[min(all_diamond),max(all_diamond)]
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("crop",type=Path)
    args=parser.parse_args()
    print(json.dumps(read(args.crop),indent=2))
