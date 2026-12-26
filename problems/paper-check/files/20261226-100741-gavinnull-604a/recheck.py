"""Independent re-check of two equal-group TSS averaging for Figure 9 of
Iglesias Alvarez et al. (2023), Axioms 12(4), 348. Standard library only.

Usage: python recheck.py
"""
import random
from fractions import Fraction as F

TN, FP, FN, TP = 149310, 463, 2475, 147752   # Figure 9, rows = real label
POS, NEG = TP + FN, TN + FP                  # 150227, 149773
N = POS + NEG
HALF = N // 2


def tss(tn, fp, fn, tp):
    return F(tp, tp + fn) - F(fp, tn + fp)


def min_avg(p):
    """Minimum of the equal-weight mean TSS over all integer splits with
    group A holding p positives and HALF - p negatives (group B the rest).
    The mean is linear in (fn_a, fp_a) on a box, so a vertex attains it."""
    pa, na = p, HALF - p
    pb, nb = POS - p, NEG - na
    if min(pa, na, pb, nb) <= 0:
        return None
    fn_rng = (max(0, FN - pb), min(FN, pa))
    fp_rng = (max(0, FP - nb), min(FP, na))
    best = None
    for fa in fn_rng:
        for ea in fp_rng:
            v = (1 - F(fa, pa) - F(ea, na)
                 + 1 - F(FN - fa, pb) - F(FP - ea, nb)) / 2
            best = v if best is None or v < best else best
    return best


print("pooled TSS =", float(tss(TN, FP, FN, TP)),
      "accuracy =", float(F(TN + TP, N)))

# 1. The record's constructed split
A = (101000, 0, 2475, 46525)
B = (48310, 463, 0, 101227)
assert all(a + b == c for a, b, c in zip(A, B, (TN, FP, FN, TP)))
assert sum(A) == sum(B) == HALF
m = (tss(*A) + tss(*B)) / 2
print("record split: A", float(tss(*A)), "B", float(tss(*B)),
      "mean", m, "=", float(m))

# 2. Scan every p (both groups must contain both classes)
ok = [p for p in range(1, HALF) if (v := min_avg(p)) is not None
      and v < F(975, 1000)]
share = [min(p, POS - p) for p in ok]
pmax = max(share)
print("p values giving min mean < 0.975:", len(ok),
      "largest min(positives per group):", pmax)
for p in (pmax, pmax + 1):
    v = min_avg(p)
    print(f"  p={p}: min mean = {v} = {float(v):.10f}")
assert min_avg(pmax) < F(975, 1000) <= min_avg(pmax + 1)
assert min_avg(POS - pmax) == min_avg(pmax)            # symmetry check
print("  A positive share %.4f%%, B positive share %.4f%%"
      % (100 * pmax / HALF, 100 * (POS - pmax) / HALF))
# Same class shares, errors placed the other way round
pa, na, pb, nb = pmax, HALF - pmax, POS - pmax, NEG - HALF + pmax
alt = (2 - F(FP, na) - F(FN, pb)) / 2
print("  same shares, FP all in A and FN all in B:", float(alt))
# Most balanced split possible: closest to 50/50 positives
bal = POS // 2
print("balanced p=%d: min mean = %.10f" % (bal, float(min_avg(bal))))

# 3. Control: random equal halves of the 300000 labelled predictions
cells = [(0, 0)] * TN + [(0, 1)] * FP + [(1, 0)] * FN + [(1, 1)] * TP
rng = random.Random(20261226)
means = []
for _ in range(20):
    rng.shuffle(cells)
    groups = []
    for g in (cells[:HALF], cells[HALF:]):
        c = {k: 0 for k in [(0, 0), (0, 1), (1, 0), (1, 1)]}
        for k in g:
            c[k] += 1
        groups.append(tss(c[(0, 0)], c[(0, 1)], c[(1, 0)], c[(1, 1)]))
    means.append(float(sum(groups) / 2))
print("random halves (20 shuffles, seed 20261226):min %.6f max %.6f" % (min(means), max(means)))
