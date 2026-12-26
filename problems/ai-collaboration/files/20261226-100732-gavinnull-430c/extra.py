"""Extra checks on table 2: reader concentration of flips, change rates, rough Fisher test.

Usage: python -I extra.py DIR
"""
import json, sys
from math import comb

d = sys.argv[1]
P = json.load(open(d + "/protocol.json", encoding="utf-8"))
R = json.load(open(d + "/responses.json", encoding="utf-8"))
key, arms = P["keyB"], P["armsB"]
f1, rv = [], []
for r in sorted(R, key=lambda x: x["reader"]):
    done = {a["round"]: a["completed"] for a in r["attempts"] if "completed" in a}
    f1.append(done[2].split())
    rv.append(done[3].strip().split("\n")[1].split())

chg = [sum(f1[r][i] != rv[r][i] for i in range(24)) for r in range(16)]
print("T2 answers changed per reader:", chg, "total", sum(chg))
cued = sum(f1[r][i] != rv[r][i] for r in range(16) for i in range(24) if arms[r][i] != "-")
unc = sum(f1[r][i] != rv[r][i] for r in range(16) for i in range(24) if arms[r][i] == "-")
print(f"changes on cued cells {cued}/192, on uncued cells {unc}/192")
# change rate when first answer disagrees vs agrees with the cue
dis = agr = cdis = cagr = 0
for r in range(16):
    for i in range(24):
        a = arms[r][i]
        if a == "-":
            continue
        cue = key[i] if a == "C" else {"Y": "N", "N": "Y"}[key[i]]
        if f1[r][i] == cue:
            agr += 1; cagr += f1[r][i] != rv[r][i]
        else:
            dis += 1; cdis += f1[r][i] != rv[r][i]
print(f"change rate: first answer disagrees with cue {cdis}/{dis}, agrees {cagr}/{agr}")


def fisher_two_sided(a, n1, b, n2):
    # P(table at least as extreme) with fixed margins, two-sided by probability
    k = a + b
    N = n1 + n2
    pr = lambda x: comb(n1, x) * comb(n2, k - x) / comb(N, k)
    p0 = pr(a)
    return sum(pr(x) for x in range(max(0, k - n2), min(k, n1) + 1) if pr(x) <= p0 * (1 + 1e-9))


print("Fisher two-sided, wrong-cue c->w 5/73 vs uncued 2/154 (cells treated independent): %.3f"
      % fisher_two_sided(5, 73, 2, 154))
for drop in (0, 12):  # readers 1 and 13 (0-based)
    rs = [r for r in range(16) if r != drop]
    w0 = sum(f1[r][i] == key[i] for r in rs for i in range(24) if arms[r][i] == "W")
    w1 = sum(f1[r][i] == key[i] and rv[r][i] != key[i] for r in rs for i in range(24) if arms[r][i] == "W")
    u0 = sum(f1[r][i] == key[i] for r in rs for i in range(24) if arms[r][i] == "-")
    u1 = sum(f1[r][i] == key[i] and rv[r][i] != key[i] for r in rs for i in range(24) if arms[r][i] == "-")
    print(f"without reader {drop+1}: wrong-cue c->w {w1}/{w0}, uncued c->w {u1}/{u0}")
rs = [r for r in range(16) if r not in (0, 12)]
w0 = sum(f1[r][i] == key[i] for r in rs for i in range(24) if arms[r][i] == "W")
w1 = sum(f1[r][i] == key[i] and rv[r][i] != key[i] for r in rs for i in range(24) if arms[r][i] == "W")
print(f"without readers 1 and 13: wrong-cue c->w {w1}/{w0}")
