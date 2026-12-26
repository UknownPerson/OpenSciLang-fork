"""Re-run curved.py's warm-started chain for one structure and, at the listed
levels, add two diagnostics that curved.run does not make:
 1. per-cell winding numbers at random points: every point must lie in exactly
    one cell (winding 1) and in no other (winding 0);
 2. second-order check of the constrained minimum: inertia of the KKT matrix
    K = [H J^T; J 0] from In(K) = In(H) + In(-J H^-1 J^T) (Haynsworth), with
    In(H) read off a symmetric (diagonal-pivot) LU = L D L^T.  The reduced
    Hessian Z^T H Z is positive definite iff neg(H) == neg(J H^-1 J^T).
    The smallest reduced-Hessian eigenvalues come from Lanczos on
    Z (Z^T H Z)^-1 Z^T, i.e. the y-block of K^-1.
usage: python recheck.py FLAT_DIR NAME m [m ...] check=m1,m2"""
import json
import sys

import numpy as np
import scipy.sparse.linalg as spla
import torch

import curved


def cell_windings(foam, X, lat, npts=1000, seed=1):
    """(npts, n) generalised winding numbers, each cell summed over its periodic images."""
    with torch.no_grad():
        Ln = foam.lattice(lat).numpy()
        P = foam.positions(X, lat).numpy()
    sh = foam.m['tj'].numpy() @ Ln
    ci, cj = foam.m['ci'].numpy(), foam.m['cj'].numpy()
    pts = np.random.default_rng(seed).random((npts, 3)) @ Ln
    imgs = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]) @ Ln
    W = np.zeros((npts, foam.n))
    for c in range(foam.n):
        A = np.concatenate([P[ci == c], (P[cj == c] - sh[cj == c][:, None, :])[:, [0, 2, 1]]])
        cen = A.reshape(-1, 3).mean(0)
        R = np.linalg.norm(A.reshape(-1, 3) - cen, axis=1).max()
        for s in imgs:
            q = pts - s
            near = np.where(np.linalg.norm(q - cen, axis=1) < R + 1e-9)[0]
            for ch in np.array_split(near, max(1, len(near) * len(A) // 2000000 + 1)):
                if len(ch) == 0:
                    continue
                a, b, cc = (A[None, :, k, :] - q[ch, None, :] for k in range(3))
                la, lb, lc = (np.linalg.norm(v, axis=-1) for v in (a, b, cc))
                num = np.einsum('ptk,ptk->pt', a, np.cross(b, cc))
                den = la * lb * lc + np.einsum('ptk,ptk->pt', a, b) * lc \
                    + np.einsum('ptk,ptk->pt', b, cc) * la + np.einsum('ptk,ptk->pt', cc, a) * lb
                W[ch, c] += (2 * np.arctan2(num, den)).sum(1) / (4 * np.pi)
    R = np.rint(W)
    return dict(points=npts, max_dev_from_integer=float(np.abs(W - R).max()),
                all_points_one_cell=bool(((R == 1).sum(1) == 1).all() and ((R == 0).sum(1) == foam.n - 1).all()),
                cells_hit=int((R == 1).any(0).sum()))


def second_order(foam, y):
    _, _, g, J, _ = foam.derivs(y, np.zeros(foam.n - 1))
    lam = -np.linalg.lstsq(J.T, g, rcond=None)[0]
    _, _, g, J, H = foam.derivs(y, lam)
    lu = spla.splu(H, permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0,
                   options=dict(SymmetricMode=True))
    sym = bool((lu.perm_r == lu.perm_c).all())
    d = lu.U.diagonal()
    negH = int((d < 0).sum())
    HJ = lu.solve(np.ascontiguousarray(J.T))
    Sm = J @ HJ
    es = np.linalg.eigvalsh((Sm + Sm.T) / 2)
    negS = int((es < 0).sum())
    Sinv = np.linalg.inv(Sm)

    def op(v):                       # y-block of K^-1 applied to [v; 0]
        hv = lu.solve(np.ascontiguousarray(v))
        return hv - HJ @ (Sinv @ (J @ hv))
    N = H.shape[0]
    A = spla.LinearOperator((N, N), matvec=op, dtype=float)
    nu = spla.eigsh(A, k=6, which='LM', return_eigenvectors=False, tol=1e-8)
    mu = np.sort(1 / nu)
    return dict(unknowns=N, constraints=foam.n - 1, symmetric_pivoting=sym, min_abs_pivot=float(np.abs(d).min()),
                neg_eig_H=negH, neg_eig_JHinvJT=negS, reduced_hessian_PD=bool(sym and negH == negS),
                smallest_reduced_eigs=mu.tolist(), max_abs_kkt_grad=float(np.abs(g + J.T @ lam).max()))


if __name__ == '__main__':
    P, name, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    check = {int(x) for x in rest.pop()[6:].split(',')} if rest[-1].startswith('check=') else set()
    prev = None
    for m in [int(x) for x in rest]:
        warm = prev if prev is not None and prev[0].m['mlev'] * 2 == m else None
        out, foam, y = curved.run(f'{P}/{name}_flat.json', m, verbose=False, coarse=warm)
        prev = (foam, y)
        if m in check:
            X, lat = foam.unpack(y)
            rec = dict(name=name, m=m, S=out['S'], final_grad=out['final_grad'],
                       vol_rel_spread=out['vol_rel_spread'], min_cos_normal_vs_flat=out['min_cos_normal_vs_flat'],
                       winding_per_cell=cell_windings(foam, X, lat), second_order=second_order(foam, y))
            print('RECHECK ' + json.dumps(rec), flush=True)
