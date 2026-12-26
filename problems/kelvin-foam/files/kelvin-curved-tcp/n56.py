"""Flat-faced equal-volume start for the TCP structure N56 (Dutour Sikiric et
al. 2010), from the atom (cell-centre) positions of a Systre .cgd file
(space group I4_1/amd, origin choice 2).  Topology = Voronoi diagram of the
76 sites; volumes are then made exactly equal with power-diagram weights
(Newton on the weights), keeping every film planar.  The film area is NOT
minimised here (curved.py does that).  Output in the JSON format of record
kelvin-flat-tcp.
usage: python n56.py N56.cgd PATH_TO_kelvin-flat-tcp_FILES"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[2])
from flatfoam import power_cells, Model, checks, face_census  # noqa: E402

# I4_1/amd (No. 141), origin choice 2: the 16 coset representatives
G = [lambda x, y, z: (x, y, z), lambda x, y, z: (-x + .5, -y, z + .5),
     lambda x, y, z: (-y + .25, x + .75, z + .25), lambda x, y, z: (y + .25, -x + .25, z + .75),
     lambda x, y, z: (-x + .5, y, -z + .5), lambda x, y, z: (x, -y, -z),
     lambda x, y, z: (y + .25, x + .75, -z + .25), lambda x, y, z: (-y + .25, -x + .25, -z + .75)]
G = G + [lambda x, y, z, f=f: f(-x, -y, -z) for f in G]
G = G + [lambda x, y, z, f=f: tuple(np.add(f(x, y, z), .5)) for f in G]   # I-centring


def orbit(p):
    out = []
    for op in G:
        q = np.mod(op(*p), 1.0)
        if not any(np.allclose(np.mod(q - r + 0.5, 1) - 0.5, 0, atol=1e-4) for r in out):
            out.append(q)
    return out


def read_cgd(path):
    cell, atoms = None, []
    for line in open(path):
        w = line.split()
        if w and w[0] == 'cell':
            cell = [float(v) for v in w[1:7]]
        if w and w[0] == 'atom':
            atoms.append((int(w[2]), [float(v) for v in w[3:6]]))
    return cell, atoms


if __name__ == '__main__':
    cell, atoms = read_cgd(sys.argv[1])
    assert cell[3:] == [90.0, 90.0, 90.0]
    fs, cn = [], []
    for c, p in atoms:
        o = orbit(p)
        print('orbit', c, p, len(o))
        fs += o
        cn += [c] * len(o)
    fs = np.array(fs)
    n = len(fs)
    L = np.diag(cell[:3])
    L *= (8 * n / np.linalg.det(L)) ** (1 / 3)      # volume 8 per cell
    w = np.zeros(n)
    V0 = 8.0
    for it in range(30):
        top = power_cells(L, fs, w)
        m = Model(top)
        cen = face_census(m)
        X = top['X']
        vol = np.zeros(n)
        D = np.zeros((n, n))
        P = fs @ L
        for (i, j, t, vl) in m.uf:
            p = np.array([X[g] + np.array(o) @ L for g, o in vl])
            c = p.mean(0)
            nr = sum(np.cross(p[k] - c, p[(k + 1) % len(p)] - c) for k in range(len(p)))
            A = np.linalg.norm(nr) / 2
            nr /= 2 * A
            d = np.linalg.norm(P[j] + t @ L - P[i])
            h = nr @ c - nr @ P[i]                          # pyramid height from site i
            vol[i] += A * h / 3
            vol[j] += A * (d - h) / 3
            if i != j:
                D[i, i] += A / (2 * d); D[j, j] += A / (2 * d)
                D[i, j] -= A / (2 * d); D[j, i] -= A / (2 * d)
        err = np.abs(vol - V0).max()
        print('it %d  max|V-8| = %.3e' % (it, err))
        if err < 1e-13:
            break
        w += np.linalg.lstsq(D, V0 - vol, rcond=None)[0]
    kinds = {}
    for c in cen:
        kinds[str(c)] = kinds.get(str(c), 0) + 1
    deg = [sum(k for _, k in c) for c in cen]
    assert deg == cn, 'Voronoi face counts differ from the cgd coordination numbers'
    z0 = m.initial()
    chk = checks(m, z0)
    print('cells', n, 'films', m.nf, 'cell types', kinds)
    print(chk)
    out = dict(name='n56', cells=n, vertices=len(X), cell_types=kinds, power_weights=w.tolist(),
               flat_equal_volume=chk, lattice=L.tolist(), vertices_xyz=X.tolist(),
               films=[dict(cells=[int(i), int(j)], shift=[int(x) for x in t],
                           verts=[[int(g), list(o)] for g, o in vl]) for (i, j, t, vl) in m.uf])
    json.dump(out, open('n56_flat.json', 'w'), indent=0)
