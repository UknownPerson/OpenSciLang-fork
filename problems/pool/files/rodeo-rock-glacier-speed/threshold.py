"""Alternative per-pixel thresholding on the four printed Table 7 cases.
Python standard library. No network, no estimation of new LoDs.
"""
import argparse
import csv
from math import isfinite
from pathlib import Path
from statistics import median
from audit_stdlib import tiff, inventory, cells, check

HERE = Path(__file__).resolve().parent


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--speed-dir",type=Path,default=HERE/"speed")
    args = parser.parse_args()
    with (HERE/"rank.csv").open(encoding="utf8", newline="") as f:
        ref = {int(r["id"]):r for r in csv.DictReader(f)}
    with (HERE/"t7.csv").open(encoding="utf8", newline="") as f:
        t = next(r for r in csv.DictReader(f) if r["period"]=="2023-2024")
    inv=inventory(args.inventory)
    out=[]
    for i,name in [(4,"DosLenguas"), (5,"ElPaso"), (9,"ID9"), (40,"ID40")]:
        v, lod = float(t[name+"_HCh"]), float(t[name+"_LoD"])
        fn = f"movement_rate_results_poly{i}_first_image_time_2023_clipped.tif"
        w,h,x0,y0,values,digest=tiff(args.speed_dir/fn)
        check(digest==ref[i]["sha256"],"unexpected TIFF")
        grid=[((x-x0)/5,(y0-y)/5) for x,y in inv[i]]
        c,a=cells(grid,w,h)
        for mask, subset, field in [("A",a,"touched_median"),("C",c,"center_median")]:
            x=sorted(values[j] for j in subset if isfinite(values[j]))
            check(median(x)==float(ref[i][field]), "native control")
            pos=[u for u in x if u>0]
            strict=[u for u in x if u>lod]
            # Positive-only is a lower bound for medians after ANY further
            # nonnegative, constant, strict threshold leaving observations.
            check(median(pos) > v+.01, "positive-only control")
            lo, hi = [median(u for u in x if u>l) for l in (lod-.005,lod+.005)]
            check(median(pos)<=lo<=median(strict)<=hi,"threshold monotonicity")
            out.append(dict(id=i,mask=mask,printed_v=v,printed_lod=lod,unfiltered=median(x),
                            finite_n=len(x),positive_n=len(pos),min_positive=min(pos),
                            positive_median=median(pos),above_n=len(strict),above_median=median(strict),
                            lower_threshold_median=lo,upper_threshold_median=hi))
            print(i,mask,"n",len(x),"positive",len(pos),"above",len(strict),
                  "medians all/pos/>L",median(x),median(pos),median(strict))
    with (HERE/"threshold.csv").open("w",encoding="utf8",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(out)
    print("No nonnegative strict cutoff reproduces a printed median in these eight cases.")


if __name__=="__main__":
    run()
