"""Multi-start local minimisation of the energy per atom (best scale) over periodic arrangements
with 3 atoms per cell. Variables: lower-triangular cell (6) and fractional coordinates of atoms 2, 3 (6).
Usage: python search3.py SEED NRANDOM NSEEDED OUT.json [PROCESSES]"""
import json, math, os, sys
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
from multiprocessing import Pool
from scipy.optimize import minimize
from ew import best

S3 = math.sqrt(3)

def unpack(x):
    cell = np.array([[x[0], 0, 0], [x[1], x[2], 0], [x[3], x[4], x[5]]])
    frac = np.array([[0, 0, 0], x[6:9], x[9:12]])
    return cell, frac

def reduce_basis(cell):
    """Pairwise (Gauss) reduction of a 3D basis; the lattice is unchanged."""
    b = [np.array(v, float) for v in cell]
    for _ in range(100):
        b.sort(key=lambda v: v @ v)
        changed = False
        for i in range(3):
            for j in range(3):
                if i != j:
                    k = round((b[i] @ b[j]) / (b[j] @ b[j]))
                    if k:
                        b[i] = b[i] - k * b[j]
                        changed = True
        if not changed:
            break
    return np.array(b)

class Budget(Exception):
    pass

STATE = {'n': 0, 'best': (1e9, None)}
MAX_EVALS = 40000

def f(x):
    STATE['n'] += 1
    if STATE['n'] > MAX_EVALS:
        raise Budget
    cell, frac = unpack(x)
    v = abs(np.linalg.det(cell))
    if v < 1e-3:
        return 1e3
    # the energy depends only on the arrangement: reduce the basis and wrap the atoms into the cell
    place = frac @ cell
    cell = reduce_basis(cell)
    frac = (place @ np.linalg.inv(cell)) % 1.0
    # excluded from the search: lattices whose reduced basis is extremely flat (prod |a_i| / volume > 60)
    lens = np.linalg.norm(cell, axis=1)
    if np.prod(lens) / v > 60:
        return 1e3
    e, _ = best(cell, frac, cut=25.0)
    e = min(e, 1e3)
    if e < STATE['best'][0]:
        STATE['best'] = (e, np.array(x))
    return e

def to_lower(cell):
    # rotate any cell to lower-triangular form (QR of transpose)
    q, r = np.linalg.qr(np.asarray(cell, float).T)
    L = r.T
    s = np.sign(np.diag(L)); s[s == 0] = 1
    L = L * s[None, :]
    return L

def pack(cell, frac):
    cell = np.asarray(cell, float); frac = np.asarray(frac, float)
    L = to_lower(cell)
    fr = (frac - frac[0]) % 1.0
    return np.array([L[0, 0], L[1, 0], L[1, 1], L[2, 0], L[2, 1], L[2, 2], *fr[1], *fr[2]])

def random_start(rng):
    # random cell with lengths ~ (3 atoms of volume 1/sqrt2) and random atoms
    while True:
        cell = rng.normal(size=(3, 3))
        cell *= (3 / math.sqrt(2) / abs(np.linalg.det(cell))) ** (1 / 3)
        lens = np.linalg.norm(cell, axis=1)
        if np.prod(lens) / abs(np.linalg.det(cell)) < 6:
            break
    frac = rng.random((3, 3))
    return pack(cell, frac)

def seeded_starts(rng, k):
    out = []
    # FCC conventional basis: primitive vectors
    P = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float) / math.sqrt(2)
    hnf = []
    for a in (1, 3):
        for c in (1, 3):
            for f_ in (1, 3):
                if a * c * f_ != 3:
                    continue
                # rows are basis vectors: reduce row 2 by row 1 and row 3 by rows 1, 2
                for b in range(a):
                    for d in range(a):
                        for e in range(c):
                            hnf.append(np.array([[a, 0, 0], [b, c, 0], [d, e, f_]], float))
    # 13 index-3 superlattices of FCC
    for H in hnf:
        cell = H @ P
        inv = np.linalg.inv(cell)
        # atoms: FCC points inside the supercell
        pts = []
        for m in np.ndindex(4, 4, 4):
            p = (np.array(m) - 1) @ P
            fr = p @ inv
            frm = fr % 1.0
            if not any(np.allclose(frm, q, atol=1e-8) or np.allclose(np.abs(frm - q) % 1, 0, atol=1e-8) for q in pts):
                pts.append(frm)
        pts = pts[:3]
        out.append(pack(cell, pts))
    # 9R
    h = math.sqrt(2 / 3)
    a1 = np.array([1, 0, 0.]); a2 = np.array([0.5, S3 / 2, 0])
    cell9 = np.array([a1, a2, a1 / 3 + a2 / 3 + [0, 0, 3 * h]])
    pos = np.array([[0, 0, 0], [*(a1 / 3 + a2 / 3)[:2], h], [0, 0, 2 * h]])
    out.append(pack(cell9, pos @ np.linalg.inv(cell9)))
    # BCC and SC superlattices (index 3 along one axis) as other seeds
    for base in (np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], float), np.eye(3)):
        cell = base.copy(); cell[2] *= 3
        out.append(pack(cell, [[0, 0, 0], [0, 0, 1 / 3], [0, 0, 2 / 3]]))
    base = list(out)
    while len(out) < k:
        x = base[rng.integers(len(base))].copy()
        x[:6] *= 1 + 0.08 * rng.normal(size=6)
        x[6:] += 0.06 * rng.normal(size=6)
        out.append(x)
    return out[:k]

def run(args):
    i, x0, tag = args
    STATE['n'], STATE['best'] = 0, (1e9, None)
    status, flags = 'ok', []
    try:
        r = minimize(f, x0, method='BFGS', options={'gtol': 1e-9, 'maxiter': 3000, 'eps': 1e-7})
        flags.append(bool(r.success))
        r = minimize(f, r.x, method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-13, 'maxiter': 4000})
        flags.append(bool(r.success))
    except Budget:
        status = 'budget'  # stopped after MAX_EVALS evaluations; the best point seen is reported
    except Exception as ex:
        status = 'error: ' + str(ex)
    e, x = STATE['best']
    # 'ok' only means no exception; 'success' holds the BFGS and Nelder-Mead success flags
    return {'i': i, 'tag': tag, 'e': float(e), 'evals': STATE['n'], 'status': status, 'success': flags,
            'x': [float(t) for t in (x if x is not None else x0)]}

if __name__ == '__main__':
    seed, nr, ns, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rng = np.random.default_rng(seed)
    starts = [(random_start(rng), 'random') for _ in range(nr)] + [(x, 'seeded') for x in seeded_starts(rng, ns)]
    jobs = [(i, x, t) for i, (x, t) in enumerate(starts)]
    procs = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    res = []
    with Pool(procs) as p, open(out + '.partial', 'w') as part:
        for d in p.imap_unordered(run, jobs):
            res.append(d)
            part.write(json.dumps(d) + '\n')
            part.flush()
    res.sort(key=lambda d: d['e'])
    json.dump(res, open(out, 'w'), indent=1)
    os.remove(out + '.partial')
    for d in res[:10]:
        print(f"{d['e']:.10f} {d['tag']} {d['status']}")
    print('runs', len(res))
