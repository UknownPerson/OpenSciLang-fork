"""Independent consistency check of Table A2, Universe 12 (2026) 209.

Usage: python check_a2.py table_a2.csv
CSV columns: group, number, col_Vc_MHz, col_BW_MHz, col_BW_over_Vc
(values exactly as printed in the HTML table; the two MHz columns are kept
under the printed headers "Vc (MHz)" and "BW (MHz)").

Readings tested for each row, with printed values x = "Vc" column,
y = "BW" column, r = "BW/Vc" column:
  A  header as printed : centre = x, width = y
  B  columns swapped   : centre = y, width = x
Checks (eqs. 7-9 and Table A1 of the paper):
  ratio : width/centre agrees with r, given that x, y, r are rounded to 0.01
          (interval test: some x', y', r' within +-0.005 with y'/x' = r').
  band  : L = centre - width/2 and H = centre + width/2 lie in 704-4032 MHz
          (tolerance 0.0075 MHz from display rounding).
Also reported: min/max of printed ratio per group (classification in
Sec. 3.1.2: smaller f_BW = spectrally concentrated, larger = broadband) and
the number of rows with L < 704 MHz (Fig. 3 says points lie above the
fixed-704 MHz line nu_c = 704 + BW90/2, i.e. L > 704).
"""
import csv, sys
from fractions import Fraction as F

E = F(1, 200)          # half of last displayed digit (0.005)
LO, HI = 704, 4032     # Table A1, UWL frequency range

def ratio_ok(c, w, r):
    lo = (w - E) / (c + E)
    hi = (w + E) / (c - E)
    return not (hi < r - E or lo > r + E)

def band_ok(c, w):
    tol = E * 3 / 2
    return (c - w / 2) >= LO - tol and (c + w / 2) <= HI + tol

rows = []
with open(sys.argv[1], encoding='utf-8') as f:
    rd = csv.reader(f)
    next(rd)
    for g, n, x, y, r in rd:
        rows.append((g, n, F(x), F(y), F(r)))
print('rows:', len(rows))

groups = list(dict.fromkeys(r[0] for r in rows))
tot = {k: 0 for k in ('A_ratio', 'A_band', 'A_both', 'B_ratio', 'B_band', 'B_both', 'both_readings')}
print('%-13s %4s | %-16s | %-16s | %-13s | %s' % ('group', 'n', 'A ratio/band/both', 'B ratio/band/both', 'printed r', 'B: L range ; H range (MHz)'))
amb = []
A_below = A_above = 0
for g in groups:
    sub = [r for r in rows if r[0] == g]
    a = [(ratio_ok(x, y, r), band_ok(x, y)) for _, _, x, y, r in sub]
    b = [(ratio_ok(y, x, r), band_ok(y, x)) for _, _, x, y, r in sub]
    ca = (sum(p for p, q in a), sum(q for p, q in a), sum(p and q for p, q in a))
    cb = (sum(p for p, q in b), sum(q for p, q in b), sum(p and q for p, q in b))
    for (_, n, x, y, r), (pa, qa), (pb, qb) in zip(sub, a, b):
        if pa and qa and pb and qb:
            amb.append((g, n, float(x), float(y), float(r)))
        A_below += (x - y / 2) < LO
        A_above += (x + y / 2) > HI
    for k, v in zip(('A_ratio', 'A_band', 'A_both'), ca): tot[k] += v
    for k, v in zip(('B_ratio', 'B_band', 'B_both'), cb): tot[k] += v
    rs = [r for *_, r in sub]
    Ls = [float(y - x / 2) for _, _, x, y, _ in sub]
    Hs = [float(y + x / 2) for _, _, x, y, _ in sub]
    print('%-13s %4d | %4d %4d %4d    | %4d %4d %4d    | %.2f-%.2f   | %.3f-%.3f ; %.3f-%.3f' % (
        g, len(sub), *ca, *cb, min(rs), max(rs), min(Ls), max(Ls), min(Hs), max(Hs)))
tot['both_readings'] = len(amb)
print('totals:', tot)
print('reading A: rows with L<704:', A_below, ' rows with H>4032:', A_above)
print('rows passing both checks under both readings:', amb)

# same tests with the ratio column read as Vc/BW (i.e. header of ratio column inverted, MHz headers correct)
inv = sum(ratio_ok(y, x, r) for _, _, x, y, r in rows)
print('reading C (MHz headers kept, ratio column = Vc/BW): ratio ok', inv,
      '; band ok', sum(band_ok(x, y) for _, _, x, y, r in rows))

# Fig. 3 comparison: ranges of the two printed MHz columns and their extreme rows
xs = [r[2] for r in rows]; ys = [r[3] for r in rows]
print('"Vc" column range: %.2f-%.2f ; "BW" column range: %.2f-%.2f' % (min(xs), max(xs), min(ys), max(ys)))
for lab, k in (('min "Vc" col', min(range(len(rows)), key=lambda i: xs[i])),
               ('max "BW" col', max(range(len(rows)), key=lambda i: ys[i]))):
    g, n, x, y, r = rows[k]
    print(lab, '->', g, n, float(x), float(y), float(r))
# Fig. 4 text: MP-ASC relative bandwidth peaks near 0.75 and 1.09
h = {}
for g, n, x, y, r in rows:
    if g == 'MP-ASC':
        b = int(r * 20) / 20
        h[b] = h.get(b, 0) + 1
print('MP-ASC printed ratio histogram (bin 0.05):', ' '.join('%.2f:%d' % (float(k), h[k]) for k in sorted(h)))

# Fig. 2 worked example, eqs. (7)-(8): nu5=912, nu95=2184 -> BW90=1272, nu_c=1548
assert (2184 - 912, (2184 + 912) / 2) == (1272, 1548)
# controls for the tests themselves
assert ratio_ok(F(1548), F(1272), F('0.82')) and not ratio_ok(F(1272), F(1548), F('0.82'))
assert band_ok(F(1548), F(1272)) and not band_ok(F(1000), F(1000))
print('controls ok')
