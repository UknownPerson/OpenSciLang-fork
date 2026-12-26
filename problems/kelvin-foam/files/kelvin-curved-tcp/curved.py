"""Curved (triangulated) relaxation of a periodic equal-volume foam with fixed
adjacency, starting from a flat-faced structure stored in the JSON format of
record kelvin-flat-tcp (films: cells [i, j], shift t, vertex ring with lattice
offsets; the ring is CCW about the outward normal of cell i).

Mesh: every film is fan-triangulated from its centre and each fan triangle is
cut into m^2 sub-triangles.  Points on Plateau borders are shared by the three
films that meet there, so films stay glued along borders and at vertices.

Unknowns (as in Surface Evolver's hessian_normal mode): film-interior points
move along the flat film normal (1 dof), border points move in the plane
normal to the flat border (2 dof), original vertices move freely (3 dof); the
lattice (lower triangular, det fixed) has 5 dof.  Film area is minimised
subject to V_i = det/n for all cells by Newton's method on the KKT system with
exact sparse Hessians (torch autograd), each step followed by a Gauss-Newton
projection back onto the volume constraints.

S = A / V^(2/3), A = 2F/n, F = total film area per period (each film once).
The relaxed triangulated surface is itself a polyhedral equal-volume
partition, so (once its validity is checked) its S is an upper bound for that
adjacency; the m -> infinity limit estimates the smooth minimum.

usage: python curved.py FLAT_JSON m [m ...]   (a level 2m is warm-started from level m)
"""
import json
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import torch

torch.set_default_dtype(torch.float64)
torch.set_num_threads(1)   # small kernels: threading overhead dominates


def build_mesh(d, m):
    L0 = np.array(d['lattice'], float)
    X0 = np.array(d['vertices_xyz'], float)
    pos = [x for x in X0]
    basis = [np.eye(3) for _ in X0]          # columns = allowed directions
    ekey = {}
    tris, tcell, grids = [], [], []

    def edge_pt(a, b, k):
        (ga, oa), (gb, ob) = a, b
        rel = tuple(ob[q] - oa[q] for q in range(3))
        if (ga, rel) > (gb, tuple(-r for r in rel)):   # canonical direction
            ga, gb, oa, rel, k = gb, ga, ob, tuple(-r for r in rel), m - k
        key = (ga, gb, rel, k)
        if key not in ekey:
            pa, pb = X0[ga], X0[gb] + np.array(rel) @ L0
            e = (pb - pa) / np.linalg.norm(pb - pa)
            ekey[key] = len(pos)
            pos.append(pa + (k / m) * (pb - pa))
            basis.append(np.linalg.svd(np.eye(3) - np.outer(e, e))[0][:, :2])
        return (ekey[key], tuple(oa))

    for f in d['films']:
        i, j = f['cells']
        t = tuple(f['shift'])
        ring = [(g, tuple(o)) for g, o in f['verts']]
        P = [X0[g] + np.array(o) @ L0 for g, o in ring]
        p = len(ring)
        c = np.mean(P, 0)
        nrm = sum(np.cross(P[k] - c, P[(k + 1) % p] - c) for k in range(p))
        nrm = (nrm / np.linalg.norm(nrm))[:, None]

        def new_pt(x):
            pos.append(np.array(x, float))
            basis.append(nrm)
            return (len(pos) - 1, (0, 0, 0))

        centre = new_pt(c)
        spokes = [[centre] + [new_pt(c + (s / m) * (P[k] - c)) for s in range(1, m)] + [ring[k]]
                  for k in range(p)]
        for k in range(p):
            A, B = P[k], P[(k + 1) % p]
            grid = {}
            for a in range(m + 1):
                for b in range(m + 1 - a):
                    if b == 0:
                        v = spokes[k][a]
                    elif a == 0:
                        v = spokes[(k + 1) % p][b]
                    elif a + b == m:
                        v = edge_pt(ring[k], ring[(k + 1) % p], b)
                    else:
                        v = new_pt(c + (a / m) * (A - c) + (b / m) * (B - c))
                    grid[a, b] = v
            grids.append(grid)
            for a in range(m):
                for b in range(m - a):
                    tris.append((grid[a, b], grid[a + 1, b], grid[a, b + 1]))
                    tcell.append((i, j, t))
                    if a + b < m - 1:
                        tris.append((grid[a + 1, b], grid[a + 1, b + 1], grid[a, b + 1]))
                        tcell.append((i, j, t))
    return dict(X=np.array(pos), L=L0, basis=basis, n=d['cells'], grids=grids, mlev=m,
                idx=torch.tensor([[v[0] for v in tr] for tr in tris]),
                off=torch.tensor([[v[1] for v in tr] for tr in tris], dtype=torch.float64),
                ci=torch.tensor([c[0] for c in tcell]), cj=torch.tensor([c[1] for c in tcell]),
                tj=torch.tensor([c[2] for c in tcell], dtype=torch.float64))


def tri_area(p):
    return torch.linalg.cross(p[1] - p[0], p[2] - p[0]).norm() / 2


def tri_vol(p):
    return (p[0] * torch.linalg.cross(p[1], p[2])).sum() / 6


def tri_lag(p, li, lj, s):
    return tri_area(p) + li * tri_vol(p) - lj * tri_vol(p - s)


class Foam:
    def __init__(self, mesh):
        self.m = mesh
        self.n = mesh['n']
        self.N = len(mesh['X'])
        L0 = mesh['L']
        assert abs(L0[0, 1]) + abs(L0[0, 2]) + abs(L0[1, 2]) < 1e-12
        self.det0 = float(np.linalg.det(L0))
        self.V0 = self.det0 / self.n
        self.fix_lat = False
        # reduced basis B (3N x ny)
        rows, cols, vals, k = [], [], [], 0
        for v, Bv in enumerate(mesh['basis']):
            for c in range(Bv.shape[1]):
                for r in range(3):
                    if Bv[r, c] != 0:
                        rows.append(3 * v + r); cols.append(k); vals.append(Bv[r, c])
                k += 1
        self.ny = k
        self.B = sp.csr_matrix((vals, (rows, cols)), shape=(3 * self.N, k))
        self.X0 = torch.tensor(mesh['X'])
        self.lat0 = torch.tensor([L0[0, 0], L0[1, 0], L0[1, 1], L0[2, 0], L0[2, 1]])
        T = mesh['idx']
        self.hrows = (3 * T[:, :, None] + torch.arange(3)).reshape(-1, 9)  # (T, 9) coordinate indices

    def lattice(self, lat):
        a, b, c, d, e = lat
        zero = torch.zeros((), dtype=lat.dtype)
        return torch.stack([torch.stack([a, zero, zero]), torch.stack([b, c, zero]),
                            torch.stack([d, e, self.det0 / (a * c)])])

    def positions(self, X, lat):
        return X[self.m['idx']] + self.m['off'] @ self.lattice(lat)

    def area_vol(self, X, lat):
        P = self.positions(X, lat)
        area = torch.linalg.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], dim=-1).norm(dim=-1).sum() / 2
        tv = (P[:, 0] * torch.linalg.cross(P[:, 1], P[:, 2], dim=-1)).sum(-1) / 6
        Q = P - (self.m['tj'] @ self.lattice(lat))[:, None, :]
        tvj = (Q[:, 0] * torch.linalg.cross(Q[:, 1], Q[:, 2], dim=-1)).sum(-1) / 6
        vol = torch.zeros(self.n).index_add(0, self.m['ci'], tv).index_add(0, self.m['cj'], -tvj)
        return area, vol

    def S_of(self, area):
        return float((2 * area / self.n) / self.V0 ** (2 / 3))

    def unpack(self, y):
        """y = [reduced vertex coords (ny), lattice (5)] -> X, lat."""
        dX = torch.tensor(self.B @ y[:self.ny]).reshape(-1, 3)
        return self.X0 + dX, self.lat0 + torch.tensor(y[self.ny:])

    def tri_grads(self, X, lat, lam=None):
        """Per-triangle gradients of area, of the cell-i volume term and of the
        cell-j volume term w.r.t. the 9 triangle coordinates; optionally the
        per-triangle 9x9 Hessian of the Lagrangian term."""
        with torch.no_grad():
            L = self.lattice(lat)
            P0 = self.positions(X, lat)
            s = self.m['tj'] @ L
        P = P0.clone().requires_grad_(True)
        Q = P - s[:, None, :]
        a = torch.linalg.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], dim=-1).norm(dim=-1) / 2
        v = (P[:, 0] * torch.linalg.cross(P[:, 1], P[:, 2], dim=-1)).sum(-1) / 6
        w = (Q[:, 0] * torch.linalg.cross(Q[:, 1], Q[:, 2], dim=-1)).sum(-1) / 6
        T = len(a)
        ga, = torch.autograd.grad(a.sum(), P, retain_graph=True)
        gv, = torch.autograd.grad(v.sum(), P, retain_graph=True)
        gw, = torch.autograd.grad(w.sum(), P, retain_graph=True)
        out = [float(a.sum().detach()), ga.reshape(T, 9), gv.reshape(T, 9), gw.reshape(T, 9)]
        if lam is not None:
            lag = a + lam[self.m['ci']] * v - lam[self.m['cj']] * w
            G, = torch.autograd.grad(lag.sum(), P, create_graph=True)
            G = G.reshape(T, 9)
            H9 = torch.stack([torch.autograd.grad(G[:, k].sum(), P, retain_graph=True)[0].reshape(T, 9)
                              for k in range(9)], dim=2)
            out.append(H9)
        return out

    def vol_jac_X(self, gv, gw):
        """Sparse (n x 3N) Jacobian of the cell volumes w.r.t. vertex coordinates."""
        T = gv.shape[0]
        ci = self.m['ci'][:, None].expand(T, 9).reshape(-1).numpy()
        cj = self.m['cj'][:, None].expand(T, 9).reshape(-1).numpy()
        r = self.hrows.reshape(-1).numpy()
        return sp.coo_matrix((np.r_[gv.reshape(-1).numpy(), -gw.reshape(-1).numpy()],
                              (np.r_[ci, cj], np.r_[r, r])), shape=(self.n, 3 * self.N)).tocsr()

    def lat_jac(self, X, lat):
        """d(area, volumes)/d(lattice params) at fixed vertex base positions."""
        f = lambda l: torch.cat([self.area_vol(X, l)[0].reshape(1), self.area_vol(X, l)[1]])
        return torch.func.jacfwd(f)(lat).numpy()          # (1+n, 5)

    def derivs(self, y, lam):
        """Area, volumes, reduced gradient of area, reduced volume Jacobian
        (cells 1..n-1), reduced Hessian of the Lagrangian A + sum lam_c (V_c - V0)."""
        X, lat = self.unpack(y)
        lamfull = torch.cat([torch.zeros(1), torch.tensor(lam)])
        area, ga, gv, gw, H9 = self.tri_grads(X, lat, lamfull)
        with torch.no_grad():
            _, vol = self.area_vol(X, lat)
        r = self.hrows.reshape(-1).numpy()
        gAX = np.bincount(r, weights=ga.reshape(-1).numpy(), minlength=3 * self.N)
        JX = self.vol_jac_X(gv, gw)
        Jl = self.lat_jac(X, lat)
        gA = np.r_[self.B.T @ gAX, Jl[0]]
        J = np.hstack([(JX @ self.B).toarray(), Jl[1:]])[1:]
        rr = self.hrows
        Hxx = sp.coo_matrix((H9.reshape(-1).numpy(),
                             (rr[:, :, None].expand(-1, 9, 9).reshape(-1).numpy(),
                              rr[:, None, :].expand(-1, 9, 9).reshape(-1).numpy())),
                            shape=(3 * self.N, 3 * self.N)).tocsr()
        # lattice rows/columns by Hessian-vector products of the full Lagrangian
        Xg = X.clone().requires_grad_(True)
        lg = lat.clone().requires_grad_(True)
        a_, v_ = self.area_vol(Xg, lg)
        Lag = a_ + (lamfull[1:] * (v_[1:] - self.V0)).sum()
        gl, = torch.autograd.grad(Lag, lg, create_graph=True)
        HXl, Hll = [], []
        for k in range(5):
            hx, hl = torch.autograd.grad(gl[k], (Xg, lg), retain_graph=True)
            HXl.append(self.B.T @ hx.reshape(-1).numpy())
            Hll.append(hl.numpy())
        Hyy = (self.B.T @ Hxx @ self.B).tocsr()
        HXl = np.array(HXl).T
        Hll = np.array(Hll)
        if self.fix_lat:   # lattice frozen: drop its gradient, couplings and Jacobian columns
            gA[self.ny:] = 0; J[:, self.ny:] = 0; HXl[:] = 0; Hll = np.eye(5)
        H = sp.bmat([[Hyy, sp.csr_matrix(HXl)], [sp.csr_matrix(HXl.T), sp.csr_matrix(Hll)]]).tocsc()
        return area, vol.numpy(), gA, J, H

    def vol_c(self, y):
        X, lat = self.unpack(y)
        with torch.no_grad():
            return self.area_vol(X, lat)

    def project(self, y, J=None, it=20, tol=1e-13):
        for _ in range(it):
            area, vol = self.vol_c(y)
            c = vol.numpy()[1:] - self.V0
            if np.abs(c).max() < tol:
                return y, True
            if J is None or _ > 0:
                J = self.vjac(y)
            y = y - J.T @ np.linalg.solve(J @ J.T, c)
        area, vol = self.vol_c(y)
        return y, bool(np.abs(vol.numpy()[1:] - self.V0).max() < 1e-11)

    def vjac(self, y):
        X, lat = self.unpack(y)
        _, _, gv, gw = self.tri_grads(X, lat)
        JX = self.vol_jac_X(gv, gw)
        Jl = self.lat_jac(X, lat)[1:] * (0.0 if self.fix_lat else 1.0)
        return np.hstack([(JX @ self.B).toarray(), Jl])[1:]

def prolong(cf, yc, ff):
    """Warm start on the 2m mesh ff from a relaxed m mesh cf: piecewise-linear
    interpolation inside every fan triangle, then restriction to ff's basis."""
    assert ff.m['mlev'] == 2 * cf.m['mlev']
    Xc, latc = cf.unpack(yc)
    Lc = cf.lattice(latc).numpy()
    Xc = Xc.numpy()
    pos = lambda v: Xc[v[0]] + np.array(v[1]) @ Lc
    Xf = ff.X0.numpy().copy()
    for gc, gf in zip(cf.m['grids'], ff.m['grids']):
        for (a, b), v in gf.items():
            if a % 2 == 0 and b % 2 == 0:
                p = pos(gc[a // 2, b // 2])
            elif b % 2 == 0:
                p = (pos(gc[(a - 1) // 2, b // 2]) + pos(gc[(a + 1) // 2, b // 2])) / 2
            elif a % 2 == 0:
                p = (pos(gc[a // 2, (b - 1) // 2]) + pos(gc[a // 2, (b + 1) // 2])) / 2
            else:
                p = (pos(gc[(a - 1) // 2, (b + 1) // 2]) + pos(gc[(a + 1) // 2, (b - 1) // 2])) / 2
            Xf[v[0]] = p - np.array(v[1]) @ Lc
    yX = ff.B.T @ (Xf - ff.X0.numpy()).reshape(-1)
    return np.r_[yX, latc.numpy() - ff.lat0.numpy()]


def newton(foam, maxit=40, gtol=1e-10, verbose=True, y0=None):
    ny = foam.ny + 5
    y, ok = foam.project(np.zeros(ny) if y0 is None else y0)
    assert ok
    lam = np.zeros(foam.n - 1)
    hist = []
    with torch.no_grad():
        P = foam.positions(foam.X0, foam.lat0)
        cap = 0.3 * float((P - P.roll(1, dims=1)).norm(dim=-1).mean())
    for it in range(maxit):
        area, vol, g, J, H = foam.derivs(y, lam)
        lam = -np.linalg.lstsq(J.T, g, rcond=None)[0]          # multiplier estimate
        if it == 0:
            area, vol, g, J, H = foam.derivs(y, lam)
        gr = g + J.T @ lam
        hist.append((it, foam.S_of(area), float(np.abs(gr).max())))
        if verbose:
            print('  it %d  S=%.13f  |grad L|=%.2e' % hist[-1], flush=True)
        if np.abs(gr).max() < gtol:
            break
        # KKT step [H J^T; J 0][dy; dlam] = [-gr; 0] via the Schur complement
        lu = spla.splu(H)
        Hg = lu.solve(gr)
        HJ = lu.solve(np.ascontiguousarray(J.T))
        dlam = np.linalg.solve(J @ HJ, -J @ Hg)
        dy = -(Hg + HJ @ dlam)
        # trust region: no vertex moves more than 0.3 mean edge lengths per step
        step = max(np.abs(foam.B @ dy[:foam.ny]).max(), np.abs(dy[foam.ny:]).max())
        alpha = min(1.0, cap / step)
        while alpha > 1e-6:
            yn, ok = foam.project(y + alpha * dy, J)
            if ok and float(foam.vol_c(yn)[0]) <= area + 1e-12 * area \
                    and flip_check(foam, *foam.unpack(yn))[0] > 0.5:   # reject folded triangles
                break
            alpha /= 2
        if alpha <= 1e-6:
            if verbose:
                print('  line search failed')
            break
        y, lam = yn, lam + alpha * dlam
    return y, hist


def winding_check(foam, X, lat, npts=400, seed=0):
    """Generalised winding number of each cell's closed triangulated boundary,
    summed over periodic images, at random points; every point must get 1."""
    with torch.no_grad():
        Ln = foam.lattice(lat).numpy()
        P = foam.positions(X, lat).numpy()
    sh = foam.m['tj'].numpy() @ Ln
    ci, cj = foam.m['ci'].numpy(), foam.m['cj'].numpy()
    rng = np.random.default_rng(seed)
    pts = rng.random((npts, 3)) @ Ln
    imgs = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]) @ Ln
    tot = np.zeros(npts)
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
                tot[ch] += (2 * np.arctan2(num, den)).sum(1) / (4 * np.pi)
    return tot


def flip_check(foam, X, lat):
    """Smallest cos between each triangle normal and its flat-start normal; smallest triangle area."""
    with torch.no_grad():
        def nrm(XX, ll):
            P = foam.positions(XX, ll)
            cr = torch.linalg.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], dim=-1)
            return cr / cr.norm(dim=-1, keepdim=True), cr.norm(dim=-1) / 2
        n0, _ = nrm(foam.X0, foam.lat0)
        n1, a1 = nrm(X, lat)
    return float((n0 * n1).sum(-1).min()), float(a1.min())


def run(path, m, verbose=True, save=None, coarse=None, fix_lat=False):
    """Relax at level m; coarse = (foam, y) of level m/2 gives a warm start."""
    d = json.load(open(path))
    t0 = time.time()
    foam = Foam(build_mesh(d, m))
    with torch.no_grad():
        a0, v0 = foam.area_vol(foam.X0, foam.lat0)
    S_flat = foam.S_of(a0)
    if verbose:
        print('%s m=%d: %d vertices, %d triangles, %d unknowns; flat S=%.12f, flat max|dV|=%.1e' % (
            d['name'], m, foam.N, len(foam.m['idx']), foam.ny + 5, S_flat,
            float((v0 - foam.V0).abs().max())), flush=True)
    foam.fix_lat = fix_lat   # True: lattice kept at its starting (or warm-start) value
    y0 = prolong(coarse[0], coarse[1], foam) if coarse is not None else None
    y, hist = newton(foam, verbose=verbose, y0=y0)
    X, lat = foam.unpack(y)
    with torch.no_grad():
        area, vol = foam.area_vol(X, lat)
    wn = winding_check(foam, X, lat)
    cosmin, amin = flip_check(foam, X, lat)
    out = dict(name=d['name'], m=m, vertices=foam.N, triangles=len(foam.m['idx']), unknowns=foam.ny + 5,
               warm_start=coarse is not None, lattice_fixed=fix_lat, S_flat=S_flat, S=foam.S_of(area), newton_iters=len(hist), final_grad=hist[-1][2],
               vol_rel_spread=float((vol.max() - vol.min()) / vol.mean()),
               vol_sum_minus_det=float(vol.sum() - foam.det0),
               winding_minmax=[float(wn.min()), float(wn.max())], winding_points=len(wn),
               min_cos_normal_vs_flat=cosmin, min_triangle_area=amin,
               lattice=foam.lattice(lat).numpy().tolist(), seconds=round(time.time() - t0, 1))
    print(json.dumps(out), flush=True)
    if save:
        np.savez_compressed(save, X=X.numpy(), L=foam.lattice(lat).numpy(), idx=foam.m['idx'].numpy(),
                            off=foam.m['off'].numpy(), ci=foam.m['ci'].numpy(), cj=foam.m['cj'].numpy(),
                            tj=foam.m['tj'].numpy())
    return out, foam, y


if __name__ == '__main__':
    prev = None
    for m in map(int, sys.argv[2:]):
        out, foam, y = run(sys.argv[1], m, coarse=prev if prev and prev[0].m['mlev'] * 2 == m else None)
        prev = (foam, y)
