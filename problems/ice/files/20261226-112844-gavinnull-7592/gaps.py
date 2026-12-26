"""Gap 'with ice - without ice' (kJ/mol) from the output of harmonic.py.

  python gaps.py OUT.txt ...

For each model and size, the structure of each kind with the lowest energy is used (as in the
energy tables of ice-baseline and ice-baseline-tip4p-check), and separately the one with the
lowest E + F(150 K) among the structures given.  Ice / no ice follows the file name (-ice).
"""
import sys
from collections import defaultdict

rows = []
for p in sys.argv[1:]:
    with open(p, encoding="utf-8-sig") as f:
        lines = f.read().split("\n")
    head = lines[0].split()
    for l in lines[1:]:
        if l.strip():
            rows.append(dict(zip(head, l.split())))
g = defaultdict(list)
for r in rows:
    kind = "ice" if "-ice" in r["file"].replace("tip4p-ice", "") else "noice"
    g[(r["model"], int(r["n"]), kind)].append(r)

def tot(r, k):
    return float(r["E_relaxed"]) + (float(r[k]) if k else 0.0)

print("model n | lowest-E pair: dE dE+ZPE dF50 dF100 dF150 dF150(D2O) | lowest-F150 pair: dF150 (files)")
for model in ("tip4p", "tip4p-2005", "tip4p-ice"):
    for n in sorted({k[1] for k in g if k[0] == model}):
        a, b = g[(model, n, "ice")], g[(model, n, "noice")]
        ia, ib = min(a, key=lambda r: tot(r, None)), min(b, key=lambda r: tot(r, None))
        vals = [tot(ia, k) - tot(ib, k) for k in (None, "zpe", "F50", "F100", "F150", "FD150")]
        fa, fb = min(a, key=lambda r: tot(r, "F150")), min(b, key=lambda r: tot(r, "F150"))
        print(f"{model} {n} | " + " ".join(f"{v:+.1f}" for v in vals)
              + f" | {tot(fa, 'F150') - tot(fb, 'F150'):+.1f} ({fa['file']}, {fb['file']})")
