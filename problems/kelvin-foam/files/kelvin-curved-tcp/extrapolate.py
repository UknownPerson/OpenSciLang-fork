"""Richardson extrapolation of the relaxed S(m) to m -> infinity.
Error model S(m) = S_inf + a/m^2 + b/m^4 (piecewise-linear interpolation of
smooth films).  Reports the two finest levels (h^2 fit), the three finest
(h^2 + h^4 fit) and the observed convergence ratio.
usage: python extrapolate.py runs_*.jsonl"""
import json
import sys

rows = {}
for p in sys.argv[1:]:
    for line in open(p):
        r = json.loads(line)
        rows.setdefault(r['name'], {})[r['m']] = r
print('%-7s %-28s %-15s %-15s %-15s %s' % ('name', 'S(m) for m = ...', 'S_inf(h2)', 'S_inf(h2+h4)', 'diff', 'ratio'))
for name, d in rows.items():
    ms = sorted(d)
    S = [d[m]['S'] for m in ms]
    m1, m2 = ms[-2], ms[-1]
    r2 = (m2 ** 2 * S[-1] - m1 ** 2 * S[-2]) / (m2 ** 2 - m1 ** 2)
    r3, ratio = float('nan'), float('nan')
    if len(ms) >= 3 and ms[-1] == 2 * ms[-2] == 4 * ms[-3]:
        a, b, c = S[-3], S[-2], S[-1]
        e1, e2 = (4 * b - a) / 3, (4 * c - b) / 3     # h^2 eliminated
        r3 = (16 * e2 - e1) / 15                      # h^4 eliminated
        ratio = (a - b) / (b - c)
    print('%-7s %-28s %.9f    %.9f    %.1e        %.2f' % (
        name, ' '.join('%d:%.9f' % (m, s) for m, s in zip(ms, S)), r2, r3, abs(r2 - r3), ratio))
    for m in ms:
        w = d[m]['winding_minmax']
        assert abs(w[0] - 1) < 1e-9 and abs(w[1] - 1) < 1e-9, (name, m, w)
        assert d[m]['vol_rel_spread'] < 1e-12 and d[m]['final_grad'] < 1e-9, (name, m)
print('all runs: winding numbers = 1 to 1e-9, relative volume spread < 1e-12, KKT gradient < 1e-9')
