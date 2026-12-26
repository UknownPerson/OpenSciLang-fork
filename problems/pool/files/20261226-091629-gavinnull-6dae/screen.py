# Independent re-check of the 1D SH-layer mode screening for the Pine Island
# ice-shelf HVSR peaks (Chen et al. 2026, JMSE 14(1):36, Fig. 5, Sec. 5.2, Table 1).
# Exact rational arithmetic. Units: Hz, m/s, m.
import sys
from fractions import Fraction as F
from itertools import combinations
import math

sys.stdout.reconfigure(encoding="utf-8")

# 1. Eigenproblem X'' + k^2 X = 0 on [0, h], X = A cos(kz) + B sin(kz);
#    N: X'=0, D: X=0 (first letter = top). Rows are coefficients of (A, B).
def row(t, kz, k=1.0):
    return (-k * math.sin(kz), k * math.cos(kz)) if t == "N" else (math.cos(kz), math.sin(kz))

def det(bct, kh):
    r0, r1 = row(bct[0], 0.0), row(bct[1], kh)
    return r0[0] * r1[1] - r0[1] * r1[0]

print("1) |det| at kh = n*pi and (n-1/2)*pi, n=1..3 (zero => eigenvalue):")
for b in ("NN", "DD", "ND", "DN"):
    a1 = [abs(det(b, n * math.pi)) < 1e-12 for n in (1, 2, 3)]
    a2 = [abs(det(b, (n - 0.5) * math.pi)) < 1e-12 for n in (1, 2, 3)]
    print(f"   {b}: kh=n*pi {a1}  kh=(n-1/2)*pi {a2}")
# => NN, DD: kh = n pi; ND, DN: kh = (n-1/2) pi.  With f = k Vs/(2 pi):
#   same-type ends: f = 2n * Vs/(4h);  mixed ends: f = (2n-1) * Vs/(4h).
print("   NN eigenfunction cos(kz): bottom/top ratio cos(n pi) =", [round(math.cos(n * math.pi)) for n in (1, 2, 3)])
print("   DD eigenfunction sin(kz): X(0), X(h) =", [(0.0, round(math.sin(n * math.pi), 12)) for n in (1, 2)])

# 2. Paper numbers
Vs = 1900
print("\n2) Eq.(1) checks, Vs = 1900 m/s")
print("   h from F2=2.2 Hz as n=1:", float(F(Vs) / (2 * F(22, 10))))
print("   h from F1=4.3 Hz as n=2:", float(2 * F(Vs) / (2 * F(43, 10))))
print("   h=440: f1, f2 =", float(F(Vs, 880)), float(2 * F(Vs, 880)))
print("   2*2.2-4.3 =", float(2 * F(22, 10) - F(43, 10)))
print("   Sec.5.2 text: f0=Vs/4h, 'f1=f0/2=Vs/2h' -> (Vs/2h)/(Vs/4h) =", F(4, 2))

# 3. Interval screening: q = Vs/(4h); peaks i*q in I, j*q in J.
qlo, qhi = F(1800, 4 * 616), F(1950, 4 * 316)   # Bedmap2 466 +/- 150 m
print(f"\n3) Q = [{float(qlo):.5f}, {float(qhi):.5f}] Hz")

def feasible(I, J, qmin=qlo, qmax=qhi, nmax=12):
    out = []
    for i, j in combinations(range(1, nmax + 1), 2):
        if i % 2 != j % 2:
            continue
        a = max(qmin, I[0] / i, J[0] / j)
        b = min(qmax, I[1] / i, J[1] / j)
        if a <= b:
            out.append(("same" if i % 2 == 0 else "mixed", i, j, a, b))
    return out

cases = {
    "exact 2.2/4.3": ((F(22, 10),) * 2, (F(43, 10),) * 2),
    "+/-0.05 Hz": ((F(215, 100), F(225, 100)), (F(425, 100), F(435, 100))),
    "+/-4 %": ((F(22, 10) * F(96, 100), F(22, 10) * F(104, 100)),
               (F(43, 10) * F(96, 100), F(43, 10) * F(104, 100))),
    "+/-2 %": ((F(22, 10) * F(98, 100), F(22, 10) * F(102, 100)),
               (F(43, 10) * F(98, 100), F(43, 10) * F(102, 100))),
}
for name, (I, J) in cases.items():
    r = feasible(I, J)
    print(f"   {name:14s}:", [(t, i, j, f"{float(a):.5f}", f"{float(b):.5f}") for t, i, j, a, b in r] or "none")
    for t, i, j, a, b in r:
        print(f"      implied h range for Vs 1800-1950: {1800/(4*float(b)):.1f}-{1950/(4*float(a)):.1f} m")

# 4. Thresholds: smallest symmetric relative tolerance d making a pair feasible
#    (two peaks only, Q kept). Feasible iff every lower bound <= every upper bound:
#    d >= |a j - b i|/(a j + b i), qlo i/a - 1, qlo j/b - 1, 1 - qhi i/a, 1 - qhi j/b.
#    Exact for all 30 same-parity pairs i<j<=12; each d_min is checked with feasible().
P1, P2 = F(22, 10), F(43, 10)
def win(p, d):
    return (p * (1 - d), p * (1 + d))
print("\n4) minimal symmetric relative tolerance, all same-parity pairs i<j<=12 (with Q):")
dmin = {}
for i, j in combinations(range(1, 13), 2):
    if i % 2 != j % 2:
        continue
    d = max(F(0), abs(P1 * j - P2 * i) / (P1 * j + P2 * i),
            qlo * i / P1 - 1, qlo * j / P2 - 1, 1 - qhi * i / P1, 1 - qhi * j / P2)
    ok = any((ii, jj) == (i, j) for _, ii, jj, _, _ in feasible(win(P1, d), win(P2, d)))
    eps = d * F(1, 10**9)
    bad = any((ii, jj) == (i, j) for _, ii, jj, _, _ in feasible(win(P1, d - eps), win(P2, d - eps)))
    assert ok and not bad
    dmin[(i, j)] = d
for t in ("same", "mixed"):
    rows = sorted((d, i, j) for (i, j), d in dmin.items() if (i % 2 == 0) == (t == "same"))
    print(f"   {t}:", ", ".join(f"({i},{j}) {float(d)*100:.2f}%" for d, i, j in rows))
best_mixed = min((d, i, j) for (i, j), d in dmin.items() if i % 2)
print(f"   best mixed pair: ({best_mixed[1]},{best_mixed[2]}) d_min = {best_mixed[0]} = {float(best_mixed[0])*100:.4f} %")
# absolute half-width a for (2,4): 1.1 - a/2 <= 1.075 + a/4  ->  a >= 1/30 Hz
print("   (2,4) minimal absolute half-width:", F(1, 30), "Hz =", round(1 / 30, 4))

# 5. Negative/positive controls
print("\n5) controls")
print("   synthetic 1.0/3.0 Hz exact, with Q:",
      [(t, i, j) for t, i, j, a, b in feasible((F(1),) * 2, (F(3),) * 2)])
print("   synthetic 1.0/3.0 Hz exact, no Q limit:",
      [(t, i, j) for t, i, j, a, b in feasible((F(1),) * 2, (F(3),) * 2, F(0), F(10))])
print("   synthetic 2.2/4.4 Hz exact:", [(t, i, j) for t, i, j, a, b in feasible((F(22, 10),) * 2, (F(44, 10),) * 2)])
print("   mixed 2.2/3 and 4.3/5 in Q?", qlo <= F(22, 30) <= qhi, qlo <= F(43, 50) <= qhi, "equal?", F(22, 30) == F(43, 50))
print("   no thickness prior, h=880: 4q, 8q =", float(4 * F(1900, 3520)), float(8 * F(1900, 3520)),
      "| Table 1 bedrock top = 870 m")

# 6. P-wave coincidence in the Table 1 model (Vp = 3800 = 2 Vs)
print("\n6) Table 1 Vp/Vs =", F(3800, 1900), "-> Vp/(2h) at h=440:", round(3800 / 880, 4),
      "Hz = S n=2", round(2 * 1900 / 880, 4), "Hz")
print("   ice/water P impedance ratio:", round(920 * 3800 / (1025 * 1500), 3))
