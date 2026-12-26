"""Flat-faced equal-volume Laves-phase foams C14 (MgZn2) and C36 (MgNi2),
P6_3/mmc, built with flatfoam.py of record kelvin-flat-tcp (same steps as its
tcp.py: Voronoi topology of the site pattern, then exact-planarity +
equal-volume minimisation of film area over vertices and lattice).
Site parameters are starting values only; the cell census is checked.
usage: python laves.py c14|c36 PATH_TO_kelvin-flat-tcp_FILES"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[2])
from flatfoam import power_cells, Model, sqp, checks, face_census, perturbation_test  # noqa: E402

OPS = [lambda x, y, z: (x, y, z), lambda x, y, z: (-y, x - y, z), lambda x, y, z: (-x + y, -x, z),
       lambda x, y, z: (-x, -y, z + .5), lambda x, y, z: (y, -x + y, z + .5), lambda x, y, z: (x - y, x, z + .5),
       lambda x, y, z: (y, x, -z), lambda x, y, z: (x - y, -y, -z), lambda x, y, z: (-x, -x + y, -z),
       lambda x, y, z: (-y, -x, -z + .5), lambda x, y, z: (-x + y, y, -z + .5), lambda x, y, z: (x, x - y, -z + .5)]
OPS = OPS + [lambda x, y, z, f=f: f(-x, -y, -z) for f in OPS]   # P6_3/mmc (No. 194)


def orbit(p):
    out = []
    for op in OPS:
        q = np.mod(op(*p), 1.0)
        if not any(np.allclose(np.mod(q - r + 0.5, 1) - 0.5, 0, atol=1e-6) for r in out):
            out.append(q)
    return out


def structure(name):
    if name == 'c14':   # Mg 4f z=0.063; Zn 2a; Zn 6h x=-0.17; c/a = sqrt(8/3)
        reps, ca = [(1 / 3, 2 / 3, 0.063), (0, 0, 0), (-0.17, -0.34, 0.25)], np.sqrt(8 / 3)
    elif name == 'c36':  # Mg 4e z=3/32, Mg 4f z=0.844; Ni 4f z=0.125, 6g, 6h x=1/6; c/a = 2 sqrt(8/3)
        reps, ca = [(0, 0, 3 / 32), (1 / 3, 2 / 3, 0.844), (1 / 3, 2 / 3, 0.125), (.5, 0, 0),
                    (1 / 6, 1 / 3, 0.25)], 2 * np.sqrt(8 / 3)
    else:
        raise ValueError(name)
    fs = [q for r in reps for q in orbit(r)]
    n = len(fs)
    L = np.array([[1, 0, 0], [-.5, np.sqrt(3) / 2, 0], [0, 0, ca]])
    L *= (8 * n / np.linalg.det(L)) ** (1 / 3)    # volume 8 per cell
    return L, np.array(fs)


if __name__ == '__main__':
    name = sys.argv[1]
    L, fs = structure(name)
    top = power_cells(L, fs, [0] * len(fs))
    m = Model(top)
    kinds = {}
    for c in face_census(m):
        kinds[str(c)] = kinds.get(str(c), 0) + 1
    print(name, 'cells', m.n, 'vertices', m.nv, 'films', m.nf)
    print('cell types (face size, count):', kinds)
    z0 = m.initial()
    c0 = checks(m, z0)
    print('start:', c0)
    zo, info = sqp(m, z0, maxit=80)
    c1 = checks(m, zo)
    X, Lo, _ = m.unpack(zo.detach())
    ev = info['reduced_hessian_eigs']
    pmin, pmax = perturbation_test(zo, info, k=20, eps=1e-2)
    out = dict(name=name, cells=m.n, vertices=m.nv, films=m.nf, cell_types=kinds,
               voronoi_S=c0['S'], voronoi_vol_rel_spread=c0['vol_rel_spread'],
               flat_equal_volume=c1, constraint_max=info['cons_max'],
               reduced_grad_final=info['hist'][-1][2], reduced_hessian_min_eig=float(ev.min()),
               null_dim=int(len(ev)), random_move_dF_min=pmin, random_move_dF_max=pmax,
               lattice=Lo.numpy().tolist())
    print(json.dumps(out, indent=1))
    json.dump(dict(out, vertices_xyz=X.numpy().tolist(),
                   films=[dict(cells=[int(i), int(j)], shift=[int(x) for x in t],
                               verts=[[int(g), list(o)] for g, o in vl]) for (i, j, t, vl) in m.uf]),
              open(f'{name}_flat.json', 'w'), indent=0)
