"""Independent re-check of GLAMOS point mass balance releases against Geibel et al. (2022, ESSD 14, 3293-3312).
Usage: python -I audit.py <extracted_zip_dir>
  r2021: https://doi.glamos.ch/data/massbalance_point/massbalance_point_2021_r2021.zip (doi:10.18750/massbalance.point.2021.r2021)
  r2025: https://doi.glamos.ch/data/massbalance_point/massbalance_point_2025_r2025.zip (later release, for comparison)
Standard library only. Columns per README: ... mb_error; reading_error; density_error (all mm w.e.)."""
import os, sys, math, statistics as st
from collections import Counter, defaultdict

root = sys.argv[1]
# data columns after the name, in README order (an extra error_evaluation_method column in r2025 is ignored)
W = [('name', 0), ('date0', 0), ('time0', 0), ('date1', 0), ('time1', 0), ('period', 0), ('dq', 0), ('x', 0), ('y', 0),
     ('z', 0), ('pq', 0), ('raw', 0), ('rho', 0), ('densq', 0), ('we', 0), ('mq', 0), ('mt', 0), ('err', 0), ('rerr', 0), ('derr', 0)]


def num(s):
    s = s.strip()
    try:
        return float(s)
    except ValueError:
        return float('nan')


rows, prod = [], Counter()
nfiles = Counter()
for cat in ('annual', 'winter', 'intermediate'):
    for fn in sorted(os.listdir(os.path.join(root, cat))):
        nfiles[cat] += 1
        lines = open(os.path.join(root, cat, fn), encoding='latin-1').read().splitlines()
        hdr = lines[3].split('production-date')
        pdate = hdr[1].split(';')[0].strip() if len(hdr) > 1 else 'other'
        for ln, line in enumerate(lines, 1):
            if line.startswith('#') or not line.strip():
                continue
            # the data lines do not follow the README Fortran widths exactly, so split on whitespace;
            # the name may contain blanks, so locate date0 as the first 8-digit token followed (after time0) by date1
            tok = line.split()
            isdate = lambda s: len(s) == 8 and s.isdigit()
            i = next((j for j in range(1, len(tok) - 2) if isdate(tok[j]) and isdate(tok[j + 2])), None)
            if i is None:
                prod['UNPARSED:' + fn] += 1
                continue
            keys = [k for k, _ in W if k][1:]
            r = dict(zip(keys, tok[i:i + len(keys)]))
            r['name'] = ' '.join(tok[:i])
            for k in r:
                if k not in ('name', 'date0', 'date1', 'time0', 'time1'):
                    r[k] = num(r[k])
            r.update(cat=cat, file=fn, line=ln, glacier=fn.rsplit('_', 1)[0], year=int(r['date1'][:4]), prod=pdate)
            rows.append(r)
            prod[pdate] += 1

ok = lambda v: not math.isnan(v)
print('== A. counts ==')
for cat in ('annual', 'winter', 'intermediate'):
    rc = [r for r in rows if r['cat'] == cat]
    print(cat, 'files', nfiles[cat], 'rows', len(rc), 'glaciers', len({r['glacier'] for r in rc}))
print('total rows', len(rows), 'glaciers', len({r['glacier'] for r in rows}), '| paper Sect.4.1: 62304 = 10433 + 39873 + 11998')
print('production-date stamps (rows):', dict(prod))

print('\n== B. Eq.(2) literal vs archive quadrature ==')
good = [r for r in rows if all(ok(r[k]) for k in ('err', 'rerr', 'derr'))]
dev = [abs(r['err'] - math.hypot(r['rerr'], r['derr'])) for r in good]
print('rows with err/rerr/derr', len(good), 'max |err-hypot|', max(dev), 'n(>1.5)', sum(d > 1.5 for d in dev))
# literal Eq.(2) in m w.e. with sigma_density as relative fraction = derr/|we|
neg = [r for r in good if ok(r['we']) and r['we'] < 0]
lit_neg = shrink = 0
for r in neg:
    sd_rel = r['derr'] / abs(r['we'])
    rad = (r['rerr'] / 1000) ** 2 + sd_rel ** 2 * (r['we'] / 1000)
    lit_neg += rad < 0
    shrink += rad < (r['rerr'] / 1000) ** 2
print('b<0 rows', len(neg), '| literal radicand<0 (archive-implied rel. sigma_density):', lit_neg,
      '| literal radicand < sigma_reading^2 (incl. negative radicands):', shrink)
tbl1 = {0: .12, 1: .015, 2: .05, 3: .08, 4: .12, 5: .10, 6: .12}
lit_neg_t1 = sum(1 for r in neg if ok(r['densq']) and (r['rerr'] / 1000) ** 2 + tbl1[int(r['densq'])] ** 2 * r['we'] / 1000 < 0)
lit_neg_t1a = sum(1 for r in neg if r['cat'] == 'annual' and ok(r['densq']) and (r['rerr'] / 1000) ** 2 + tbl1[int(r['densq'])] ** 2 * r['we'] / 1000 < 0)
print('literal radicand<0 with Table 1 percentages: all', lit_neg_t1, 'annual', lit_neg_t1a)

print('\n== C. implied relative density error by density_quality (derr / (|raw|*rho/100)) ==')
by = defaultdict(list)
for r in good:
    if ok(r['raw']) and ok(r['rho']) and r['raw'] != 0 and ok(r['densq']):
        by[int(r['densq'])].append(r['derr'] / (abs(r['raw']) * r['rho'] / 100))
for q in sorted(by):
    c = Counter(round(v, 2) for v in by[q])
    print('dens_q', q, 'n', len(by[q]), 'Table1', tbl1.get(q), 'most common implied:', c.most_common(3))
mt7 = [r for r in good if r['mt'] == 7]
print('meas_t=7 rows', len(mt7), 'example rerr/(rho/100) cm:', Counter(round(r['rerr'] / (r['rho'] / 100), 1) for r in mt7 if r['dq'] == 1 and r['mq'] == 1).most_common(3))
print('meas_t codes', dict(Counter(r['mt'] for r in rows)))
print('meas_q codes', dict(Counter(r['mq'] for r in rows)))

print('\n== D. density model actually used for dens_q=6 ==')
for cat in ('winter', 'annual', 'intermediate'):
    d6 = [r for r in rows if r['cat'] == cat and r['densq'] == 6 and ok(r['rho'])]
    if not d6:
        continue
    res_readme, res_eq1 = [], []
    for r in d6:
        doy = __import__('datetime').date(int(r['date1'][:4]), int(r['date1'][4:6]), int(r['date1'][6:])).timetuple().tm_yday
        res_readme.append(r['rho'] - (331 + 0.5959 * doy + 0.0121 * r['z']))
        if ok(r['raw']):
            res_eq1.append(r['rho'] - (258 + 1.22 * doy + 0.01 * r['z'] + 0.14 * abs(r['raw'])))
    rho = [r['rho'] for r in d6]
    print(cat, 'n', len(d6), '| |rho-README|<=1:', sum(abs(v) <= 1 for v in res_readme), '<=2:', sum(abs(v) <= 2 for v in res_readme),
          '| |rho-Eq1|<=2:', sum(abs(v) <= 2 for v in res_eq1), 'median |rho-Eq1|', round(st.median(abs(v) for v in res_eq1), 1),
          '| rho mean', round(st.mean(rho), 1), 'min', min(rho), 'max', max(rho), 'n(rho==539)', sum(v == 539 for v in rho), 'n(<539)', sum(v < 539 for v in rho))

print('\n== E. unit consistency raw*rho/100 vs mb_we ==')
uc = [r for r in rows if all(ok(r[k]) for k in ('raw', 'rho', 'we')) and r['we'] != 0 and r['raw'] != 0]
ratio10 = [r for r in uc if 9.5 < (r['raw'] * r['rho'] / 100) / r['we'] < 10.5]
print('rows with ratio ~10:', len(ratio10), Counter((r['file']) for r in ratio10))
un = [r for r in rows if r['file'] == 'unteraar_annual.dat']
print('unteraar_annual rows', len(un), 'years', sorted({r['year'] for r in un}), 'raw range', min(r['raw'] for r in un), max(r['raw'] for r in un),
      'we range', min(r['we'] for r in un), max(r['we'] for r in un))
wr = min(un, key=lambda r: r['raw'])
print('min-raw row L%d' % wr['line'], {k: wr[k] for k in ('name', 'date0', 'date1', 'raw', 'rho', 'densq', 'we', 'err', 'rerr', 'derr')})
signflip = [r for r in uc if r['raw'] * r['we'] < 0]
print('sign flips raw*we<0:', len(signflip), Counter(r['file'] for r in signflip))
print('raw==0 & we!=0 (anomaly predicate; rows with raw==0 and we==0 are not counted):', sum(1 for r in rows if r['raw'] == 0 and ok(r['we']) and r['we'] != 0))
print('negative period rows:', Counter(r['file'] for r in rows if ok(r['period']) and r['period'] < 0))

print('\n== F. effect of Unteraar on annual uncertainty statistics ==')
ann = [r for r in rows if r['cat'] == 'annual' and ok(r['err'])]


def fixed_err(r):
    # only for Unteraar rows whose density error is ~10x the archive's own 2 % ice rule (r2021): recompute it
    # from |mb_we| with 2 %, keep reading error; rows without the inflation (e.g. r2025) are left unchanged
    if r['file'] == 'unteraar_annual.dat' and r['we'] and r['derr'] / (0.02 * abs(r['we'])) > 5:
        return math.hypot(r['rerr'], 0.02 * abs(r['we']))
    return r['err']


e_arch = [r['err'] for r in ann]
e_fix = [fixed_err(r) for r in ann]
print('annual n', len(ann), 'mean err archived', round(st.mean(e_arch), 2), 'corrected', round(st.mean(e_fix), 2),
      '| median archived', st.median(e_arch), 'corrected', st.median(e_fix))
print('unteraar mean err archived', round(st.mean(r['err'] for r in un), 2), 'corrected', round(st.mean(fixed_err(r) for r in un), 2),
      'ratio of means', round(st.mean(r['err'] for r in un) / st.mean(fixed_err(r) for r in un), 3))
red = sum(r['err'] - fixed_err(r) for r in un)
print('total reduction from Unteraar rows only', round(red, 2), 'mm; / annual n =', round(red / len(ann), 3), 'mm')
d90 = [r for r in ann if 1991 <= r['year'] <= 2000]
d90b = [r for r in ann if 1990 <= r['year'] <= 1999]
for lab, dd in (('1991-2000 (date1 year)', d90), ('1990-1999', d90b)):
    print(lab, 'n', len(dd), 'mean err archived', round(st.mean(r['err'] for r in dd), 2), 'corrected', round(st.mean(fixed_err(r) for r in dd), 2))
abl = [r for r in ann if ok(r['we']) and r['we'] < 0]
acc = [r for r in ann if ok(r['we']) and r['we'] > 0]
for lab, dd in (('ablation', abl), ('accumulation', acc)):
    print(lab, 'n', len(dd), 'mean err', round(st.mean(r['err'] for r in dd), 1), 'mean(err)/mean(|we|) %',
          round(100 * st.mean(r['err'] for r in dd) / st.mean(abs(r['we']) for r in dd), 2),
          'corrected', round(100 * st.mean(fixed_err(r) for r in dd) / st.mean(abs(r['we']) for r in dd), 2),
          '| mean(err/|we|) %', round(100 * st.mean(r['err'] / abs(r['we']) for r in dd), 2))
win = [r for r in rows if r['cat'] == 'winter' and ok(r['err'])]
print('winter n', len(win), 'mean err', round(st.mean(r['err'] for r in win), 1), 'median', st.median(r['err'] for r in win))

print('\n== G. Table 2 direct snow densities (dens_q=2, we>100 mm) per decade ==')
for cat in ('annual', 'winter', 'intermediate'):
    c = Counter()
    for r in rows:
        if r['cat'] == cat and r['densq'] == 2 and ok(r['we']) and r['we'] > 100 and 1951 <= r['year'] <= 2020:
            c[(r['year'] - 1951) // 10] += 1
    tot = sum(1 for r in rows if r['cat'] == cat and r['densq'] == 2 and ok(r['we']) and r['we'] > 100)
    print(cat, 'all years', tot, '| 1951-2020 by decade', [c[i] for i in range(7)], 'sum', sum(c.values()))
print('paper Table 2: n_ann 15,50,42,35,37,54,77 (310); n_win 41,40,19,14,20,103,211 (448); Sect 3.2.3: 344 annual, 471 winter')

print('\n== H. supplementary ==')
r10 = [r['derr'] / (0.02 * abs(r['we'])) for r in un]
print('unteraar derr/(0.02|we|): min %.3f max %.3f; all dens_q:' % (min(r10), max(r10)), Counter(r['densq'] for r in un))
print('unteraar mb_err ratio archived/corrected: min %.2f max %.2f' % (min(r['err'] / fixed_err(r) for r in un), max(r['err'] / fixed_err(r) for r in un)))
a539 = Counter(r['densq'] for r in rows if r['cat'] == 'annual' and r['rho'] == 539)
print('annual rows with rho==539 by dens_q:', dict(a539))
accn = [r for r in rows if r['cat'] == 'annual' and ok(r['we']) and r['we'] > 0]
print('annual accumulation rows by dens_q:', dict(Counter(r['densq'] for r in accn)))
q = st.quantiles(e_arch, n=40)
print('annual err percentiles 2.5/25/50/75/97.5:', q[0], st.quantiles(e_arch, n=4), q[-1])
print('ablation median(err/|we|) %', round(100 * st.median(r['err'] / abs(r['we']) for r in abl), 2), 'accumulation', round(100 * st.median(r['err'] / abs(r['we']) for r in acc), 2))

print('\n== I. dens_q=6 against later-release README formula and paper Eq.(1) ==')
import datetime
def doy(r):
    return datetime.date(int(r['date1'][:4]), int(r['date1'][4:6]), int(r['date1'][6:])).timetuple().tm_yday
for cat in ('winter', 'annual'):
    d6 = [r for r in rows if r['cat'] == cat and r['densq'] == 6 and ok(r['rho']) and ok(r['raw'])]
    rn = [abs(r['rho'] - (257.662 + 1.2169 * doy(r) - 0.0085 * r['z'] + 0.1394 * abs(r['raw']))) for r in d6]
    rp = [abs(r['rho'] - (258 + 1.22 * doy(r) + 0.01 * r['z'] + 0.14 * abs(r['raw']))) for r in d6]
    print(cat, 'n', len(d6), '| <=2 kg/m3 of r2025-README regression:', sum(v <= 2 for v in rn), '| <=2 of paper Eq.1:', sum(v <= 2 for v in rp),
          '| rho==539:', sum(r['rho'] == 539 for r in d6))
upto = [r for r in rows if r['year'] <= 2021]
print('rows with date1 year <= 2021 by category:', dict(Counter(r['cat'] for r in upto)))
print('dens_q=1 implied pct (rows<=2021):', Counter(round(r['derr'] / (abs(r['raw']) * r['rho'] / 100), 3) for r in upto if r['densq'] == 1 and ok(r['raw']) and r['raw'] != 0 and ok(r['derr'])).most_common(3))

print('\n== J. OLS refit of winter density on DOY, z, snow depth (dens_q=2, we>100 mm, winter files) ==')
def ols(X, y):
    k = len(X[0]); A = [[sum(a[i] * a[j] for a in X) for j in range(k)] for i in range(k)]; b = [sum(a[i] * v for a, v in zip(X, y)) for i in range(k)]
    for c in range(k):  # Gauss-Jordan
        p = max(range(c, k), key=lambda r_: abs(A[r_][c])); A[c], A[p] = A[p], A[c]; b[c], b[p] = b[p], b[c]
        for r_ in range(k):
            if r_ != c:
                f = A[r_][c] / A[c][c]; A[r_] = [x - f * yv for x, yv in zip(A[r_], A[c])]; b[r_] -= f * b[c]
    beta = [b[i] / A[i][i] for i in range(k)]
    yh = [sum(bi * xi for bi, xi in zip(beta, a)) for a in X]; my = sum(y) / len(y)
    r2 = 1 - sum((u - v) ** 2 for u, v in zip(y, yh)) / sum((u - my) ** 2 for u in y)
    return beta, r2
w2 = [r for r in rows if r['cat'] == 'winter' and r['densq'] == 2 and ok(r['we']) and r['we'] > 100 and ok(r['raw']) and ok(r['z'])]
beta, r2 = ols([[1, doy(r), r['z'], abs(r['raw'])] for r in w2], [r['rho'] for r in w2])
print('n', len(w2), 'rho = %.2f + %.4f*doy + %.4f*z + %.4f*d ; R2 %.3f' % (*beta, r2))

print('\n== K. dens_q=6 density_error: r2021 README L92 formula vs flat percentages ==')
# README_point.txt (r2021) L92: density uncertainty 24 + 0.038*doy + 0.009*z [kg/m3]; in mm w.e. times |mb_raw| [cm] / 100
for cat in ('winter', 'annual', 'intermediate'):
    d6 = [r for r in good if r['cat'] == cat and r['densq'] == 6 and ok(r['raw']) and ok(r['rho']) and r['raw'] != 0]
    if not d6:
        continue
    f92 = [abs(r['derr'] - (24 + 0.038 * doy(r) + 0.009 * r['z']) * abs(r['raw']) / 100) for r in d6]
    f10 = [abs(r['derr'] - 0.10 * abs(r['raw']) * r['rho'] / 100) for r in d6]
    f12 = [abs(r['derr'] - 0.12 * abs(r['raw']) * r['rho'] / 100) for r in d6]
    print(cat, 'n', len(d6), '| derr within 2 mm of README-L92 formula:', sum(v <= 2 for v in f92),
          '| of 10 %:', sum(v <= 2 for v in f10), '| of 12 %:', sum(v <= 2 for v in f12))
al = [r for r in good if r['file'] == 'aletsch_winter.dat' and r['date1'] == '19190409' and r['densq'] == 6]
for r in al[:1]:
    print('aletsch_winter 19190409 L%d: raw %g rho %g derr %g | L92 %.2f | 10%% %.1f | 12%% %.2f' % (
        r['line'], r['raw'], r['rho'], r['derr'], (24 + 0.038 * doy(r) + 0.009 * r['z']) * abs(r['raw']) / 100,
        0.10 * abs(r['raw']) * r['rho'] / 100, 0.12 * abs(r['raw']) * r['rho'] / 100))

print('\n== L. replacing vs excluding Unteraar; zero raw; dens_q=4 tolerance counts; 9.55x ties ==')
inflated = lambda r: fixed_err(r) != r['err']
for lab, dd in (('all annual', ann), ('1990-1999', d90b), ('ablation', abl)):
    kept = [r for r in dd if not inflated(r)]
    tail = ['| excluded mean(err)/mean(|we|) %', round(100 * st.mean(r['err'] for r in kept) / st.mean(abs(r['we']) for r in kept), 2)] if lab == 'ablation' else []
    print(lab, 'n', len(dd), 'archived', round(st.mean(r['err'] for r in dd), 2), '| replaced', round(st.mean(fixed_err(r) for r in dd), 2),
          '| excluded n', len(kept), round(st.mean(r['err'] for r in kept), 2), *tail)
print('raw==0 rows (any we) by category:', dict(Counter(r['cat'] for r in rows if r['raw'] == 0)),
      '| of which we!=0:', sum(1 for r in rows if r['raw'] == 0 and ok(r['we']) and r['we'] != 0))
d4 = [r for r in good if r['densq'] == 4 and ok(r['raw']) and ok(r['rho'])]
print('dens_q=4 rows incl. raw==0:', len(d4), '| raw==0:', sum(r['raw'] == 0 for r in d4))
for p in (.08, .10, .12):
    print('  derr within 1/2 mm of %d %%:' % (100 * p), sum(abs(r['derr'] - p * abs(r['raw']) * r['rho'] / 100) <= 1 for r in d4),
          sum(abs(r['derr'] - p * abs(r['raw']) * r['rho'] / 100) <= 2 for r in d4))
rat = sorted((r['err'] / fixed_err(r), r['line']) for r in un)
print('unteraar rows with ratio rounding to >=9.55:', [(round(v, 4), ln) for v, ln in rat if round(v, 2) >= 9.55],
      '| >=9.5:', sum(v >= 9.5 for v, _ in rat), '| >=9.0:', sum(v >= 9.0 for v, _ in rat), '| median', round(st.median(v for v, _ in rat), 2))
