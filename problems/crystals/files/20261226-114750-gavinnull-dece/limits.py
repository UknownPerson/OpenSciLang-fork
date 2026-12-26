"""Floating-point sensitivity of the lj-weighted-centres LP (not a proof).

Loads find.py of lj-weighted-centres (CC BY 4.0, UknownPerson) from its source text,
optionally replacing its ordinary-conflict factor 2.5, and re-solves the LP
(degree 80, scale 2, the record's own 345-term candidate pool) under one change at a time.
Usage: python limits.py [path/to/find.py] [variant ...]
"""
import os, sys, types
for key in 'OPENBLAS_NUM_THREADS OMP_NUM_THREADS MKL_NUM_THREADS'.split():
    os.environ[key] = '1'
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
src_path = args.pop(0) if args and args[0].endswith('.py') else os.path.join(here, '..', 'lj-weighted-centres', 'find.py')
SOURCE = open(src_path, encoding='utf-8').read()
SIN13 = 2 * np.sin(np.radians(57.1367031) / 2)   # Tammes N=13 angle (Musin-Tarasov 2012)


def load(order=2.5):
    s = SOURCE
    if order != 2.5:
        for old in ('2.5*(short+med)', '2.5*z*short', '&(z>0),2.5*('):
            assert s.count(old) == 1, old
            s = s.replace(old, old.replace('2.5', repr(order)))
    m = types.ModuleType('wc')
    m.__file__ = src_path
    exec(compile(s, src_path, 'exec'), m.__dict__)
    return m


def tammes_layers(F, conf):
    """Rows (a,m,b,12,-1,dd): prize P(t) on [a,b], -15 for r<=0.91, -conf for 0.91<r<dd."""
    base = F.values

    def values(r, terms):
        out = np.zeros((len(r), len(terms)))
        old = [i for i, x in enumerate(terms) if x[4] >= 0]
        new = [i for i, x in enumerate(terms) if x[4] < 0]
        if old:
            out[:, old] = base(r, [terms[i] for i in old])
        if new:
            d = np.asarray([terms[i] for i in new], float)
            a, mm, b = (d[:, :3].T / 1e4) ** 2
            dd = d[:, 5] / 1e4
            t = r[:, None] ** 2
            P = (np.maximum(0, 1 - (np.maximum(mm - t, 0) / (mm - a)) ** 2)
                 + np.maximum(0, 1 - (np.maximum(t - mm, 0) / (b - mm)) ** 2) - 1)
            out[:, new] = P - np.where(t <= .91 ** 2 + 1e-12, 15., np.where(t < dd ** 2, conf, 0.))
        return out
    F.values = values
    rows = []
    for dd in (0.93, 0.94, 0.95, 0.955, 0.957):
        bmax = int(dd / SIN13 * 1e4)
        rows += [(m - l, m, m + u, 12, -1, int(dd * 1e4)) for m in range(9690, 9800, 10)
                 for l in range(60, 241, 30) for u in range(40, 241, 30) if m + u <= bmax]
    return rows


def patch_far(F, kind):
    base = F.values

    def values(r, terms):
        P = base(r, terms)
        d = np.asarray(terms, float)
        a, m, b, n, z, B = d.T
        z, B = z / 1200., B / 1e4
        M, H, t, e = (m / 1e4) ** 2, (b / 1e4) ** 2, r[:, None] ** 2, 1e-12
        W = np.maximum(0, 1 - (np.maximum(t / F.j3 - M, 0) / (H - M)) ** 2) ** 2
        if kind == 'far_all_zero':     # drop every charge for r > 1.35
            P = P + np.where((t > 1.35 ** 2 + e) & (t <= 1.42 ** 2 + e), 2., 0)
            P = P + np.where((t > 1.42 ** 2 + e) & (t <= 1.44 ** 2 + e), 1.5, 0)
            P = P + np.where((t > 1.44 ** 2 + e) & (t <= 1.50 ** 2 + e), z * (2 - W) + W, 0)
            P = P + np.where((t > 1.50 ** 2 + e) & (t <= B * B * F.j3 + e), z, 0)
        if kind == 'noI':              # no midrange device: no -2*1_I, four full centres beyond 1.35
            P = P + np.where((t >= 1.07 ** 2 - e) & (t <= 1.375 ** 2 + e), 2., 0)
            P = P + np.where((t > 1.42 ** 2 + e) & (t <= 1.44 ** 2 + e), -.5, 0)
            P = P + np.where((t > 1.44 ** 2 + e) & (t <= 1.50 ** 2 + e), z * (2 - W) + W - 2, 0)
            P = P + np.where((t > 1.50 ** 2 + e) & (t <= 1.017 ** 2 * F.j3 + e),
                             -2 + z * (t <= B * B * F.j3 + e), 0)
        if kind == 'noI_w':            # no -2*1_I; beyond 1.35 charge 2*max(W, z*1[t<=B^2 j3])
            far = 1.35 ** 2 + e < t
            old = np.where(t <= 1.42 ** 2 + e, 2., np.where(t <= 1.44 ** 2 + e, 1.5,
                  np.where(t <= 1.50 ** 2 + e, W + z * (2 - W), W + z * (t <= B * B * F.j3 + e))))
            new = 2 * np.maximum(W, z * (t <= B * B * F.j3 + e))
            P = P + np.where((t >= 1.07 ** 2 - e) & (t <= 1.375 ** 2 + e), 2., 0)
            P = P + np.where(far, old - new, 0)
        return P
    F.values = values


def pool(F, amin=9440, bmax=9950, Ys=(10150, 10170)):
    out = []
    for m in range(9710, 9781, 10):
        for l in range(130, 221, 20):
            for u in range(140, 231, 20):
                a, b = m - l, m + u
                x, y, w = (np.array([a, m, b]) / 1e4) ** 2
                lo, hi = y - x, w - y
                if a < amin or b > bmax or not (max(lo, hi) ** 2 * 2 * .545 * hi <= hi * hi * .91 * x
                                                and (.987 ** 2 - y) / hi >= .55):
                    continue
                out.append((a, m, b, 10, 0, Ys[0]))
                if a >= 9480 and 9730 <= m <= 9770:
                    out += [(a, m, b, 10, 200, Y) for Y in Ys]
    return out


def dual_distribution(F, terms):
    labels, calls = {}, []
    getrows, linprog = F.getrows, F.linprog

    def getrows2(k, theta, d, s, tm, pad):
        A, B, H = getrows(k, theta, d, s, tm, pad)
        t, r = np.cos(theta / 2) ** 2, s * np.tan(theta / 2)
        norm = F.geometry(theta, d, s, tm)[2]
        for i in range(len(theta)):
            labels[A[len(k) + i].tobytes()] = (r[i], 1 / (2 * t[i] ** 3 * norm[i]))
        return A, B, H

    def linprog2(c, A_ub=None, **kw):
        res = linprog(c, A_ub=A_ub, **kw)
        calls.append((A_ub, res))
        return res
    F.getrows, F.linprog = getrows2, linprog2
    F.optimize(terms, d=80, s=2., pad=3e-9, tol=2e-10, nit=14)
    A, res = calls[-1]
    pts = sorted((labels[row.tobytes()][0], -2 * y * labels[row.tobytes()][1])
                 for row, y in zip(A, res.ineqlin.marginals) if y < -1e-12 and row.tobytes() in labels)
    bins = [(0, .95), (.95, .965), (.965, .98), (.98, 1.0), (1.0, 1.02), (1.02, 1.55), (1.55, 1.65), (1.65, 2.0)]
    print('dual pair distribution, ordered pairs per atom:')
    for lo, hi in bins:
        print('  [%.3f,%.3f) %.4f' % (lo, hi, sum(w for x, w in pts if lo <= x < hi)))
    print('  support below 1.1:', ', '.join('%.5f:%.4f' % p for p in pts if p[0] < 1.1))
    print('  half-sum of V over the support: %.6f' % (sum(w * (x ** -12 - 2 * x ** -6) for x, w in pts) / 2))


VARIANTS = ['base', 'far_all_zero', 'noI', 'noI_w', 'm9', 'm11', 'ord2', 'z15', 'short_half',
            'b0999', 'Y1020', 'a0940', 'tammes', 'tammes_conf0', 'dual']

if __name__ == '__main__':
    for name in args or VARIANTS:
        F = load(2.0 if name == 'ord2' else 2.5)
        terms = F.candidates()
        if name in ('far_all_zero', 'noI', 'noI_w'):
            patch_far(F, name)
        elif name == 'm9':
            terms = [(a, m, b, 9, z, Y) for a, m, b, n, z, Y in terms]
        elif name == 'm11':
            terms = [(a, m, b, 11, z, Y) for a, m, b, n, z, Y in terms]
        elif name == 'z15':
            terms = [(a, m, b, n, 240 if z else 0, Y) for a, m, b, n, z, Y in terms]
        elif name == 'short_half':
            prim = F.primary
            F.primary = lambda r, t, _p=prim: _p(r, t) + np.where(r[:, None] ** 2 <= .91 ** 2 + 1e-12, 4.5, 0)
        elif name == 'b0999':
            terms = pool(F, bmax=9990)
        elif name == 'Y1020':
            terms = pool(F, Ys=(10150, 10170, 10200))
        elif name == 'a0940':
            terms = pool(F, amin=9400)
        elif name in ('tammes', 'tammes_conf0'):
            terms = terms + tammes_layers(F, 2.5 if name == 'tammes' else 0.)
        if name == 'dual':
            dual_distribution(F, terms)
            continue
        out = F.optimize(terms, d=80, s=2., pad=3e-9, tol=2e-10, nit=14)
        print('VARIANT %-13s terms %4d  -E/N bound %s' % (name, len(terms),
              'failed' if out is None else '%.9f' % out[0]), flush=True)
