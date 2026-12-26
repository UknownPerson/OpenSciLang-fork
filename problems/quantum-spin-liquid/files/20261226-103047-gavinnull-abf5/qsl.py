"""Independent 4x4 J1-J2 model with weak boundary-crossing bonds.

4H = A0 + g*A2 + a*Aa + c*Ac  (c = g*b), with integer matrices A_X = sum over
bonds of sigma_i . sigma_j in the Sz=0 basis.  Symmetry sectors of D4 x spin-flip
are spanned by unnormalised integer orbit vectors (columns of P), so that
K_X = P^T A_X P are integer and G = P^T P is an integer diagonal matrix.
"""
import itertools
import numpy as np
import scipy.sparse as sp

L = 4
N = 16


def site(x, y):
    return x + L * y


def bond_classes():
    cls = {"nn": [], "diag": [], "xnn": [], "xdiag": []}
    for i in range(N):
        for j in range(i + 1, N):
            xi, yi = i % L, i // L
            xj, yj = j % L, j // L
            d = (abs(xi - xj), abs(yi - yj))
            if d in ((1, 0), (0, 1)):
                cls["nn"].append((i, j))
            elif d == (1, 1):
                cls["diag"].append((i, j))
            elif d in ((3, 0), (0, 3)):
                cls["xnn"].append((i, j))
            elif d in ((3, 1), (1, 3), (3, 3)):
                cls["xdiag"].append((i, j))
    return cls


BONDS = bond_classes()
STATES = np.array([s for s in range(1 << N) if bin(s).count("1") == N // 2], dtype=np.int64)
DIM = len(STATES)
INDEX = -np.ones(1 << N, dtype=np.int64)
INDEX[STATES] = np.arange(DIM)


def bond_matrix(bonds):
    """Integer sparse matrix of sum sigma_i.sigma_j over the bonds."""
    diag = np.zeros(DIM, dtype=np.int64)
    rows, cols = [], []
    for i, j in bonds:
        bi = (STATES >> i) & 1
        bj = (STATES >> j) & 1
        par = bi == bj
        diag += np.where(par, 1, -1)
        anti = np.nonzero(~par)[0]
        flipped = STATES[anti] ^ ((1 << i) | (1 << j))
        rows.append(anti)
        cols.append(INDEX[flipped])
    rows = np.concatenate(rows + [np.arange(DIM)])
    cols = np.concatenate(cols + [np.arange(DIM)])
    vals = np.concatenate([np.full(len(rows) - DIM, 2, dtype=np.int64), diag])
    return sp.csr_matrix((vals, (rows, cols)), shape=(DIM, DIM), dtype=np.int64)


def all_pairs():
    return [(i, j) for i in range(N) for j in range(i + 1, N)]


# ---- symmetry group ----
SPATIAL = []  # (name, kind, permutation of sites)
for m in [((1, 0), (0, 1)), ((0, -1), (1, 0)), ((-1, 0), (0, -1)), ((0, 1), (-1, 0)),
          ((-1, 0), (0, 1)), ((1, 0), (0, -1)), ((0, 1), (1, 0)), ((0, -1), (-1, 0))]:
    perm = []
    for i in range(N):
        x, y = i % L - 1.5, i // L - 1.5
        nx = m[0][0] * x + m[0][1] * y
        ny = m[1][0] * x + m[1][1] * y
        perm.append(site(int(nx + 1.5), int(ny + 1.5)))
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    if det == 1:
        kind = "E" if m == ((1, 0), (0, 1)) else ("C2" if m == ((-1, 0), (0, -1)) else "C4")
    else:
        kind = "axis" if m[0][1] == 0 else "diagref"
    SPATIAL.append((kind, perm, m))


def apply_perm(states, perm):
    out = np.zeros_like(states)
    for i in range(N):
        out |= ((states >> i) & 1) << perm[i]
    return out


FULL = (1 << N) - 1


def group_images(flip, perm):
    s = apply_perm(STATES, perm)
    if flip:
        s = s ^ FULL
    return INDEX[s]


# sector labels: ("1D", alpha, beta, zeta) or ("E", zeta)
SECTORS = [("1D", al, be, ze) for al in (1, -1) for be in (1, -1) for ze in (1, -1)] + \
          [("E", 0, 0, ze) for ze in (1, -1)]


def sector_name(sec):
    kind, al, be, ze = sec
    if kind == "E":
        return "E" + ("+" if ze > 0 else "-")
    nm = {(1, 1): "A1", (-1, -1): "A2", (1, -1): "Bax", (-1, 1): "Bdg"}[(al, be)]
    return nm + ("+" if ze > 0 else "-")


def characters(sec):
    kind, al, be, ze = sec
    elems = []
    for flip in (0, 1):
        z = ze if flip else 1
        for k, perm, m in SPATIAL:
            if kind == "1D":
                chi = {"E": 1, "C2": 1, "C4": al * be, "axis": al, "diagref": be}[k]
            else:  # Abelian subgroup {E, Rx, Ry, C2}, Rx=+1 (x->-x), Ry=-1
                if k == "E":
                    chi = 1
                elif k == "C2":
                    chi = -1
                elif k == "axis":
                    chi = 1 if m == ((-1, 0), (0, 1)) else -1
                else:
                    continue
            elems.append((flip, perm, chi * z))
    return elems


def sector_P(sec):
    elems = characters(sec)
    imgs = [(group_images(f, p), chi) for f, p, chi in elems]
    seen = np.zeros(DIM, dtype=bool)
    rows, cols, vals = [], [], []
    col = 0
    for r in range(DIM):
        if seen[r]:
            continue
        coef = {}
        for im, chi in imgs:
            t = int(im[r])
            seen[t] = True
            coef[t] = coef.get(t, 0) + chi
        coef = {k: v for k, v in coef.items() if v != 0}
        if not coef:
            continue
        for k, v in coef.items():
            rows.append(k)
            cols.append(col)
            vals.append(v)
        col += 1
    return sp.csc_matrix((np.array(vals, dtype=np.int64), (rows, cols)), shape=(DIM, col), dtype=np.int64)


_A = None


def full_mats():
    global _A
    if _A is None:
        _A = {k: bond_matrix(v) for k, v in BONDS.items()}
        _A["S2"] = bond_matrix(all_pairs())  # 4 S^2 = 3N + 2 * this
    return _A


def sector_mats(sec):
    A = full_mats()
    P = sector_P(sec)
    out = {}
    for k in ("nn", "diag", "xnn", "xdiag", "S2"):
        out[k] = (P.T @ A[k] @ P).toarray().astype(np.int64)
    G = (P.T @ P).toarray()
    assert np.count_nonzero(G - np.diag(np.diag(G))) == 0
    out["G"] = np.diag(G).astype(np.int64)
    out["P"] = P
    return out


def K_float(m, g, a, c):
    return m["nn"] + g * m["diag"] + a * m["xnn"] + c * m["xdiag"]


def sector_eigs(m, g, a, b, k=None):
    K = K_float(m, g, a, g * b)
    d = 1.0 / np.sqrt(m["G"].astype(float))
    Hs = (K * d[:, None] * d[None, :]) / 4.0
    w, V = np.linalg.eigh(Hs)
    Y = V * d[:, None]  # sector coordinates y with v = P y
    if k is not None:
        w, Y = w[:k], Y[:, :k]
    return w, Y


def spin_of(m, y):
    Gy = m["G"] * y
    s2x4 = 3 * N * (y @ Gy) + 2 * (y @ (m["S2"] @ y))
    s2 = s2x4 / 4.0 / (y @ Gy)
    return s2, (-1 + np.sqrt(1 + 4 * s2)) / 2
