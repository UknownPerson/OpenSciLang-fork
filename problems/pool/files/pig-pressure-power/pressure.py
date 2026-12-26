"""Numerical replay of the fixed-pressure comparison in Hank et al. (2026).

Run with the directory containing the eight unmodified netCDFs listed below.
Data: Hank, Arthern & Williams (2025), UK Polar Data Centre, v1.0,
https://doi.org/10.5285/c560ce43-7aa0-4474-90ed-d4ee5f5768ea (OGL v3).
Labels: Supplement Fig. S23 of https://doi.org/10.5194/tc-20-495-2026.
No network or file writes. Axes in storage order are grain diameter, porosity.
"""
import hashlib
import sys
from pathlib import Path

import h5py
import numpy as np

FILES = """
0370c2b4b48149aa7a90f0f1e22a884a5613553946f4d6f4a13f588230a052b7 p4AI.mostLikelyValsPiFrac.noKernelAllDataMetaData.nc
edac31644f155c02dce72be3cb59db2d817b19fad2a305363dc0a8ddf5ff02f0 p4AI.weertmanGridSearch.noKernelAllDataMetaData.nc
6f8085b0f082014dff3a44de19710af13290840894c1f8a83436d8592cac67b7 p4AI.weertmanGridSearch.subSamp10MetaData.nc
0317d0ad4ec4ae9c360c3c2bd047306d50d788eb7c598a6d0de65ca0b5f0c335 p4AI.weertmanNpip1p0GridSearch.noKernelAllDataMetaData.nc
1fec1e4201d81a71ce6c10f4025a813a3936193a03d604c6c19e12b61e1ac2ed p4AI.weertmanNpip3p2GridSearch.noKernelAllDataMetaData.nc
6cefa2855186e66b28e007ae921edb6948add4e684b94f265ab480eb52f07e60 p4AI.weertmanNpip5p4GridSearch.noKernelAllDataMetaData.nc
c0ccaf166d404bc31196776a2f01f258767b208c7fe333894d422c7d6567d24e p4AI.weertmanNpip7p6GridSearch.noKernelAllDataMetaData.nc
a61f7ee1f3e707b246c59fb923712f13500a8940808d8cf1453e8a4e182c9bc7 p4AI.weertmanNpip9p8GridSearch.noKernelAllDataMetaData.nc
""".strip().splitlines()

# Increasing pressure fraction. Labels are percentage changes relative to 1/11.
FIGURE = np.array([164.2, 67.7, 28.4, 5.2, -10.9, -23.1, -32.8, -40.7, -47.3, -52.9, -57.7])


def read_grids(folder):
    paths = []
    for entry in FILES:
        digest, name = entry.split()
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong file version: {name}")
        paths.append(path)

    with h5py.File(paths[0], 'r') as f:
        labels = f['identifier'].asstr()[:]
        probs = dict(zip(labels, f['posteriorProbabilities'][:]))
        order = ['weertmanN0'] + [f'weertmanNpip{i}' for i in range(1, 10)] + ['weertmanNpi']
        archived = np.array([probs[n] for n in order])
        assert archived.dtype == np.float32

    with h5py.File(paths[1], 'r') as f:
        mm = f['grainDiameterList'][:] * 1000
        phi = f['porosityList'][:]
        np.testing.assert_allclose(phi, 0.3 + 0.002 * np.arange(151), atol=1e-14, rtol=0)
        np.testing.assert_allclose(mm, 2. ** (1 - np.arange(1101) / 100), rtol=1e-13)
        assert (mm[500], mm[900]) == (1/16, 1/256)

    def pair(path, n):
        with h5py.File(path, 'r') as f:
            assert np.array_equal(f['porosityList'][:], phi)
            assert np.array_equal(f['grainDiameterList'][:] * 1000, mm)
            assert np.all(f['dof'][:] == n)
            a = np.stack([f['chiSqZero'][:], f['chiSq'][:]])
            assert a.shape == (2, 1101, 151) and np.isfinite(a).all() and a.min() >= 0
            return a

    endpoints = pair(paths[1], 293)
    thin = pair(paths[2], 30)
    # Npip3p2, e.g., contains fractions 0.2 (chiSqZero) and 0.3 (chiSq).
    fractions = np.concatenate([pair(p, 293) for p in paths[3:]])
    assert np.array_equal(endpoints[0], fractions[0])
    return np.concatenate([fractions, endpoints[1:]]), thin, archived


def taper(k):
    return np.minimum(1, 0.30 + 0.70 * np.arange(150, -1, -1) / k)


def grain(sand_edge=5, clay_edge=5):
    weights = np.repeat([3., 5., 2.], [500, 401, 200])
    weights[500], weights[900] = sand_edge, clay_edge
    return weights


def normalize(z):
    return z / z.sum(axis=0)


def compare_sources(x, archived):
    # Integrate out grain first. Each column then uses a separate taper length.
    ramps = np.stack([taper(k) for k in range(1, 152)], axis=1)
    matches_fig, matches_file = [], []
    for n in (293, 300):
        likelihood = np.exp(-x / (2*n))
        for s in (3, 5):
            for c in (2, 5):
                profile = np.einsum('mgp,g->mp', likelihood, grain(s, c))
                pr = normalize(profile @ ramps)
                err = np.abs(1100 * pr - 100 - FIGURE[:, None])
                same = pr.astype('f4') == archived[:, None]
                for k in np.flatnonzero((err < 0.05).all(axis=0)):
                    matches_fig.append((n, s, c, int(k)+1))
                for k in np.flatnonzero(same.all(axis=0)):
                    matches_file.append((n, s, c, int(k)+1))
                if s == c == 5:
                    print('divisor', n, 'k=75 max figure error', err[:, 74].max())
                    if n == 293:
                        print('k=76 max file error', np.max(np.abs(pr[:, 75] - archived)))
                        print('file shifts', np.round(1100 * archived.astype(float) - 100, 1))
    print('Matches (divisor, sand edge, clay edge, k)', matches_fig, matches_file)
    assert matches_fig == [(293, 5, 5, 75)] and matches_file == [(293, 5, 5, 76)]


def log_z(s, b, w):
    # Shift each model by its own minimum. Shared Gaussian factors cancel.
    a = s.min()
    return np.log(np.sum(w * np.exp((-b/2) * (s - a)))) - b*a/2


def crossing(x, y, w):
    def gap(b):
        return log_z(x, b, w) - log_z(y, b, w)

    lo, hi = 1/293, 1.
    assert gap(lo) > 0 > gap(hi)
    while hi - lo > 1e-9:
        mid = (lo + hi) / 2
        if gap(mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def derivative_check(x, weights):
    # E_b[S] is decreasing for each model. Use left E_r and right E_0 to
    # bound d log(Z_0/Z_r) / db from above over an entire interval.
    delta = x - x.min(axis=(1, 2))[:, None, None]
    upper = np.full(len(weights), -np.inf)
    previous = None
    for n in sorted({293, *range(1, 294, 3)}, reverse=True):
        u = np.exp(-delta / (2*n))
        e = (np.einsum('mgp,kgp->km', x*u, weights)
             / np.einsum('mgp,kgp->km', u, weights))
        if previous is not None:
            upper = np.maximum(upper, (previous - e[:, 0]) / 2)
        previous = e[:, 1:].max(axis=1)
    print('Upper bounds on log-odds derivatives (floating point)', upper)
    assert np.all(upper < 0)


def main(folder):
    x, thin, archived = read_grids(folder)
    compare_sources(x, archived)
    weights = np.stack([normalize((grain()[:, None] * taper(k)).ravel()).reshape(1101, 151)
                        for k in (75, 76)])
    derivative_check(x, weights)
    for k, w in zip((75, 76), weights):
        assert abs(w.sum() - 1) < 1e-12
        assert abs(log_z(x[0], 0, w)) < 1e-12
        # Constant increase of two in S reduces log evidence by b.
        assert abs(log_z(x[0]+2, 0.5, w) - log_z(x[0], 0.5, w) + 0.5) < 1e-11
        odds = []
        for b in (1/293, 1.):
            logs = np.array([log_z(s, b, w) for s in x])
            pr = normalize(np.exp(logs - logs.max()))
            odds.append(np.exp(logs[0] - logs[-1]))
            print('k', k, 'b', b, 'P(f=0,...,1)', np.round(pr, 10))
            print('Z0/Z1', odds[-1], 'Z1/Z0', 1 / odds[-1])
            if b == 1/293:
                assert pr.argmax() == 0 and pr.argmin() == 10
                if k == 75:
                    assert np.max(abs(1100*pr - 100 - FIGURE)) < 0.05
                else:
                    assert np.array_equal(pr.astype('f4'), archived)
            else:
                assert pr.argmin() == 0 and pr.argmax() == 1
        print('Odds change factor', odds[0] / odds[1])
        brackets = [crossing(x[0], s, w) for s in x[1:]]
        assert all(a[1] < b[0] for a, b in zip(brackets, brackets[1:]))
        print('Crossings vs 0 for f=0.1,...,1', np.round(np.mean(brackets, axis=1), 8))
    for b in (1/30, 1.):
        l0, l1 = [log_z(s, b, weights[0]) for s in thin]
        print('Subsample b', b, 'Z0/Z1', np.exp(l0-l1), 'Z1/Z0', np.exp(l1-l0))
        assert (l0 > l1) == (b == 1/30)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run without -O: python pressure.py DATA_DIRECTORY')
    main(Path(sys.argv[1]))
