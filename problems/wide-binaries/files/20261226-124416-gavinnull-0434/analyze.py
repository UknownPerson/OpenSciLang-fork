"""Exact-fraction analysis of the recount (verify.py output) and comparison with the
wide-shift-audit attachment counts.csv. Usage: python analyze.py recount.json [counts.csv]
"""
import csv
import json
import sys
from fractions import Fraction as Fr

STEPS = ['raw', 'A', 'P', 'Q', 'F', 'H']
NB = 10


def pct(x, d=5):
    return '%.*f' % (d, float(x) * 100)


def total_ratio(M, S):
    return Fr(sum(S), sum(M))


def decompose(M0, S0, M1, S1):
    """Exact two-order decomposition of R1-R0 over bins with M0,M1>0."""
    idx = [i for i in range(len(M0)) if M0[i] > 0 and M1[i] > 0]
    T0, T1 = sum(M0[i] for i in idx), sum(M1[i] for i in idx)
    w0 = {i: Fr(M0[i], T0) for i in idx}
    w1 = {i: Fr(M1[i], T1) for i in idx}
    r0 = {i: Fr(S0[i], M0[i]) for i in idx}
    r1 = {i: Fr(S1[i], M1[i]) for i in idx}
    R0 = sum(w0[i] * r0[i] for i in idx)
    R1 = sum(w1[i] * r1[i] for i in idx)
    within_old = sum(w0[i] * (r1[i] - r0[i]) for i in idx)
    comp_new = sum((w1[i] - w0[i]) * r1[i] for i in idx)
    comp_old = sum((w1[i] - w0[i]) * r0[i] for i in idx)
    within_new = sum(w1[i] * (r1[i] - r0[i]) for i in idx)
    assert R1 - R0 == within_old + comp_new == comp_old + within_new  # exact identities
    return dict(R0=R0, R1=R1, fixed=R0 + within_old, within_old=within_old, comp_new=comp_new,
                comp_old=comp_old, within_new=within_new, nbins=len(idx))


def main():
    res = json.load(open(sys.argv[1]))
    cm = {k: v[:NB] for k, v in res['main']['counts'].items()}
    cs = {k: v[:NB] for k, v in res['shift']['counts'].items()}
    print('invalid-separation rows main/shift:', {k: (res['main']['counts'][k][NB], res['shift']['counts'][k][NB]) for k in STEPS})
    print('totals main / shift / ratio%')
    for k in STEPS:
        print(' ', k, sum(cm[k]), sum(cs[k]), pct(total_ratio(cm[k], cs[k]), 4))
    print('per-bin ratios % (Q, F):')
    down = 0
    for i in range(NB):
        rq, rf = Fr(cs['Q'][i], cm['Q'][i]), Fr(cs['F'][i], cm['F'][i])
        down += rf < rq
        print('  bin', i, cm['Q'][i], cs['Q'][i], pct(rq, 5), cm['F'][i], cs['F'][i], pct(rf, 5), 'down' if rf < rq else 'up')
    print('bins where ratio fell Q->F:', down)
    print('weight of bin 0 in Q / F:', pct(Fr(cm['Q'][0], sum(cm['Q'])), 3), pct(Fr(cm['F'][0], sum(cm['F'])), 3))
    for a, b in (('A', 'P'), ('P', 'Q'), ('Q', 'F'), ('F', 'H')):
        d = decompose(cm[a], cs[a], cm[b], cs[b])
        print('%s->%s before %s  new-rates-old-weights %s  after %s | within(old w) %s comp(new r) %s | comp(old r) %s within(new w) %s'
              % (a, b, pct(d['R0'], 3), pct(d['fixed'], 3), pct(d['R1'], 3), pct(d['within_old']), pct(d['comp_new']),
                 pct(d['comp_old']), pct(d['within_new'])))
    # scale checks
    print('A 100-200k: %d/%d = %.5f' % (cs['A'][8], cm['A'][8], cs['A'][8] / cm['A'][8]))
    print('A >=100k: %d/%d = %.5f' % (cs['A'][8] + cs['A'][9], cm['A'][8] + cm['A'][9], (cs['A'][8] + cs['A'][9]) / (cm['A'][8] + cm['A'][9])))
    print('A >=200k: %.5f   Q 100-200k: %.5f' % (cs['A'][9] / cm['A'][9], cs['Q'][8] / cm['Q'][8]))
    a, p, q = [(sum(cs[k][4:6]), sum(cm[k][4:6])) for k in 'APQ']
    print('10-30k combined A %d/%d=%s%% P %d/%d=%s%% Q %d/%d=%s%%' % (a + (pct(Fr(*a), 2),) + p + (pct(Fr(*p), 3),) + q + (pct(Fr(*q), 3),)))
    # sky leave-one-out, exact
    for a, b in (('P', 'Q'), ('Q', 'F')):
        skm, sks = res['main']['sky'], res['shift']['sky']
        tot, win = [], []
        for reg in range(72):
            M0 = [cm[a][i] - skm[a][reg][i] for i in range(NB)]
            S0 = [cs[a][i] - sks[a][reg][i] for i in range(NB)]
            M1 = [cm[b][i] - skm[b][reg][i] for i in range(NB)]
            S1 = [cs[b][i] - sks[b][reg][i] for i in range(NB)]
            d = decompose(M0, S0, M1, S1)
            tot.append(d['R1'] - d['R0'])
            win.append(d['within_old'])
        print('leave-one-region-out %s->%s: total change [%s, %s] pp, within(old w) [%s, %s] pp, opposite signs in all 72: %s'
              % (a, b, pct(min(tot), 5), pct(max(tot), 5), pct(min(win), 5), pct(max(win), 5),
                 all(t > 0 and w < 0 for t, w in zip(tot, win))))
    print('sensitivity variants (main/shift totals, ratio%):')
    for k in ['Q_le14', 'P_ratio', 'P_ge20', 'Bclosedright_Q', 'F_noQ', 'onlyF_A']:
        print(' ', k, sum(cm[k]), sum(cs[k]), pct(total_ratio(cm[k], cs[k]), 4),
              'bins differ from base' if k == 'Bclosedright_Q' and cm[k] != cm['Q'] else '')
    print('checks main:', res['main']['checks'], res['main']['max'])
    print('checks shift:', res['shift']['checks'], res['shift']['max'])
    print('cross:', res['cross'])
    if len(sys.argv) > 2:
        rows = list(csv.DictReader(open(sys.argv[2], encoding='utf-8')))
        mism = 0
        for i in range(NB):
            for k in STEPS:
                col = 'rows' if k == 'raw' else k
                mine = (cm[k][i], cs[k][i])
                theirs = (int(rows[i][col + '_main']), int(rows[i][col + '_shift']))
                mism += mine != theirs
        print('cell mismatches vs counts.csv (120 cells as 60 main/shift pairs):', mism)
        # negative control: perturb one of their cells by +-1 -> must be detected
        for delta in (1, -1):
            rows[0]['F_shift'] = str(int(rows[0]['F_shift']) + delta)
            bad = sum((cm[k][i], cs[k][i]) != (int(rows[i][('rows' if k == 'raw' else k) + '_main']),
                                                int(rows[i][('rows' if k == 'raw' else k) + '_shift']))
                      for i in range(NB) for k in STEPS)
            print('  negative control F_shift[0]%+d -> mismatches %d' % (delta, bad))
            rows[0]['F_shift'] = str(int(rows[0]['F_shift']) - delta)


if __name__ == '__main__':
    main()
