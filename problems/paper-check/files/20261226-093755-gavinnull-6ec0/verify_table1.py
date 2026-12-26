# Independent re-check of Table 1, Saeed et al., Materials 15 (2022) 1002.
# Values transcribed from the PMC full-text XML (PMC8840265) and the MDPI HTML.
# All quantities in integer hundredths (0.01 mm, 0.01 N); Python 3.9+, stdlib only.
from fractions import Fraction as F
from itertools import combinations
from statistics import median, geometric_mean, harmonic_mean

T = [1105, 1106, 1104, 1106, 1006]               # thickness t
W = [1643, 1627, 1635, 1639, 1637]               # width W
P = [130912, 191930, 96843, 120940, 113679]      # failure load
AVG = {"t": 1105, "W": 1632, "P": 122879}        # "Average values" row
COLS = {"t": T, "W": W, "P": P}

def h(x):  # hundredths -> printable units
    return float(F(x) / 100)

def strict(vals, m):   # mean of printed values, rounded half-unit, equals m
    return abs(F(sum(vals), len(vals)) - m) <= F(1, 2)

def loose(vals, m):    # every printed value and m may be off by half a unit
    return abs(F(sum(vals), len(vals)) - m) <= 1

print("1) Equal-weight mean of all five rows")
for k, v in COLS.items():
    print(f"   {k}: mean={h(F(sum(v),5)):.4f} printed={h(AVG[k])} "
          f"strict={strict(v, AVG[k])} loose={loose(v, AVG[k])}")

print("2) Other location statistics of the load column (N)")
p = [x / 100 for x in P]
s = sorted(p)
stats = {"median": median(p), "trimmed(drop min,max)": sum(s[1:4]) / 3,
         "geometric": geometric_mean(p), "harmonic": harmonic_mean(p)}
for i in range(5):
    stats[f"mean without #{i+1}"] = (sum(p) - p[i]) / 4
for k, v in stats.items():
    print(f"   {k:24s} {v:9.3f}  diff={v - 1228.79:+8.3f}")

print("3) Means of every non-empty subset of the load column")
best = min((abs(F(sum(P[i] for i in c), len(c)) - AVG["P"]), c)
           for n in range(1, 6) for c in combinations(range(5), n))
hits = [c for n in range(1, 6) for c in combinations(range(5), n)
        if loose([P[i] for i in c], AVG["P"])]
print(f"   31 subsets; compatible (loose): {hits}; closest rows "
      f"{[i+1 for i in best[1]]}, |mean-printed|={h(best[0]):.3f} N")

def edits(x):
    d = str(x)
    out = set()
    for i in range(len(d)):
        for c in "0123456789":
            out.add(d[:i] + c + d[i+1:])
        if i + 1 < len(d):
            out.add(d[:i] + d[i+1] + d[i] + d[i+2:])
    return {int(e) for e in out if e != d and not (e[0] == "0" and len(e) > 1)}

print("4) One-digit substitution or adjacent transposition in one entry")
for k, v in COLS.items():
    found = []
    for i in range(5):
        for e in edits(v[i]):
            w = v[:i] + [e] + v[i+1:]
            if loose(w, AVG[k]):
                found.append((i + 1, h(v[i]), h(e), strict(w, AVG[k])))
    need = [h(AVG[k] * 5 - (sum(v) - v[i])) for i in range(5)]
    print(f"   {k}: value row i would need (others fixed) = {need}")
    print(f"   {k}: compatible single edits (row, printed, edited, strict) = {found}")
# The reverse: is 122879 one edit away from the computed 130861?
print(f"   P average: 130861 -> 122879 single edit? {122879 in edits(130861)}")

print("5) Load reconstructed from strength averaged over specimens")
sig = [F(P[i], T[i] * W[i]) for i in range(5)]   # x100 gives MPa
sbar = sum(sig) / 5
print(f"   mean(P/(tW)) * t_avg * W_avg (printed) = "
      f"{h(sbar * AVG['t'] * AVG['W']):.3f} N")
print(f"   mean(P/(tW)) * mean(t) * mean(W)       = "
      f"{h(sbar * F(sum(T),5) * F(sum(W),5)):.3f} N")
print(f"   P/(tW) per specimen (MPa) = {[round(float(x*100), 3) for x in sig]}")
