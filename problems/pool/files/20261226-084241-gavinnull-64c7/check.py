"""Re-check the proper-motion agreement in Song et al. (2025, Universe 11, 358), Table 1,
using Gaia DR3 standard errors from the ESA archive.

Usage: python check.py table1.tsv gaia_dr3.csv
table1.tsv: Table 1 rows transcribed from the MDPI HTML (minus signs -> ASCII).
gaia_dr3.csv: ESA TAP output of gaiadr3.gaia_source for the same source_id values.
Brackets are read as an uncertainty in the last printed digit, e.g. 121.65(6) = 121.65 +- 0.06.
"""
import csv
import sys
from math import sqrt


def val(tok):
    # Returns (value, error) or None for "-"
    if tok == '-':
        return None
    v, e = tok[:-1].split('(')
    dec = len(v.split('.')[1]) if '.' in v else 0
    return float(v), int(e) * 10.0 ** (-dec)


def z(a, g, sa, sg):
    return (g - a) / sqrt(sa * sa + sg * sg)


rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8')]
dr3 = {r['source_id']: r for r in csv.DictReader(open(sys.argv[2], encoding='utf-8'))}
assert len(rows) == 58 and all(r[1] in dr3 for r in rows)

print('1) J0437-4715, one axis at a time, errors combined in quadrature (mas/yr)')
r = next(r for r in rows if r[0] == 'J0437-4715')
d = dr3[r[1]]
assert d['ref_epoch'] == '2016.0'
for ax, ia, ig, key in (('RA*', 4, 6, 'pmra'), ('Dec', 5, 7, 'pmdec')):
    (a, sa), (g, sg) = val(r[ia]), val(r[ig])
    G, sG = float(d[key]), float(d[key + '_error'])
    print(f'  {ax}: printed z={z(a, g, sa, sg):.3f}; DR3 error only z={z(a, g, sa, sG):.3f}; '
          f'DR3 value+error z={z(a, G, sa, sG):.3f}')
    # ATNF 2.6.0 errors (0.0006, 0.0007) instead of the printed (0.05)
    sa26 = {'pmra': 0.0006, 'pmdec': 0.0007}[key]
    print(f'       with ATNF v2.6.0 error {sa26}: printed-G z={z(a, g, sa26, sg):.3f}; '
          f'DR3 value+error z={z(a, G, sa26, sG):.3f}')
    # Half-last-digit rounding window on printed values, DR3 error
    lo, hi = abs(g - a) - 0.01, abs(g - a) + 0.01
    print(f'       |z| range after +-0.005 rounding of both values, DR3 error: '
          f'{lo / sqrt(sa**2 + sG**2):.3f} to {hi / sqrt(sa**2 + sG**2):.3f}')

print('\n2) Printed Gaia error / DR3 error, all rows')
ratios = []
for r in rows:
    d = dr3[r[1]]
    for col, key in ((3, 'parallax'), (6, 'pmra'), (7, 'pmdec')):
        p = val(r[col])
        if p is None:
            continue
        ratios.append((p[1] / float(d[key + '_error']), r[0], key, r[col], float(d[key + '_error'])))
near1 = [x for x in ratios if 0.5 <= x[0] <= 2]
print(f'  {len(ratios)} error entries; {len(near1)} within factor 2 of DR3; '
      f'{sum(x[0] < 0.5 for x in ratios)} below 0.5; {sum(8 < x[0] < 12 for x in ratios)} between 8 and 12; '
      f'{sum(2 < x[0] <= 8 for x in ratios)} between 2 and 8')
for x in sorted(ratios):
    if not 0.5 <= x[0] <= 2:
        print(f'  {x[1]:<11} {x[2]:<8} printed {x[3]:<11} DR3 err {x[4]:.4f}  ratio {x[0]:.3f}')

print('\n3) Rows with both ATNF and Gaia proper motions: max |z| over the two axes')
print('  PSR          printed  DR3-err  DR3-full')
npr = ndr = n = 0
for r in rows:
    if r[4] == '-' or r[6] == '-':
        continue
    d = dr3[r[1]]
    out = []
    for mode in ('printed', 'dr3err', 'dr3full'):
        zs = []
        for ia, ig, key in ((4, 6, 'pmra'), (5, 7, 'pmdec')):
            (a, sa), (g, sg) = val(r[ia]), val(r[ig])
            if mode != 'printed':
                sg = float(d[key + '_error'])
            if mode == 'dr3full':
                g = float(d[key])
            zs.append(abs(z(a, g, sa, sg)))
        out.append(max(zs))
    n += 1
    npr += out[0] <= 3
    ndr += out[2] <= 3
    flag = '' if out[2] <= 3 else '  >3 with DR3'
    print(f'  {r[0]:<11} {out[0]:8.2f} {out[1]:8.2f} {out[2]:8.2f}{flag}')
print(f'  pass |z|<=3 on both axes: printed {npr}/{n}, DR3 value+error {ndr}/{n}')
noA = [r for r in rows if r[4] == '-']
print(f'  rows without ATNF proper motion: {len(noA)}; of these without Gaia parallax and proper motion: '
      + ', '.join(r[0] for r in noA if r[3] == '-' and r[6] == '-'))

print('\n4) 2-D D^2 with DR3 value, error and pmra_pmdec_corr, ATNF correlation set to 0 or 0.98')
for psr in ('J0437-4715', 'J1036-4353', 'J0337+1715'):
    r = next(r for r in rows if r[0] == psr)
    d = dr3[r[1]]
    (a1, s1), (a2, s2) = val(r[4]), val(r[5])
    g1, g2 = float(d['pmra']), float(d['pmdec'])
    e1, e2, rho = float(d['pmra_error']), float(d['pmdec_error']), float(d['pmra_pmdec_corr'])
    res = []
    for rhoA in (0.0, 0.98):
        u, v, w = s1**2 + e1**2, s2**2 + e2**2, rho * e1 * e2 + rhoA * s1 * s2
        x, y = g1 - a1, g2 - a2
        res.append((v * x * x - 2 * w * x * y + u * y * y) / (u * v - w * w))
    print(f'  {psr}: D2(rhoA=0)={res[0]:.4f}  D2(rhoA=0.98)={res[1]:.4f}')
