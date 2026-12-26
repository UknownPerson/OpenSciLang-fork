"""Trend significance checks for Han et al. (2021) ESSD 13, 3513-3524.
Usage: python stats.py fig7_digitized.tsv
(1) algebraic: t of OLS slope from printed slope b and printed +- SD (n = 18), assuming the
    +- value is the interannual SD of the domain-mean series;
(2) digitized Fig. 7 series: OLS slope, SE, t, two-sided p (df = 16), plus lag-1 autocorrelation."""
import sys, math
from collections import defaultdict
from scipy import stats
import numpy as np

n = 18
t_years = np.arange(2001, 2019)
Sxx = float(((t_years - t_years.mean()) ** 2).sum())
tcrit = stats.t.ppf(0.975, n - 2)
print(f'n={n} Sxx={Sxx} t_crit(0.975, df=16)={tcrit:.4f}')


def t_from_b_sd(b, sd):
    sse = (n - 1) * sd ** 2 - b ** 2 * Sxx
    se = math.sqrt(sse / (n - 2) / Sxx)
    t = b / se
    return t, 2 * stats.t.sf(abs(t), n - 2)


def sd_max_for_sig(b):
    # largest SD with |t| >= tcrit
    # |b|/sqrt(((n-1)sd^2 - b^2 Sxx)/((n-2)Sxx)) = tcrit
    return math.sqrt((b ** 2 * Sxx * (n - 2) / tcrit ** 2 + b ** 2 * Sxx) / (n - 1))


print('\n(1) algebraic, printed values')
for name, b, sd in [('Entire annual (Sect 3.2)', -1.45, 23), ('Entire annual (Sect 5)', -1.45, 22),
                    ('Spring', -0.82, 10), ('Summer', -0.79, 12), ('Autumn', 0.10, 5), ('Winter', 0.06, 4)]:
    t, p = t_from_b_sd(b, sd)
    print(f'  {name:26s} b={b:6.2f} SD={sd:3d}  t={t:6.3f} p={p:.3f}  SD needed for p<0.05: <= {sd_max_for_sig(b):.2f}')

data = defaultdict(dict)
for line in open(sys.argv[1], encoding='utf-8-sig'):
    if line.startswith('#') or not line.strip():
        continue
    name, yr, v = line.split('\t')[:3]
    data[name][int(yr)] = float(v)

print('\n(2) digitized Fig. 7 series')
ser = {}
for name, d in data.items():
    y = np.array([d[yr] for yr in t_years])
    ser[name] = y
    r = stats.linregress(t_years, y)
    e = y - (r.intercept + r.slope * t_years)
    r1 = np.corrcoef(e[:-1], e[1:])[0, 1]
    # effective n (lag-1 AR) adjustment, for reference only
    neff = n * (1 - r1) / (1 + r1)
    print(f'  {name:7s} mean={y.mean():6.2f} SD={y.std(ddof=1):6.2f} slope={r.slope:6.3f} SE={r.stderr:5.3f} '
          f't={r.slope / r.stderr:6.3f} p={r.pvalue:.3f} lag1_resid_r={r1:5.2f}')

    # Mann-Kendall (no ties correction needed for continuous data)
    s = sum(np.sign(y[j] - y[i]) for i in range(n) for j in range(i + 1, n))
    var = n * (n - 1) * (2 * n + 5) / 18
    z = (s - np.sign(s)) / math.sqrt(var)
    print(f'           Mann-Kendall S={s:.0f} Z={z:.3f} p={2 * stats.norm.sf(abs(z)):.3f}')

e, w, ea = ser['Entire'], ser['West'], ser['East']
A = np.vstack([w - ea]).T
wfit = np.linalg.lstsq(A, e - ea, rcond=None)[0][0]
print(f'\n  Entire ~ w*West + (1-w)*East: w = {wfit:.3f}, RMS resid = '
      f'{np.sqrt(np.mean((e - (wfit * w + (1 - wfit) * ea)) ** 2)):.2f} mm; '
      f'w=0.5 RMS = {np.sqrt(np.mean((e - 0.5 * (w + ea)) ** 2)):.2f} mm; '
      f'w=0.409 RMS = {np.sqrt(np.mean((e - (0.409 * w + 0.591 * ea)) ** 2)):.2f} mm')
seas = ser['Spring'] + ser['Summer'] + ser['Autumn'] + ser['Winter']
print(f'  sum of seasonal anomalies vs annual: corr={np.corrcoef(seas, e)[0, 1]:.3f}, '
      f'SD(sum)={seas.std(ddof=1):.2f}, RMS diff={np.sqrt(np.mean((seas - e) ** 2)):.2f} mm, '
      f'slope(sum)={stats.linregress(t_years, seas).slope:.3f}')
print('\nSeasonal totals check (Sect 3.2): 140+256+84+34 =', 140 + 256 + 84 + 34,
      '; spring+summer share of 496 / 514 / 515:', [round(396 / x * 100, 2) for x in (496, 514, 515)],
      '; 1238.3/2.5e6 km2 =', round(1238.3e9 / 2.5e12 * 1e3, 1), 'mm; 1287.5/2.5e6 km2 =', round(1287.5e9 / 2.5e12 * 1e3, 1), 'mm')

print('\n(3) sensitivity of the Entire-TP test')
rng = np.random.default_rng(0)
ps = []
for _ in range(5000):
    y = e + rng.uniform(-1.0, 1.0, n)  # +-1 mm digitizing error on every point
    y[8] = e[8] + rng.uniform(-3, 3)  # 2009 manual reading, +-3 mm
    ps.append(stats.linregress(t_years, y).pvalue)
print(f'  Entire p with +-1 mm noise (2009 +-3 mm): min {min(ps):.3f}, 5th pct {np.percentile(ps, 5):.3f}, median {np.median(ps):.3f}')
for wv in (0.408, 0.460):
    y = wv * w + (1 - wv) * ea
    r = stats.linregress(t_years, y)
    print(f'  re-weighted Entire with w_West={wv}: slope={r.slope:.3f} p={r.pvalue:.3f} SD={y.std(ddof=1):.2f}')
print(f'  printed-slope blend 0.408*(-5.52)+0.592*2.62 = {0.408 * -5.52 + 0.592 * 2.62:.3f}; 0.5/0.5 = {(-5.52 + 2.62) / 2:.3f}')

print('\n(4) Eq. (8) flat-terrain check (lambda=0 -> Eq. 7 gives z0m_eff = z0m)')
h, z0m, z0h = 100.0, 0.05, 0.005
rhs = math.log(h / (2 * z0h) + 1) * math.log(h / (2 * z0m) + 1) / math.log(h / z0m + 1)
z0h_eff = h / (2 * (math.exp(rhs) - 1))
print(f'  as printed: z0h_eff = {z0h_eff:.5f} m vs z0h = {z0h} m ({(z0h_eff / z0h - 1) * 100:+.1f} %)')
rhs2 = math.log(h / (2 * z0h) + 1) * math.log(h / (2 * z0m) + 1) / math.log(h / (2 * z0m) + 1)
print(f'  with 2 in the denominator: z0h_eff = {h / (2 * (math.exp(rhs2) - 1)):.5f} m')
