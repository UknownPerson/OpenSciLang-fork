"""Integer matrices for the 16-site spin-1/2 square. No input files or network."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

from itertools import combinations
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh

# One representative of the two isospectral E components is enough for energies.
# Signs under x -> 3-x, y -> 3-y, x <-> y. Global spin flip is appended.
IRREPS = {"A1": (1, 1, 1), "A2": (-1, -1, -1),
          "B1": (1, 1, -1), "B2": (-1, -1, 1), "E": (1, -1, 0)}
LABELS = tuple(name + p for name in IRREPS for p in "+-")
LOW = {"A1+": 0, "B1+": 0, "B2-": 1}

def require(ok, message):
    if not ok:
        raise ArithmeticError(message)

def four_bond(i, j):
    """4 S_i . S_j, in the M=0 basis. All entries are small integers."""
    require(0 <= i < j < 16, "expected ordered distinct sites")
    diff = BITS[:, i] ^ BITS[:, j]
    changed = np.flatnonzero(diff)
    dest = INDEX[STATES[changed] ^ ((1 << i) | (1 << j))]
    flip = sparse.csr_matrix((2 * diff[changed], (changed, dest)), shape=(DIM, DIM))
    return flip + sparse.diags(1 - 2 * diff, dtype=np.int64, format="csr")

def classify():
    """Partition unordered pairs using open distances and minimum image distances."""
    groups = [[], [], [], []]
    for i, j in combinations(range(16), 2):
        dx, dy = abs(i % 4 - j % 4), abs(i // 4 - j // 4)
        if 2 in (dx, dy):
            continue
        seam = max(dx, dy) == 3
        diagonal = min(dx, dy) > 0
        groups[2 * seam + diagonal].append((i, j))
    require([len(b) for b in groups] == [24, 18, 8, 14], "pair counts")
    return groups

def raising():
    """S^+ from M=0 to M=1. Its squared norm gives <S_tot^2> at M=0."""
    col, site = np.nonzero(BITS == 0)
    _, row = np.unique(STATES[col] + (1 << site), return_inverse=True)
    return sparse.csr_matrix((np.ones_like(col), (row, col)), shape=(11440, DIM))

def permutation(grid):
    return INDEX[BITS @ (1 << grid.ravel())]

def columns(label):
    """Unnormalized signed orbit sums, with the zero columns removed."""
    require(label in LABELS, "unknown symmetry sector")
    px, py, tr = IRREPS[label[:-1]]
    flip = 1 if label[-1] == "+" else -1
    actions = ((PX, px), (PY, py), (PT, tr), (PF, flip))
    orbit = [(np.arange(DIM), 1)]
    for perm, sign in actions:
        if sign:
            orbit += [(perm[v], sign * s) for v, s in orbit]
    reps = np.flatnonzero(np.minimum.reduce([v for v, s in orbit]) == np.arange(DIM))
    rows = np.concatenate([v[reps] for v, s in orbit])
    cols = np.tile(np.arange(len(reps)), len(orbit))
    data = np.repeat([s for v, s in orbit], len(reps)).astype(np.int64)
    u = sparse.csc_matrix((data, (rows, cols)), shape=(DIM, len(reps)))
    u.eliminate_zeros()
    u.data = np.sign(u.data)
    u = u[:, np.diff(u.indptr) > 0].tocsr()
    require(np.diff(u.indptr).max() == 1, "overlapping orbits")
    for perm, sign in actions:
        if sign:
            require((u[perm] - sign * u).nnz == 0, "parity")
    return u

class Block:
    """U.T U = N diagonal; mats[k] = U.T (4 H_k) U."""
    def __init__(self, label):
        self.label = label
        self.u = columns(label)
        self.n = np.diff(self.u.tocsc().indptr).astype(np.int64)
        require(self.n.min() >= 1 and self.n.max() <= 16, "orbit size")
        self.size = len(self.n)
        self.mats = []
        for h in PARTS:
            hu = h @ self.u
            m = (self.u.T @ hu).tocsr()
            require((m - m.T).nnz == 0, "nonsymmetric block")
            require(m.dtype == np.int64 and abs(m).sum(axis=1).max() <= 16*3*24,
                    "compressed matrix range")
            # Independent of H's floating-point eigensolver. For each nonzero
            # row i of U, (H U)_i must have the orbit sign and normalization.
            avg = m.copy()
            divisor = np.repeat(self.n, np.diff(m.indptr))
            require(np.all(m.data % divisor == 0), "noninteger orbit image")
            avg.data //= divisor
            require((hu - self.u @ avg).nnz == 0, "leakage outside block")
            self.mats.append(m)

    def solve(self, point, count=1, seed=2026, tol=0.):
        """Propose vectors in the (non-unit) orbit basis; no rigorous claim here."""
        g, a, b = map(float, point)
        h = self.mats[0] + g*self.mats[1] + a*self.mats[2] + g*b*self.mats[3]
        scale = sparse.diags(1 / np.sqrt(self.n))
        h = (scale @ h @ scale) * 0.25
        start = np.random.default_rng(seed).normal(size=self.size)
        e, v = eigsh(h, k=count, which="SA", tol=tol, v0=start)
        return e, scale @ v

STATES = np.array([n for n in range(1 << 16) if n.bit_count() == 8], dtype=np.int64)
DIM = len(STATES)
INDEX = np.full(1 << 16, -1, dtype=np.int64)
INDEX[STATES] = np.arange(DIM)
BITS = (STATES[:, None] >> np.arange(16)) & 1
GRID = np.arange(16).reshape(4, 4)
PX = permutation(GRID[:, ::-1])
PY = permutation(GRID[::-1, :])
PT = permutation(GRID.T)
PF = INDEX[65535 - STATES]
BONDS = classify()
PARTS = [sum(four_bond(i, j) for i, j in pairs) for pairs in BONDS]
RAISE = raising()
require(DIM == 12870 and all(h.dtype == np.int64 for h in PARTS), "basis or dtype")
require(np.array_equal(PT[PT], np.arange(DIM)), "diagonal reflection")
require(all((h[PT, :][:, PT] - h).nnz == 0 for h in PARTS), "reflection symmetry")
