"""Open-boundary 4x4 J1-J2 Heisenberg model, exact diagonalisation (gap 2 of quantum-spin-liquid).

Conventions: S = sigma/2 (hbar = 1), J1 = 1, g = J2/J1, H = sum_edges S_i.S_j + g sum_diagonals S_i.S_j,
each unordered pair once. Site i = x + 4*y, x,y in 0..3; basis bit i = 1 means spin up at site i.
Method A: Sz_total = 0 sector (dim C(16,8) = 12870), Hamiltonian built from bit operations.
Method B: full 2^16 space, Hamiltonian built from Kronecker products of spin matrices (separate code).
Both use scipy.sparse.linalg.eigsh (implicitly restarted Lanczos, ARPACK) with seeded start vectors.
Run: python ed_4x4.py   (writes out_4x4.txt-style report to stdout, bonds_4x4.csv and corr_4x4.csv)
"""
import sys, csv, time
from collections import Counter
from math import comb
import numpy as np
import scipy
import scipy.sparse as sps
from scipy.sparse.linalg import eigsh

L, N = 4, 16
SEED = 20261226
GS = (0.0, 0.50, 0.55)
idx = lambda x, y: x + L * y
xy = lambda i: (i % L, i // L)
out_dir = sys.argv[1] if len(sys.argv) > 1 else "."


def bonds_open(L):
    e, d = [], []
    for y in range(L):
        for x in range(L):
            if x + 1 < L:
                e.append((idx(x, y), idx(x + 1, y)))
            if y + 1 < L:
                e.append((idx(x, y), idx(x, y + 1)))
            if x + 1 < L and y + 1 < L:
                d.append((idx(x, y), idx(x + 1, y + 1)))
                d.append((idx(x + 1, y), idx(x, y + 1)))
    return e, d


def validate(e, d, L):
    msgs = []
    if len(e) != 2 * L * (L - 1):
        msgs.append(f"edge count {len(e)} != {2*L*(L-1)}")
    if len(d) != 2 * (L - 1) ** 2:
        msgs.append(f"diagonal count {len(d)} != {2*(L-1)**2}")
    for name, lst, dist2 in (("edge", e, 1), ("diagonal", d, 2)):
        c = Counter(frozenset(b) for b in lst)
        msgs += [f"repeated {name} {sorted(k)}" for k, v in c.items() if v > 1]
        for i, j in lst:
            (xi, yi), (xj, yj) = xy(i), xy(j)
            if (xi - xj) ** 2 + (yi - yj) ** 2 != dist2:
                msgs.append(f"{name} {(i, j)} wrong length")
    return msgs


# ---------------- Method A: fixed-Sz sector ----------------
class Sector:
    def __init__(self, n, nup):
        allst = np.arange(2 ** n, dtype=np.int64)
        pc = np.zeros_like(allst)
        for k in range(n):
            pc += (allst >> k) & 1
        self.n, self.s = n, allst[pc == nup]
        self.D = len(self.s)
        assert self.D == comb(n, nup)

    def find(self, t):
        r = np.searchsorted(self.s, t)
        assert np.all(self.s[r] == t)
        return r

    def sdots(self, i, j):
        s = self.s
        a, b = (s >> i) & 1, (s >> j) & 1
        diag = np.where(a == b, 0.25, -0.25)
        m = a != b
        cols = np.nonzero(m)[0]
        rows = self.find(s[m] ^ ((1 << i) | (1 << j)))
        D = self.D
        return (sps.csr_matrix((diag, (np.arange(D), np.arange(D))), shape=(D, D))
                + sps.csr_matrix((np.full(len(cols), 0.5), (rows, cols)), shape=(D, D)))

    def ham(self, bonds_w):
        H = sps.csr_matrix((self.D, self.D))
        for (i, j), w in bonds_w:
            H = H + w * self.sdots(i, j)
        return H.tocsr()

    def permute(self, perm):
        """Index map for the site permutation i -> perm[i]."""
        t = np.zeros_like(self.s)
        for i in range(self.n):
            t |= ((self.s >> i) & 1) << perm[i]
        return self.find(t)

    def flip(self):
        return self.find(self.s ^ (2 ** self.n - 1))


def lowest(H, k, seed):
    v0 = np.random.default_rng(seed).standard_normal(H.shape[0])
    w, v = eigsh(H, k=k, which="SA", v0=v0, tol=0, ncv=max(4 * k, 40))
    o = np.argsort(w)
    return w[o], v[:, o]


def groups(w, tol=1e-8):
    gs, cur = [], [0]
    for k in range(1, len(w)):
        if w[k] - w[cur[0]] < tol:
            cur.append(k)
        else:
            gs.append(cur); cur = [k]
    gs.append(cur)
    return gs


# D4 about the plaquette centre (1.5, 1.5)
D4 = {
    "E": lambda x, y: (x, y), "C4": lambda x, y: (3 - y, x), "C2": lambda x, y: (3 - x, 3 - y),
    "C4^3": lambda x, y: (y, 3 - x), "sx": lambda x, y: (3 - x, y), "sy": lambda x, y: (x, 3 - y),
    "sd": lambda x, y: (y, x), "sd'": lambda x, y: (3 - y, 3 - x),
}
PERMS = {k: [idx(*f(*xy(i))) for i in range(N)] for k, f in D4.items()}
CLASSES = ("E", "C4", "C2", "sx", "sd")
IRREPS = {(1, 1, 1, 1, 1): "A1", (1, 1, 1, -1, -1): "A2", (1, -1, 1, 1, -1): "B1",
          (1, -1, 1, -1, 1): "B2", (2, 0, -2, 0, 0): "E"}


def irrep(chars):
    key = tuple(int(round(c)) for c in chars)
    if max(abs(c - k) for c, k in zip(chars, key)) > 1e-6:
        return "?"
    # reduce reducible representations
    tab = {n: np.array(k, float) for k, n in IRREPS.items()}
    size = np.array([1, 2, 1, 2, 2], float)
    out = []
    for n, ch in tab.items():
        m = int(round(np.dot(size * ch, key) / 8))
        out += [n] * m
    return "+".join(out) if out else "?"


def main():
    t0 = time.time()
    print(f"python {sys.version.split()[0]}, numpy {np.__version__}, scipy {scipy.__version__}, seed {SEED}")
    e, d = bonds_open(L)
    print(f"open {L}x{L}: {len(e)} edges, {len(d)} diagonals; validator: {validate(e, d, L) or 'OK'}")
    eps = np.array([(-1) ** sum(xy(i)) for i in range(N)], float)
    sec0, sec1, sec2 = Sector(N, 8), Sector(N, 9), Sector(N, 10)
    print(f"sector dims: Sz=0 {sec0.D}, Sz=1 {sec1.D}, Sz=2 {sec2.D}")
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    SD0 = {p: sec0.sdots(*p) for p in pairs}
    S2 = 0.75 * N * sps.identity(sec0.D) + 2 * sum(SD0.values())
    pidx = {k: sec0.permute(p) for k, p in PERMS.items()}
    fidx = sec0.flip()

    # positive control on the same engine: Majumdar-Ghosh periodic chain, N=16, J2/J1=1/2 -> E0 = -3N/8 = -6
    mg = [((i, (i + 1) % N), 1.0) for i in range(N)] + [((i, (i + 2) % N), 0.5) for i in range(N)]
    w, _ = lowest(sec0.ham(mg), 4, SEED)
    print(f"control MG chain N=16: lowest Sz=0 levels {np.round(w, 12).tolist()} (exact: -6 twofold)")

    bonds_rows, corr_rows, report = [], [], {}
    for g in GS:
        bw = [(b, 1.0) for b in e] + [(b, g) for b in d]
        H0 = sec0.ham(bw)
        w0, v0 = lowest(H0, 16, SEED)
        H1, H2 = sec1.ham(bw), sec2.ham(bw)
        w1, v1 = lowest(H1, 4, SEED + 1)
        w2, v2 = lowest(H2, 2, SEED + 2)
        res1 = max(np.linalg.norm(H1 @ v1[:, k] - w1[k] * v1[:, k]) for k in range(len(w1)))
        res2 = max(np.linalg.norm(H2 @ v2[:, k] - w2[k] * v2[:, k]) for k in range(len(w2)))
        psi = v0[:, 0]
        print(f"\n===== g = {g:.2f} =====")
        print("Sz=0 levels (16 computed, last possibly incomplete multiplet dropped): "
              "E, total S (from <S^2>), D4 irrep, trace of spin flip over the multiplet "
              "(= sum of its +-1 parities), residual")
        for gr in groups(w0)[:-1]:
            V = v0[:, gr]
            s2 = np.linalg.eigvalsh(V.T @ (S2 @ V))
            S = [(-1 + np.sqrt(1 + 4 * x)) / 2 for x in s2]
            ch = [np.trace(V.T @ V[pidx[c]]) for c in CLASSES]
            fl = np.trace(V.T @ V[fidx])
            res = max(np.linalg.norm(H0 @ V[:, k] - w0[gr[k]] * V[:, k]) for k in range(len(gr)))
            print(f"  E={w0[gr[0]]: .12f}  deg_Sz0={len(gr)}  S={np.round(S, 6).tolist()}  "
                  f"D4={irrep(ch)} chars(E,C4,C2,sx,sd)={np.round(ch, 6).tolist()}  flipTr={fl:+.6f}  res={res:.1e}")
        print(f"lowest Sz=1 levels: {np.round(w1, 12).tolist()}  max residual {res1:.1e}")
        print(f"lowest Sz=2 levels: {np.round(w2, 12).tolist()}  max residual {res2:.1e}")
        E0 = w0[0]
        assert w0[1] - w0[0] > 1e-6, "ground state degenerate"
        C = np.full((N, N), 0.75)
        for (i, j), M in SD0.items():
            C[i, j] = C[j, i] = psi @ (M @ psi)
        Eb = sum(C[i, j] for i, j in e) + g * sum(C[i, j] for i, j in d)
        q = {"(pi,pi)": (np.pi, np.pi), "(pi,0)": (np.pi, 0), "(0,pi)": (0, np.pi), "(0,0)": (0, 0)}
        R = np.array([xy(i) for i in range(N)], float)
        Sq = {}
        for k, v in q.items():
            f = np.exp(1j * (R @ np.array(v, float)))
            Sq[k] = float(np.real(f.conj() @ C @ f)) / N
        # D4 consistency of bond correlations
        dev = 0.0
        for p in PERMS.values():
            dev = max(dev, np.max(np.abs(C - C[np.ix_(p, p)])))
        print(f"E0 = {E0:.12f}, E0/N = {E0/N:.12f}, bond-sum check |E0 - sum| = {abs(E0-Eb):.1e}")
        print(f"gaps: E1(Sz=0)-E0 = {w0[1]-E0:.10f}, E(Sz=1)-E0 = {w1[0]-E0:.10f}, E(Sz=2)-E0 = {w2[0]-E0:.10f}")
        print("S(q) = (1/N) sum_{i,j} exp(iq.(r_i-r_j)) <S_i.S_j>, i=j included (3/4):")
        print("  " + ", ".join(f"S{k} = {v:.10f}" for k, v in Sq.items()))
        print(f"  m^2 = S(pi,pi)/N = {Sq['(pi,pi)']/N:.10f}; zz-only S^zz(pi,pi) = S(pi,pi)/3 = {Sq['(pi,pi)']/3:.10f} (singlet)")
        print(f"max D4 violation of <S_i.S_j>: {dev:.1e}")
        hz = [C[idx(x, y), idx(x + 1, y)] for y in range(L) for x in range(L - 1)]
        print("horizontal NN <S.S>, rows y=0..3, bonds x-x+1 = 0-1,1-2,2-3:")
        for y in range(L):
            print("  y=%d: " % y + "  ".join(f"{C[idx(x,y), idx(x+1,y)]: .10f}" for x in range(L - 1)))
        print("diagonal <S.S>, plaquette (x,y) lower-left: [(x,y)-(x+1,y+1), (x+1,y)-(x,y+1)]:")
        for y in range(L - 1):
            print("  y=%d: " % y + "  ".join(
                f"[{C[idx(x,y), idx(x+1,y+1)]: .8f},{C[idx(x+1,y), idx(x,y+1)]: .8f}]" for x in range(L - 1)))
        # connected dimer-dimer correlations, reference bond b0 = (1,1)-(2,1)
        b0 = (idx(1, 1), idx(2, 1))
        phi = sec0.sdots(*b0) @ psi
        print("connected dimer correlation D(b0,b) = <B_b0 B_b> - <B_b0><B_b>, B = S_i.S_j, b0 = (1,1)-(2,1):")
        for y in range(L):
            vals = []
            for x in range(L - 1):
                b = (idx(x, y), idx(x + 1, y))
                vals.append(np.nan if set(b) & set(b0) else phi @ (sec0.sdots(*b) @ psi) - C[b0] * C[b])
            print(f"  horizontal y={y}: " + "  ".join("  (overlap)" if np.isnan(v) else f"{v: .10f}" for v in vals))
        report[g] = (E0, C)
        for t, lst in (("edge", e), ("diagonal", d)):
            for i, j in lst:
                bonds_rows.append((g, t, i, j, *xy(i), *xy(j), C[i, j]))
        for i, j in pairs:
            corr_rows.append((g, i, j, *xy(i), *xy(j), C[i, j]))

        # negative control: double-count edge (0,0)-(1,0)
        if g == 0.50:
            bad = bw + [((0, 1), 1.0)]
            print(f"negative control (edge (0,1) twice): validator: {validate(e + [(0, 1)], d, L)}")
            wb, vb = lowest(sec0.ham(bad), 2, SEED)
            pb = vb[:, 0]
            Cb = np.full((N, N), 0.75)
            for (i, j), M in SD0.items():
                Cb[i, j] = Cb[j, i] = pb @ (M @ pb)
            devb = max(np.max(np.abs(Cb - Cb[np.ix_(p, p)])) for p in PERMS.values())
            print(f"  E0 = {wb[0]:.12f} (correct {E0:.12f}); max D4 violation of <S_i.S_j> = {devb:.3e}")

    # lowest excited singlet vs lowest triplet: where do they cross on this finite open lattice?
    from scipy.optimize import brentq

    def split(g):
        bw = [(b, 1.0) for b in e] + [(b, g) for b in d]
        w, v = lowest(sec0.ham(bw), 8, SEED)
        S2v = np.einsum("ik,ik->k", v, S2 @ v)
        singlets = w[np.abs(S2v) < 1e-6]
        trip = lowest(sec1.ham(bw), 1, SEED + 1)[0][0]
        return singlets[1] - trip
    gx = brentq(split, 0.50, 0.55, xtol=1e-10)
    print(f"\nE(lowest excited S=0) - E(lowest S=1): {split(0.50):+.10f} at g=0.50, {split(0.55):+.10f} at g=0.55; "
          f"zero (finite-size level crossing on open 4x4) at g = {gx:.8f}")

    # ---------------- Method B: full 2^16 space, Kronecker construction ----------------
    print("\n===== Method B: full Hilbert space (65536), Kronecker products =====")
    sz = sps.csr_matrix(np.diag([-0.5, 0.5]))       # basis order |down>,|up> = bit 0,1
    sp_ = sps.csr_matrix(np.array([[0, 0], [1.0, 0]]))
    one = sps.identity(2, format="csr")

    def site(op, i):
        M = sps.identity(1, format="csr")
        for k in reversed(range(N)):                  # bit k <-> kron position N-1-k
            M = sps.kron(M, op if k == i else one, format="csr")
        return M
    Z = [site(sz, i) for i in range(N)]
    P = [site(sp_, i) for i in range(N)]
    dot = lambda i, j: Z[i] @ Z[j] + 0.5 * (P[i] @ P[j].T + P[i].T @ P[j])
    for g in (0.50, 0.55):
        H = sum(dot(i, j) for i, j in e) + g * sum(dot(i, j) for i, j in d)
        w, v = lowest(H.tocsr(), 3, SEED + 7)
        psi = v[:, 0]
        E0, C = report[g]
        CB = np.full((N, N), 0.75)
        for i, j in pairs:
            CB[i, j] = CB[j, i] = psi @ (dot(i, j) @ psi)
        totS2 = 0.75 * N + 2 * sum(CB[i, j] for i, j in pairs)
        print(f"g={g:.2f}: E0(B) = {w[0]:.12f}, |E0(A)-E0(B)| = {abs(w[0]-E0):.1e}, next levels {np.round(w[1:], 10).tolist()}, "
              f"<S^2> = {totS2:.2e}, max|C_A - C_B| = {np.max(np.abs(CB - C)):.1e}")

    with open(f"{out_dir}/bonds_4x4.csv", "w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["g", "type", "i", "j", "xi", "yi", "xj", "yj", "SiSj"])
        wr.writerows([(f"{r[0]:.2f}", *r[1:8], f"{r[8]:.12f}") for r in bonds_rows])
    with open(f"{out_dir}/corr_4x4.csv", "w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["g", "i", "j", "xi", "yi", "xj", "yj", "SiSj"])
        wr.writerows([(f"{r[0]:.2f}", *r[1:7], f"{r[7]:.12f}") for r in corr_rows])
    print(f"\nwall time {time.time()-t0:.1f} s")


if __name__ == "__main__":
    main()
