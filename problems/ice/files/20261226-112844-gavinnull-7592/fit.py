"""Vibrational free energy versus energy for the sampled minima.

  python fit.py CHECK.txt SAMPLES1.txt SAMPLES2.txt ...

CHECK.txt is the output of water.py check on the structures in the same order as the rows of
the SAMPLES files (first row: the starting structure from ice-baseline; then the sampled minima
that differ from it), for example
  water.py check ../ice-baseline/tip4p-n90.xyz tip4p-n90-samples-noice.xyz \
                 ../ice-baseline/tip4p-n90-ice.xyz tip4p-n90-samples-ice.xyz
  fit.py water-check-tip4p.txt tip4p-n90-samples-noice.txt tip4p-n90-samples-ice.txt
Distinct minima (energies differing by more
than 0.001 kJ/mol) are kept.  A straight line F(T) = a + b E is fitted to the minima without
an ice core; for the minima with an ice core the residual from that line is reported.
"""
import sys
import numpy as np

checks = [l for l in open(sys.argv[1], encoding="utf-8-sig").read().split("\n") if "ice core:" in l]
rows, src = [], []
for p in sys.argv[2:]:
    lines = [l.split() for l in open(p, encoding="utf-8-sig").read().split("\n")[1:] if l.strip()]
    rows += lines
    src += [p] * len(lines)
assert len(rows) == len(checks), (len(rows), len(checks))
pts = {}
for r, c, s in zip(rows, checks, src):
    e = float(r[1])
    key = round(e, 3)
    core = int(c.split("largest group")[1].split()[0])
    hb = int(c.split("hydrogen bonds")[1].split()[0])
    pts.setdefault(key, (e, float(r[2]), float(r[3]), float(r[4]), float(r[5]), core, hb, s))
P = np.array([p[:7] for p in pts.values()])
start = np.array(pts[round(float(rows[0][1]), 3)][:7])
# starting structure of SAMPLES2 (the lowest minimum with ice): first row of that file
start2 = np.array(pts[round(float(rows[len([s for s in src if s == sys.argv[2]])][1]), 3)][:7])
print(f"distinct minima: {len(P)}  (with ice core >= 10: {(P[:, 5] >= 10).sum()})")
print("E ZPE F50 F100 F150 core hbonds source")
for p in sorted(pts.values()):
    print(f"{p[0]:.4f} {p[1]:.3f} {p[2]:.3f} {p[3]:.3f} {p[4]:.3f} {p[5]} {p[6]} {p[7]}")
fam = np.array([p[7] == sys.argv[2] for p in pts.values()])
for label, no, ice in (("fit: no ice core; compare: ice core", P[P[:, 5] < 10], P[P[:, 5] >= 10]),
                       ("fit: minima from " + sys.argv[2] + "; compare: all others", P[fam], P[~fam])):
  print(label)
  for j, name in ((1, "ZPE"), (2, "F50"), (3, "F100"), (4, "F150")):
    A = np.c_[np.ones(len(no)), no[:, 0]]
    coef, *_ = np.linalg.lstsq(A, no[:, j], rcond=None)
    res = no[:, j] - A @ coef
    s = np.sqrt((res**2).sum() / (len(no) - 2))
    cov = s**2 * np.linalg.inv(A.T @ A)
    ri = ice[:, j] - (coef[0] + coef[1] * ice[:, 0])
    print(f"{name}: slope {coef[1]:+.3f} +- {np.sqrt(cov[1, 1]):.3f} per kJ/mol, residual standard error "
          f"(no ice, n-2) {s:.2f}, rms residual (n) {np.sqrt((res**2).mean()):.2f}; "
          f"compared minima residual mean {ri.mean():+.2f} (min {ri.min():+.2f}, max {ri.max():+.2f}, n={len(ri)})")
  # F150: residual of the starting structure of SAMPLES1 (the lowest minimum without ice) and the
  # energy gap at which E + F150 of an ice minimum with the mean residual equals that of the start:
  # dE* = (r_start - mean r_compared) / (1 + b)
  r0 = start[4] - (coef[0] + coef[1] * start[0])
  print(f"  F150: residual of start {r0:+.2f}; dE* = (r_start - mean)/(1+b) = {(r0 - ri.mean()) / (1 + coef[1]):+.2f}"
        f" (with r_start = 0: {-ri.mean() / (1 + coef[1]):+.2f})")
  # the selected pair (start of SAMPLES2 minus start of SAMPLES1): vibrational change of the gap,
  # the part b*dE along the line, and the remainder r_start2 - r_start
  dE, dF = start2[0] - start[0], start2[4] - start[4]
  print(f"  F150: starting pair dE {dE:+.4f}, dF150 {dF:+.3f}, b*dE {coef[1] * dE:+.2f}, "
        f"remainder dF150 - b*dE {dF - coef[1] * dE:+.2f}")
  for name, m in (("core >= 10", ice[:, 5] >= 10), ("core < 10", ice[:, 5] < 10)):
    if m.any():
      print(f"  F150: compared minima with {name}: residual mean {ri[m].mean():+.2f} (n={m.sum()})")
  # second fit: F150 = a + b E + c * hydrogen bonds
  A = np.c_[np.ones(len(no)), no[:, 0], no[:, 6]]
  coef, *_ = np.linalg.lstsq(A, no[:, 4], rcond=None)
  ri = ice[:, 4] - np.c_[np.ones(len(ice)), ice[:, 0], ice[:, 6]] @ coef
  print(f"  F150 = a + b E + c HB: b {coef[1]:+.3f}, c {coef[2]:+.3f}; "
        f"compared minima residual mean {ri.mean():+.2f} (n={len(ri)})")
