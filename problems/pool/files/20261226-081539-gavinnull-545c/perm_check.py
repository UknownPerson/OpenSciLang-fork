"""Independent ordinal-pattern check (d=5) for Koikkalainen et al. (2025): H, C_js, FIM at r=20 and r=300.
Window = (x_t, x_{t+r}, ..., x_{t+4r}), t = 0..N-4r-1; windows with a fill value (|v|>1e30) are excluded;
windows with tied values are counted separately (the archived complexity_p_entropy.py drops them silently).
Usage: python -P perm_check.py <path-to-NPG_Paper/solarwind_data>
"""
import csv
import itertools
import math
import os
import sys

COLB = "B__nT_(3sec)"
FILES = {"fast1": "fast/fast1/WI_H0_MFI_202381.csv", "fast2": "fast/fast2/WI_H0_MFI_169281.csv",
         "fast3": "fast/fast3/WI_H0_MFI_169836.csv", "slow1": "slow/slow1/WI_H0_MFI_163551.csv",
         "slow2": "slow/slow2/WI_H0_MFI_166070.csv", "slow3": "slow/slow3/WI_H0_MFI_166897.csv",
         "sheath1": "sheath/sheath1/WI_H0_MFI_171155.csv", "sheath2": "sheath/sheath2/WI_H0_MFI_172112.csv",
         "sheath3": "sheath/sheath3/WI_H0_MFI_185674.csv", "MC1": "mc/mc1/WI_H0_MFI_69501.csv",
         "MC2": "mc/mc2/WI_H0_MFI_67301.csv", "MC3": "mc/mc3/WI_H0_MFI_65025.csv"}
D = 5
M = math.factorial(D)
# lexicographic list of rank vectors (1..5), the ordering used in the archived code
PERMS = list(itertools.permutations(range(1, D + 1)))
IDX = {p: i for i, p in enumerate(PERMS)}


def load(path):
    with open(path, newline="") as fh:
        rd = csv.DictReader(r for r in fh if not r.startswith("#"))
        return [float(r[COLB]) for r in rd]


def counts(x, r):
    c = [0] * M
    gap = tie = 0
    n_p = len(x) - (D - 1) * r
    for t in range(n_p):
        w = x[t:t + D * r:r]
        if any(abs(v) > 1e30 for v in w):
            gap += 1
            continue
        if len(set(w)) < D:
            tie += 1
            continue
        s = sorted(w)
        c[IDX[tuple(s.index(v) + 1 for v in w)]] += 1
    return c, n_p, gap, tie


def ent(p):
    return -sum(q * math.log2(q) for q in p if q > 0)


def metrics(c):
    tot = sum(c)
    p = [v / tot for v in c]
    pe = [1.0 / M] * M
    s = ent(p)
    h = s / math.log2(M)
    js = ent([(a + b) / 2 for a, b in zip(p, pe)]) - s / 2 - math.log2(M) / 2
    q0 = -0.5 * ((M + 1) / M * math.log2(M + 1) - 2 * math.log2(2 * M) + math.log2(M))
    cjs = js / q0 * h
    fsum = sum((math.sqrt(p[i + 1]) - math.sqrt(p[i])) ** 2 for i in range(M - 1))
    f0 = 1.0 if (p[0] == 1.0 or p[-1] == 1.0) else 0.5
    return h, cjs, f0 * fsum, p


def main(root):
    # control: C_max peak for d!=120 (uniform over k states; Martin et al. 2006 upper curve, approx.)
    best = max((metrics([1] * k + [0] * (M - k))[1], k) for k in range(1, M + 1))
    print(f"control: max C_js over 'uniform on k states' = {best[0]:.6f} at k={best[1]}; "
          f"x 1/ln2 (log2 numerator with ln denominator as printed in Eq. 7) = {best[0] / math.log(2):.6f}")
    print("\nseries | r | windows | gapped | tied | H | C_js | FIM")
    res = {}
    for name, rel in FILES.items():
        x = load(os.path.join(root, rel))
        for r in (20, 300):
            c, n_p, gap, tie = counts(x, r)
            h, cj, fim, p = metrics(c)
            res[(name, r)] = (h, cj, fim)
            print(f"{name:7s} | {r:3d} | {n_p} | {gap} ({100 * gap / n_p:.2f}%) | {tie} ({100 * tie / n_p:.2f}%) | "
                  f"{h:.5f} | {cj:.5f} | {fim:.5f}")
            if name == "MC1" and r == 300:
                nz = [(i + 1, PERMS[i], c[i]) for i in range(M) if c[i]]
                print(f"   MC1 r=300 nonzero patterns (1-based index, rank vector, count): {nz}")
    print("\nr=20 -> r=300 direction (B):")
    for name in FILES:
        h20, c20, _ = res[(name, 20)]
        h300, c300, _ = res[(name, 300)]
        print(f"  {name:7s} dH={h300 - h20:+.5f} dC={c300 - c20:+.5f} "
              f"{'lowerH&higherC' if (h300 < h20 and c300 > c20) else 'OTHER'}")


if __name__ == "__main__":
    main(sys.argv[1])
