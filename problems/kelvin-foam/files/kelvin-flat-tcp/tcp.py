"""Flat-faced equal-volume TCP foams: Voronoi topology of the site pattern,
then minimise film area over vertex positions + lattice subject to exact
planarity and equal volumes (flatfoam.sqp).  Usage: python tcp.py NAME
NAME in kelvin, a15, c15, z, sigma."""
import sys, json, time
import numpy as np
import torch
from flatfoam import power_cells, Model, sqp, checks, face_census, perturbation_test


def orbit(ops, p):
    out = []
    for op in ops:
        q = np.mod(op(*p), 1.0)
        if not any(np.allclose(np.mod(q - r + 0.5, 1) - 0.5, 0, atol=1e-6) for r in out):
            out.append(q)
    return out


def structure(name):
    if name == 'kelvin':
        return 4 * np.eye(3), [[0, 0, 0], [.5, .5, .5]]
    if name == 'a15':
        return 4 * np.eye(3), [[0, 0, 0], [.5, .5, .5], [.25, 0, .5], [.75, 0, .5],
                               [.5, .25, 0], [.5, .75, 0], [0, .5, .25], [0, .5, .75]]
    if name == 'c15':  # MgCu2: Z16 on a diamond lattice, Z12 on the pyrochlore lattice
        fcc = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
        A = [np.mod(np.add(f, d), 1) for f in fcc for d in [(0, 0, 0), (.25, .25, .25)]]
        tet = [(5 / 8, 5 / 8, 5 / 8), (5 / 8, 3 / 8, 3 / 8), (3 / 8, 5 / 8, 3 / 8), (3 / 8, 3 / 8, 5 / 8)]
        B = [np.mod(np.add(f, d), 1) for f in fcc for d in tet]
        return 8 * np.eye(3), A + B
    if name == 'z':  # Frank-Kasper Z, P6/mmm: 3f (kagome) + 2d + 2e; z, c/a only starting values
        a, c, z = 1.0, 1.0, 0.25
        L = np.array([[a, 0, 0], [-a / 2, a * np.sqrt(3) / 2, 0], [0, 0, c]])
        fs = [[.5, 0, 0], [0, .5, 0], [.5, .5, 0], [1 / 3, 2 / 3, .5], [2 / 3, 1 / 3, .5],
              [0, 0, z], [0, 0, 1 - z]]
        return L * 4, fs
    if name == 'sigma':  # P4_2/mnm; starting parameters of the CrFe-type sigma phase
        g = [lambda x, y, z: (x, y, z), lambda x, y, z: (-x, -y, z),
             lambda x, y, z: (-y + .5, x + .5, z + .5), lambda x, y, z: (y + .5, -x + .5, z + .5),
             lambda x, y, z: (x + .5, -y + .5, -z + .5), lambda x, y, z: (-x + .5, y + .5, -z + .5),
             lambda x, y, z: (y, x, -z), lambda x, y, z: (-y, -x, -z)]
        ops = g + [lambda x, y, z, f=f: f(-x, -y, -z) for f in g]
        reps = [(0, 0, 0), (.398, .398, 0), (.464, .131, 0), (.741, .066, 0), (.183, .183, .252)]
        fs = [q for r in reps for q in orbit(ops, r)]
        return np.diag([8, 8, 8 * 0.52]), fs
    raise ValueError(name)


if __name__ == '__main__':
    name = sys.argv[1]
    L, fs = structure(name)
    fs = np.array(fs, float)
    top = power_cells(L, fs, [0] * len(fs))
    m = Model(top)
    z0 = m.initial()
    tag = ''
    if len(sys.argv) > 2 and sys.argv[2] == 'jitter':  # robustness: random start
        tag = '_jitter'
        rng = np.random.default_rng(7)
        h = 0.03 * (abs(np.linalg.det(L)) / len(fs)) ** (1 / 3)
        z0 = m.initial(X=top['X'] + h * rng.standard_normal(top['X'].shape))
    cen = face_census(m)
    print(name, 'cells', m.n, 'vertices', m.nv, 'films', m.nf)
    kinds = {}
    for c in cen:
        kinds[str(c)] = kinds.get(str(c), 0) + 1
    print('cell types (face size, count):', kinds)
    c0 = checks(m, z0)
    print('start:', c0)
    t = time.time()
    zo, info = sqp(m, z0, maxit=80)
    c1 = checks(m, zo)
    X, Lo, _ = m.unpack(zo.detach())
    ev = info['reduced_hessian_eigs']
    pmin, pmax = perturbation_test(zo, info, k=20, eps=1e-2)
    print('random feasible moves (eps=1e-2): dF min %.3e max %.3e' % (pmin, pmax))
    out = dict(name=name, cells=m.n, vertices=m.nv, films=m.nf, cell_types=kinds,
               voronoi_S=c0['S'], voronoi_vol_rel_spread=c0['vol_rel_spread'],
               flat_equal_volume=c1, constraint_max=info['cons_max'],
               reduced_grad_final=info['hist'][-1][2], reduced_hessian_min_eig=float(ev.min()),
               null_dim=int(len(ev)), random_move_dF_min=pmin, random_move_dF_max=pmax, lattice=Lo.numpy().tolist(), seconds=round(time.time() - t, 1))
    print(json.dumps(out, indent=1))
    json.dump(dict(out, vertices_xyz=X.numpy().tolist(),
                   films=[dict(cells=[int(i), int(j)], shift=[int(x) for x in t],
                               verts=[[int(g), list(o)] for g, o in vl]) for (i, j, t, vl) in m.uf]),
              open(f'{name}{tag}_flat.json', 'w'), indent=0)
