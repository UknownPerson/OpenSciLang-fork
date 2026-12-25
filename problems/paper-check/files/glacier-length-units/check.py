from fractions import Fraction as F

if not __debug__:
    raise SystemExit("run without -O or -OO")

# T.csv extracts: ID, survey date code, points, profiles, area (km^2),
# mean thickness (m), old length token, revised length token.
rows = [
    (2085,"20139999",675,3,"3.078",23,"2688","2.688"),
    (2086,"20099999",624,5,"2.8",28,"2940","2.940"),
    (2087,"20060899",679,18,"1.69",46,"7618","7.618"),
    (2088,"20060899",423,9,"1.09",44,"4485","4.485"),
    (2089,"20060899",256,9,"0.6",49,"3133","3.133")]

def gap(length_m, n, profiles):
    if not (length_m > 0 and n >= 2*profiles and profiles > 0):
        raise ValueError("need positive length and at least two points per line on average")
    return F(length_m, n-profiles)

old, new, counts, area, thick = {}, {}, {}, {}, {}
for key, date, n, p, a, h, x, y in rows:
    assert key not in old
    old[key], new[key] = F(x), 1000*F(y)
    counts[key], area[key], thick[key] = (n,p), F(a), h
    print(key, date, new[key], float(gap(new[key],n,p)))
assert old == new

whole, east, west = 2087, 2088, 2089
def adds(d):
    return d[whole] == d[east]+d[west]

assert adds(new) and adds(area)
assert all(adds({k:v[i] for k,v in counts.items()}) for i in (0,1))
assert 2*new[whole] == sum(new[k] for k in (whole,east,west))
wrong = {k:1000*v for k,v in old.items()}
swap = new.copy()
swap[east], swap[west] = swap[west], swap[east]
assert adds(wrong) and adds(swap)
assert {k for k in old if old[k] != swap[k]} == {east,west}

k = 2086
assert 4 < gap(new[k],*counts[k]) < 10 < gap(wrong[k],*counts[k])
assert gap(new[east],*counts[east]) > 10
try:
    gap(1,2,2)
except ValueError:
    pass
else:
    raise AssertionError("empty interval set")

weighted = sum(area[k]*thick[k] for k in (east,west))/area[whole]
print("area-weighted m", float(weighted), "whole m", thick[whole])
assert abs(weighted-thick[whole]) < F(1,2)

# Optional argument: official v3.1.0 ZIP. Count records, not unique locations.
import csv, io, sys, zipfile
if len(sys.argv) > 1:
    hits = {k:0 for k in counts}
    with zipfile.ZipFile(sys.argv[1]) as z, z.open("glathida-3.1.0/data/TTT.csv") as f:
        rows_csv = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
        col = next(rows_csv).index("GlaThiDa_ID")
        for row in rows_csv:
            key = int(row[col])
            if key in hits:
                hits[key] += 1
    print("TTT rows", hits)
    assert hits == {2085:675, 2086:624, 2087:0, 2088:423, 2089:256}
    assert hits[east]+hits[west] == counts[whole][0]
