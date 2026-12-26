"""Flat-faced periodic equal-volume partitions.

Topology from a periodic power (Laguerre) diagram; then optional optimisation
of vertex positions and lattice under exact planarity + equal-volume
constraints (reduced Newton / SQP with torch autograd, float64).

S = A / V^(2/3), A = 2F/n, F = total film area per period (each film once).
"""
import itertools
import numpy as np
import torch
from scipy.spatial import HalfspaceIntersection

torch.set_default_dtype(torch.float64)
IMGS = [np.array(t) for t in itertools.product((-1, 0, 1), repeat=3)]


def power_cells(L, fsites, w, tol=1e-9):
    """Periodic power diagram. L: rows = lattice vectors, fsites fractional."""
    L = np.asarray(L, float)
    P = np.asarray(fsites, float) @ L
    n = len(P)
    Linv = np.linalg.inv(L)
    vkeys, vpos = {}, []
    cells = []  # per cell: list of (j, t, [(gid, off), ...]), CCW about outward normal

    def vid(x):
        f = x @ Linv
        base = f - np.floor(f + 1e-7)
        key = tuple(np.round(base * 1e6).astype(int) % 1000000)
        if key not in vkeys:
            vkeys[key] = len(vpos)
            vpos.append(base @ L)
        off = np.round(f - base).astype(int)
        return vkeys[key], tuple(int(o) for o in off)

    for i in range(n):
        hs, lab = [], []
        for j in range(n):
            for t in IMGS:
                if j == i and not t.any():
                    continue
                q = P[j] + t @ L
                a = 2 * (q - P[i])
                b = q @ q - P[i] @ P[i] + w[i] - w[j]
                hs.append(np.r_[a, -b])
                lab.append((j, tuple(int(x) for x in t)))
        hs = np.array(hs)
        assert np.all(hs[:, :3] @ P[i] + hs[:, 3] < -1e-6), "site not interior"
        X = HalfspaceIntersection(hs, P[i]).intersections
        U = []
        for x in X:
            if not any(np.linalg.norm(x - u) < 1e-7 for u in U):
                U.append(x)
        U = np.array(U)
        faces = []
        for k in range(len(hs)):
            a, b = hs[k, :3], -hs[k, 3]
            on = np.where(np.abs(U @ a - b) < tol * max(1, abs(b)) + 1e-8)[0]
            if len(on) < 3:
                continue
            pts = U[on]
            c = pts.mean(0)
            nrm = a / np.linalg.norm(a)
            e1 = (pts[0] - c) / np.linalg.norm(pts[0] - c)
            e2 = np.cross(nrm, e1)
            ang = np.arctan2((pts - c) @ e2, (pts - c) @ e1)
            order = on[np.argsort(ang)]
            faces.append((lab[k][0], lab[k][1], [vid(U[m]) for m in order]))
        cells.append(faces)
    return dict(L=L, fsites=np.asarray(fsites, float), X=np.array(vpos), cells=cells, n=n)


def unique_faces(top):
    """Each film once, with a check that both sides list the same vertices."""
    uf, seen = [], set()
    for i, faces in enumerate(top['cells']):
        for (j, t, vl) in faces:
            pt = tuple(-x for x in t)
            partner = [f for f in top['cells'][j] if f[0] == i and f[1] == pt]
            assert len(partner) == 1, "film not paired"
            pv = {(g, tuple(o[k] + t[k] for k in range(3))) for g, o in partner[0][2]}
            assert pv == set(vl), "film vertices differ across the two sides"
            if (i, j, t) in seen:
                continue
            seen.add((j, i, pt)); seen.add((i, j, t))
            uf.append((i, j, np.array(t), vl))
    return uf


class Model:
    """z = [vertex coords (3 nv), lattice lower-triangular (6), planes (4 nf)]."""

    def __init__(self, top):
        self.top = top
        self.uf = unique_faces(top)
        self.n, self.nv, self.nf = top['n'], len(top['X']), len(self.uf)
        self.fs = torch.tensor(top['fsites'])
        self.groups = []
        bysize = {}
        for fi, (i, j, t, vl) in enumerate(self.uf):
            bysize.setdefault(len(vl), []).append((fi, i, j, t, vl))
        for k, lst in sorted(bysize.items()):
            self.groups.append(dict(
                fi=torch.tensor([x[0] for x in lst]), i=torch.tensor([x[1] for x in lst]),
                j=torch.tensor([x[2] for x in lst]),
                t=torch.tensor(np.array([x[3] for x in lst]), dtype=torch.float64),
                gid=torch.tensor([[v[0] for v in x[4]] for x in lst]),
                off=torch.tensor([[v[1] for v in x[4]] for x in lst], dtype=torch.float64)))

    def unpack(self, z):
        nv = self.nv
        X = z[:3 * nv].reshape(nv, 3)
        a, b, c, d, e, f = z[3 * nv:3 * nv + 6]
        zero = torch.zeros((), dtype=z.dtype)
        L = torch.stack([torch.stack([a, zero, zero]), torch.stack([b, c, zero]), torch.stack([d, e, f])])
        planes = z[3 * nv + 6:].reshape(self.nf, 4)
        return X, L, planes

    def initial(self, L=None, X=None):
        L0 = torch.tensor(self.top['L'] if L is None else L)
        X0 = torch.tensor(self.top['X'] if X is None else X)
        planes = torch.zeros((self.nf, 4))
        for g in self.groups:
            p = X0[g['gid']] + g['off'] @ L0
            c = p.mean(1)
            nr = sum(torch.linalg.cross(p[:, k] - c, p[:, (k + 1) % p.shape[1]] - c) for k in range(p.shape[1]))
            nr = nr / nr.norm(dim=1, keepdim=True)
            planes[g['fi'], :3] = nr
            planes[g['fi'], 3] = (nr * c).sum(1)
        Lz = torch.stack([L0[0, 0], L0[1, 0], L0[1, 1], L0[2, 0], L0[2, 1], L0[2, 2]])
        return torch.cat([X0.reshape(-1), Lz, planes.reshape(-1)])

    def evaluate(self, z):
        X, L, planes = self.unpack(z)
        area = torch.zeros(())
        vol = torch.zeros(self.n)
        plan = []
        for g in self.groups:
            p = X[g['gid']] + g['off'] @ L
            c = p.mean(1)
            q = p - c[:, None, :]
            cr = torch.linalg.cross(q, torch.roll(q, -1, dims=1), dim=-1)
            area = area + cr.norm(dim=-1).sum() / 2
            oi = self.fs[g['i']] @ L
            oj = (self.fs[g['j']] + g['t']) @ L
            for o, sgn, idx in ((oi, 1.0, g['i']), (oj, -1.0, g['j'])):
                a0 = c - o
                a1 = p - o[:, None, :]
                a2 = torch.roll(a1, -1, dims=1)
                tv = (a0[:, None, :] * torch.linalg.cross(a1, a2, dim=-1)).sum((1, 2)) / 6
                vol = vol.index_add(0, idx, sgn * tv)
            pl = planes[g['fi']]
            plan.append(((p * pl[:, None, :3]).sum(-1) - pl[:, 3:4]).reshape(-1))
            plan.append((pl[:, :3] ** 2).sum(1) - 1)
        det = L[0, 0] * L[1, 1] * L[2, 2]
        return area, vol, torch.cat(plan), det

    def S(self, z):
        area, vol, _, det = self.evaluate(z)
        return float((2 * area / self.n) / (det / self.n) ** (2 / 3))


def sqp(model, z0, fix_lattice=False, maxit=60, gtol=1e-12, verbose=True):
    """Feasible reduced-Newton minimisation of film area subject to planarity,
    equal volumes, fixed det(L) and fixed vertex 0 (translation gauge)."""
    n, nv = model.n, model.nv
    z0 = z0.clone()
    det0 = model.evaluate(z0)[3].detach()
    iL = slice(3 * nv, 3 * nv + 6)

    def cons(z):
        a, vol, pl, det = model.evaluate(z)
        c = [pl, vol[1:] - vol[0], (det - det0).reshape(1), z[:3] - z0[:3]]
        if fix_lattice:
            c.append(z[iL] - z0[iL])
        return torch.cat(c)

    f = lambda z: model.evaluate(z)[0]
    jac = torch.func.jacrev(cons)
    grad = torch.func.grad(f)

    def project(z, it=30):
        for _ in range(it):
            c = cons(z)
            if c.abs().max() < 1e-14:
                return z, True
            J = jac(z)
            dz = torch.linalg.lstsq(J, -c[:, None], driver='gelsd').solution[:, 0]
            z = z + dz
        return z, bool(cons(z).abs().max() < 1e-12)

    z, ok = project(z0)
    assert ok, "initial projection failed"
    hist = []
    for it in range(maxit):
        J = jac(z)
        g = grad(z)
        U, s, Vh = torch.linalg.svd(J)
        r = int((s > 1e-9 * s[0]).sum())
        Z = Vh[r:].T  # null space basis
        lam = torch.linalg.lstsq(J.T, -g[:, None], driver='gelsd').solution[:, 0]
        H = torch.func.hessian(lambda zz: f(zz) + (lam * cons(zz)).sum())(z)
        Hr = Z.T @ H @ Z
        gr = Z.T @ g
        ev, EV = torch.linalg.eigh(Hr)
        hist.append((it, float(f(z)), float(gr.norm()), float(ev.min()), int(Z.shape[1])))
        if verbose:
            print('it %d  F=%.15f  |gr|=%.2e  min eig=%.3e  null dim=%d' % hist[-1])
        if gr.norm() < gtol:
            break
        evm = torch.clamp(ev.abs(), min=1e-6)
        p = -Z @ (EV @ ((EV.T @ gr) / evm))
        alpha, F0 = 1.0, float(f(z))
        while alpha > 1e-8:
            zn, ok = project(z + alpha * p)
            if ok and float(f(zn)) <= F0 + 1e-15:
                break
            alpha /= 2
        if alpha <= 1e-8:
            if verbose:
                print('line search failed')
            break
        z = zn
    return z, dict(hist=hist, cons_max=float(cons(z).abs().max()), reduced_hessian_eigs=ev.numpy(),
                   lam=lam.detach().numpy(), project=project, null_basis=Z, area=f)


def perturbation_test(z, info, k=20, eps=1e-2, seed=0):
    """Random feasible moves: tangent step of length eps, projected back onto the
    constraint set; returns the smallest area change (should be > 0 at a strict minimum)."""
    g = torch.Generator().manual_seed(seed)
    Z, f, project = info['null_basis'], info['area'], info['project']
    F0 = float(f(z))
    dF = []
    for _ in range(k):
        c = torch.randn(Z.shape[1], generator=g)
        d = Z @ (c / c.norm())
        zn, ok = project(z + eps * d)
        assert ok
        dF.append(float(f(zn)) - F0)
    return min(dF), max(dF)


def checks(model, z, nsample=20000, seed=0):
    """Validity checks for a flat-faced periodic partition."""
    with torch.no_grad():
        area, vol, pl, det = model.evaluate(z)
        X, L, planes = model.unpack(z)
    X, L = X.numpy(), L.numpy()
    vol, det = vol.numpy(), float(det)
    out = dict(S=float((2 * float(area) / model.n) / (det / model.n) ** (2 / 3)),
               vol_rel_spread=float((vol.max() - vol.min()) / vol.mean()),
               vol_sum_minus_det=float(vol.sum() - det),
               planarity_max=float(pl.abs().max()))
    halfs = [[] for _ in range(model.n)]
    for (i, j, t, vl) in model.uf:
        p = np.array([X[g] + np.array(o) @ L for g, o in vl])
        c = p.mean(0)
        nr = sum(np.cross(p[k] - c, p[(k + 1) % len(p)] - c) for k in range(len(p)))
        nr /= np.linalg.norm(nr)
        halfs[i].append((nr, nr @ c, p))
        sh = t @ L
        halfs[j].append((-nr, -nr @ (c - sh), p - sh))
    convex_ok = True
    for i in range(model.n):
        allp = np.vstack([h[2] for h in halfs[i]])
        for nr, d, _ in halfs[i]:
            if np.max(allp @ nr - d) > 1e-9:
                convex_ok = False
    out['all_cells_convex'] = convex_ok
    rng = np.random.default_rng(seed)
    pts = rng.random((nsample, 3)) @ L
    cnt = np.zeros(nsample, int)
    for i in range(model.n):
        for t in IMGS:
            sh = t @ L
            inside = np.ones(nsample, bool)
            for nr, d, _ in halfs[i]:
                inside &= (pts - sh) @ nr - d <= 0
            cnt += inside
    out['mc_points'] = nsample
    out['mc_count_hist'] = {int(k): int(v) for k, v in zip(*np.unique(cnt, return_counts=True))}
    return out


def face_census(model):
    nf = [dict() for _ in range(model.n)]
    for (i, j, t, vl) in model.uf:
        for c in (i, j):
            nf[c][len(vl)] = nf[c].get(len(vl), 0) + 1
    return [tuple(sorted(d.items())) for d in nf]


def volumes(L, fsites, w):
    top = power_cells(L, fsites, w)
    m = Model(top)
    with torch.no_grad():
        return m.evaluate(m.initial())[1].numpy(), top, m
