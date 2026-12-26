"""Counterfactual spatial aggregation of existing 5 m products. Never fetches data.
Used with audit_stdlib.py from the same contribution. Python 3.9+ standard library.
"""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from math import isfinite, fsum
from pathlib import Path
from statistics import median
from audit_stdlib import IDS, check, tiff, inventory, cells

HERE = Path(__file__).resolve().parent
SIZES = (2, 4, 8)
MASKS = ("A", "C")
RULES = ("mean", "median")


def weighted(groups):
    """Median after repeating each block statistic as often as its support count."""
    n = sum(w for _, w in groups)
    total, lo = 0, None
    for v, w in sorted(groups):
        total += w
        if lo is None and total > (n-1)//2:
            lo = v
        if total > n//2:
            return (lo+v)*0.5
    raise ValueError("empty support")


def estimates(points, k, dr, dc):
    group = defaultdict(list)
    for r, c, v in points:
        group[(r+dr)//k, (c+dc)//k].append(v)
    return (weighted([(fsum(a)/len(a),len(a)) for a in group.values()]),
            weighted([(median(a),len(a)) for a in group.values()]))


def controls():
    # A partial block does not get the same weight as one with four valid cells.
    grid = [(0,0,0.),(0,1,0.),(1,0,0.),(1,1,12.),(0,2,100.)]
    check(estimates(grid,1,0,0) == (0.,0.), "5m identity")
    check(estimates(grid,2,0,0) == (3.,0.), "mean vs median control")
    check(estimates(grid,2,0,1) == (112./3,12.), "phase control")
    check(weighted([(0.,2),(10.,2)]) == 5., "middle pair")
    check(weighted([(0.,3),(10.,2)]) == 0., "count weighting")


def write_rows(name, records):
    with (HERE / name).open("w", newline="", encoding="utf8") as f:
        wr = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(records)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path)
    p.add_argument("--speed-dir", type=Path, default=HERE/"speed")
    args = p.parse_args()
    controls()
    with (HERE/"rank.csv").open(encoding="utf8", newline="") as f:
        ref = {int(row["id"]):row for row in csv.DictReader(f)}
    check(set(ref) == set(IDS),"cohort")
    outlines = inventory(args.inventory)
    out = []
    for i in IDS:
        name = f"movement_rate_results_poly{i}_first_image_time_2023_clipped.tif"
        path = args.speed_dir / name
        check(sha256(path.read_bytes()).hexdigest()==ref[i]["sha256"],"hash")
        width,height,x0,y0,vals,digest = tiff(path)
        grid = [((x-x0)/5, (y0-y)/5) for x,y in outlines[i]]
        c, a = cells(grid, width, height)
        check(a == {j for j,v in enumerate(vals) if isfinite(v)},"finite support")
        for mask, support, field in [("A",a,"touched_median"),("C",c,"center_median")]:
            points = [(*divmod(j,width),vals[j]) for j in support]
            native = float(ref[i][field])
            check(estimates(points,1,0,0) == (native,native), "native median")
            for k in SIZES:
                scores = {(dr,dc):estimates(points,k,dr,dc)
                          for dr in range(k) for dc in range(k)}
                for j,rule in enumerate(RULES):
                    v = {t:pair[j] for t,pair in scores.items()}
                    lo,hi = min(v,key=v.get), max(v,key=v.get)
                    out.append(dict(id=i, mask=mask, block_m=k*5, statistic=rule,
                                    phases=k*k, native=native, origin=v[0,0],
                                    low=v[lo], high=v[hi], low_dr=lo[0],low_dc=lo[1],
                                    high_dr=hi[0],high_dc=hi[1]))
    check(len(out)==47*len(MASKS)*len(SIZES)*len(RULES), "scale coverage")
    write_rows("scale.csv",out)
    print("Controls and 94 native identities passed. Offset estimates",sum(s["phases"] for s in out))
    for mask in MASKS:
        for k in SIZES:
            for rule in RULES:
                d = {r["id"]:r for r in out if (r["mask"],r["block_m"],r["statistic"]) == (mask,k*5,rule)}
                other = max((i for i in d if i != 9),key=lambda i:d[i]["high"])
                print(mask, k*5, rule, "ID9 min",round(d[9]["low"],6),
                      "largest competitor",other,round(d[other]["high"],6))


if __name__=="__main__":
    main()
