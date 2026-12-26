"""Read solid velocity segments in the 47 panels of Figure S5, no GIS data.
Uses the original PDF supplement and sources.py. Python 3.9+.
Panel names and axis ticks were read visually on printed pages 5 and 6.
"""
import argparse
import csv
from pathlib import Path
from statistics import mean
from sources import checked, stream, rows, YEARS

PANELS = [
    ["1", "2", "3", "DosLenguas"], ["ElPaso", "6", "7", "8"],
    ["9", "11", "12", "13"], ["14", "15", "16", "17"],
    ["18", "19", "20", "21"], ["22", "23", "24", "25"],
    ["26", "27", "30", "35"], ["37", "38", "39", "40"],
    ["41", "42", "43", "44"], ["45", "46", "47", "48"],
    ["49", "50", "51", "52"], ["55", "56", "57"]
]
GRID = [(28,112), (153,233), (272,355), (393,476), (514,597), (636,719),
        (757,840), (878,961), (27,110), (148,231), (269,352), (391,474)]
# x values for 2023-24. Other segments are separated by 28 native pixels per year.
X = [182, 376, 570, 765]
LINES = {(0,0,0), (0,0,255), (0,100,0), (160,32,240)}
EPS = 1.5


def profile(supp):
    images = [stream(supp, k) for k in (79, 83)]
    assert [len(buf) for buf in images] == [825*977*3, 825*516*3]
    byyear = {year: {} for year in YEARS}
    for i, labels in enumerate(PANELS):
        buf = images[int(i >= 8)]
        y2, y0 = GRID[i]
        def pixel(x,y):
            k = 3*(825*y+x)
            return tuple(buf[k:k+3])
        # Check both gridlines on each row, which may be partially masked by data.
        for y in (y2, y0):
            assert sum(pixel(x,y) == (235,235,235) for x in range(825)) > 240
        for col, label in enumerate(labels):
            key = "ID"+label if label.isdigit() else label
            for year, dx in zip(YEARS, (-84,-28,0,28)):
                x = X[col]+dx
                # Distinguish a solid 2-pixel stroke from a dashed LoD line.
                ys = [y for y in range(y2+9,y0+3) if pixel(x,y) in LINES and
                      all(pixel(xx,y) == pixel(x,y) for xx in range(x-7,x+8))]
                if not ys:
                    print("No detected solid line", year, key)
                    continue
                assert len(ys) in (1,2) and max(ys)-min(ys) <= 1, (year,key,x,ys)
                yv = mean(ys)
                # Treat each coordinate as variable by +/-EPS. The two
                # differences in V have conservative, separate +/-2*EPS errors.
                span = y0-y2
                v = 2*(y0-yv)/span
                lower = max(0,2*(y0-yv-2*EPS)/(span+2*EPS))
                upper = 2*(y0-yv+2*EPS)/(span-2*EPS)
                assert key not in byyear[year]
                byyear[year][key] = (x, y2, y0, yv, v, lower, upper)
    return byyear


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("supp", type=Path)
    args = p.parse_args()
    byyear = profile(checked(args.supp, "supp"))
    t = rows("t7.csv")
    errors = []
    for j, (year, data) in enumerate(byyear.items()):
        print(year, "solids", len(data))
        references = dict(zip(["ElPaso","DosLenguas","ID9","ID40"], map(float,t[j+1][3::2])))
        if year == "2022":
            references["ID23"] = 1.16
        for label, value in references.items():
            _, _, _, _, v, lo, hi = data[label]
            assert lo <= value <= hi, (year, label, value, v, lo, hi)
            errors.append(abs(v-value))
        lead = max(references, key=references.get)
        other = max((k for k in data if k != lead), key=lambda k:data[k][-1])
        print(year, "printed", lead, references[lead], "other max upper", other, f"{data[other][-1]:.4f}")
    print("N controls", len(errors), "max abs difference", f"{max(errors):.4f}")
    data = byyear["2023"]
    print("S5 2023-24 approximate solid-trace velocities only")
    print("panel x y2 y0 yV V lower upper")
    for k, (x,a,b,c,v,lo,hi) in data.items():
        print(k, x, a,b,c, f"{v:.4f} {lo:.4f} {hi:.4f}")
    with (Path(__file__).resolve().parent/"s5.csv").open("w",encoding="utf8",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["id","panel","x","y2","y0","yv","v","low","high"])
        for name, nums in data.items():
            gid = int(name[2:]) if name.startswith("ID") else {"ElPaso":5,"DosLenguas":4}[name]
            writer.writerow([gid, name, *nums])
    assert len(data) == 47
    assert max(v[-1] for k,v in data.items() if k != "ID9") < float(t[3][7])-.005
    print("Conditional on axis bounds and printed ID9, all 46 others below ID9 in 2023-24.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O, checks require assertions")
    main()
