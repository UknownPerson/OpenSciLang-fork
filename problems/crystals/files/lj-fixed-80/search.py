"""Optional floating-point search. A different LP solver may choose a different basis.
The proof in verify.py does not depend on this search or these packages.
"""
import os
os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'

from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.signal import find_peaks


def spectral(k, d):
    # Negative of 6 times each polynomial, multiplied by exp(-k).
    a = np.empty((len(k), d+1), order='F')
    a[:, 0] = np.exp(-k)
    a[:, 1] = a[:, 0]*(0.5*k-1)
    for j in range(1, d):
        a[:, j+1] = ((2*k-2*j-4)*a[:, j]-j*a[:, j-1])/(j+4)
    return -a, np.zeros(len(k))


def spatial(theta, d, s):
    x = 2*np.cos(theta)
    a = np.empty((len(x), d+1), order='F')
    a[:, 0] = x
    a[:, 1] = x*x-1
    for j in range(1, d):
        a[:, j+1] = x*a[:, j]-a[:, j-1]
    t = np.cos(theta/2)**2
    z = 1/(s**6 * np.sin(theta/2)**6)
    return a, z*(0.5*t**3*z-1)


def find_seed(d=80, s=2., tol=3e-10, pad=3e-9):
    def mat(x, kind):
        a,b = spectral(x, d) if kind == 0 else spatial(x, d, s)
        norm = np.linalg.norm(a, axis=1)
        return a/norm[:, None], b/norm-pad

    def points(n):
        first = 2*np.arctan(.70/s)
        count = int(np.ceil(n*10*d*(np.pi-first)/np.pi))+2
        return [np.linspace(0,1,n*10*d+1)**2*(2.5*d+25), np.linspace(first, np.pi, count)]

    def matrices(grids):
        a,b = zip(*(mat(v,i) for i,v in enumerate(grids)))
        return np.vstack(a), np.hstack(b)

    fine = points(20)
    grid = points(1)
    af,bf = matrices(fine)
    opt = dict(presolve=True, dual_feasibility_tolerance=tol,
               primal_feasibility_tolerance=tol, ipm_optimality_tolerance=tol)
    for step in range(18):
        a,b = matrices(grid)
        res = linprog(np.arange(d+1)+2., A_ub=a, b_ub=b, bounds=[(None,None)]*(d+1),
                      method='highs-ds', options=opt)
        if not res.success:
            raise ValueError(res.message)
        y = res.x
        dual = -res.ineqlin.marginals
        active = [(kind, str(Fraction(str(round(float(v if i==0 else np.cos(v)), 10)))))
                  for i,(kind,xs,weights) in enumerate(zip(('k','x'), grid, np.split(dual,[len(grid[0])])))
                  for v,w in zip(xs, weights) if w > 0]
        violations = np.split(af@y-bf, [len(fine[0])])
        errors = [v.max() for v in violations]
        for i, v in enumerate(violations):
            inds = find_peaks(v)[0]
            inds = inds[v[inds] > -1e-4]
            if not len(inds):
                continue
            # Refine the grid near local maxima by ternary search.
            p,q = fine[i][inds-1], fine[i][inds+1]
            for _ in range(29):
                r,t = (2*p+q)/3,(p+2*q)/3
                an,bn = mat(np.r_[r,t], i)
                f,g = np.split(an@y-bn, 2)
                p,q = np.where(f<g,r,p),np.where(f<g,q,t)
            x = (p+q)/2
            aj,bj = mat(x, i)
            err = aj@y-bj
            errors[i] = max(errors[i], np.max(err))
            grid[i] = np.unique(np.r_[grid[i], x[err > 2*tol]])
        if max(errors) <= 2*tol:
            return dict(active=[list(p) for p in active],
                        vector=[int(round(v*(1<<45))) for v in y])
    raise ValueError('did not converge')


if __name__ == '__main__':
    seed = find_seed()
    expected = json.loads(Path(__file__).with_name('seed.json').read_text(encoding='utf8'))
    print('Active constraints:', len(seed['active']))
    print('Matches seed.json:', seed == expected)
