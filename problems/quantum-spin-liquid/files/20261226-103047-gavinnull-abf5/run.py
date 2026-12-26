"""Independent check of j1j2-edge-crossing.  Run: python run.py  (about 4-5 minutes).
Needs qsl.py and cert.py in the same directory; writes mats.pkl, P.pkl in the cwd."""
import itertools, math, pickle, time
from fractions import Fraction as Fr
import numpy as np
import scipy.sparse.linalg as ssl
from scipy.optimize import brentq
import qsl

T0 = time.time()


def rdn(x, k):   # decimal string of x rounded down (outward for lower bounds)
    return "%.*f" % (k, Fr(math.floor(Fr(x) * 10 ** k), 10 ** k))


def rup(x, k):   # rounded up (outward for upper bounds)
    return "%.*f" % (k, Fr(-math.floor(-Fr(x) * 10 ** k), 10 ** k))


print("== 0. model and sectors")
print("bond counts", {k: len(v) for k, v in qsl.BONDS.items()})
mats, Ps, tot = {}, {}, 0
for sec in qsl.SECTORS:
    m = qsl.sector_mats(sec)
    Ps[sec] = m.pop("P")
    mats[sec] = m
    tot += len(m["G"]) * (2 if sec[0] == "E" else 1)
print("sector dims", {qsl.sector_name(s): len(m["G"]) for s, m in mats.items()}, "sum (E twice)", tot, "of", qsl.DIM)
pickle.dump(mats, open("mats.pkl", "wb"))
pickle.dump(Ps, open("P.pkl", "wb"))
import cert  # noqa: E402  (loads mats.pkl)

A = qsl.full_mats()
for (g, a, b) in [(0.5, 0.1, 0.1), (0.55, 0.0, 0.0)]:
    H = (A["nn"] + g * A["diag"] + a * A["xnn"] + g * b * A["xdiag"]).astype(float) / 4
    w = np.sort(ssl.eigsh(H, k=8, which="SA", v0=np.ones(qsl.DIM), tol=1e-13)[0])
    sec = []
    for s, m in mats.items():
        sec += list(cert.low_eig(m, (g, a, g * b), 4)[0]) * (2 if s[0] == "E" else 1)
    print((g, a, b), "8 lowest: max |Sz=0 Lanczos - sector union| = %.1e" % np.abs(w - np.sort(sec)[:8]).max())
for (g, a, b) in [(0.5, 0, 0), (0.55, 0, 0), (0.5, 0.1, 0.1)]:
    lev = []
    for s, m in mats.items():
        e, Y = cert.low_eig(m, (g, a, g * b), 2)
        lev += [(round(float(x), 6), qsl.sector_name(s), round(float(qsl.spin_of(m, y)[1]), 6)) for x, y in zip(e, Y.T)]
    print((g, a, b), "lowest (E, sector, S):", sorted(lev)[:5])

print("== 1. level-count certificate on C=[1/2,141/256]x[0,13/128]x[0,15/256] in (g,a,c=g*b)")
SIG = Fr(-861, 128)   # -6.7265625 >= -6.73 (the original record's cutoff)
print("sigma =", SIG, "=", float(SIG))
box = [(Fr(1, 2), Fr(141, 256)), (Fr(0), Fr(13, 128)), (Fr(0), Fr(15, 256))]
verts = list(itertools.product(*box))
center = tuple((lo + hi) / 2 for lo, hi in box)
for s, m in mats.items():
    nm = qsl.sector_name(s)
    lam_c, Y = cert.low_eig(m, center, 2)
    if nm in ("A1+", "Bax+", "Bdg-"):
        y = Y[:, 0]
        w = np.round(m["G"] * y * 2 ** 12).astype(np.int64)
        ok = all(cert.verified_pd(m, v, SIG, w)[0] for v in verts)
        mr = max(cert.Ritz(m, y).rho(v) for v in verts)
        print(nm, "K-4sG+16ww^T PD at 8 vertices:", ok, "| max Rayleigh <= %s < sigma: %s" % (rup(mr, 6), mr < SIG))
    else:
        print(nm, "K-4sG PD at 8 vertices:", all(cert.verified_pd(m, v, SIG)[0] for v in verts))
m = cert.by_name("A1+")
w = np.round(m["G"] * cert.low_eig(m, center)[1][:, 0] * 2 ** 12).astype(np.int64)
print("control A1+ with sigma=-6.5 (two levels below):", [cert.verified_pd(m, v, Fr(-13, 2), w)[0] for v in verts])
print("control Bax+ without rank-one:", [cert.verified_pd(m_, v, SIG)[0] for m_ in [cert.by_name("Bax+")] for v in verts])

print("== 2. monotonicity of Phi = lam_min(Bax+) - lam_min(Bdg-) by concavity secants")
STEP = (Fr(1, 64), Fr(1, 32), Fr(1, 64))
ORIG = (Fr(1, 2), Fr(0), Fr(0))
NB = (4, 4, 4)


def pt(idx):
    return tuple(o + k * s for o, k, s in zip(ORIG, idx, STEP))


sec2 = {"s": cert.by_name("Bax+"), "t": cert.by_name("Bdg-")}
Lb, fails = {}, 0
for idx in itertools.product(*(range(-1, n + 2) for n in NB)):
    for key, m in sec2.items():
        mu, lam = cert.lower_bound(m, pt(idx))
        fails += mu is None
        Lb[key, idx] = mu
print("certified lower bounds at", len(Lb), "grid points; failures", fails)
DIRS = {"g": ((1, 0, 0), STEP[0]), "a": ((0, 1, 0), STEP[1]), "c": ((0, 0, 1), STEP[2]), "t": ((0, 1, 1), STEP[1])}
res = {d: [] for d in DIRS}
for b in itertools.product(*(range(n) for n in NB)):
    cen = tuple(o + (k + Fr(1, 2)) * s for o, k, s in zip(ORIG, b, STEP))
    vidx = [tuple(bi + di for bi, di in zip(b, d)) for d in itertools.product((0, 1), repeat=3)]
    rz = {k: cert.Ritz(m, cert.low_eig(m, cen)[1][:, 0]) for k, m in sec2.items()}
    rho = {(k, v): rz[k].rho(pt(v)) for k in sec2 for v in vidx}
    for d, (sh, h) in DIRS.items():
        ul = {}
        for k in sec2:
            up = max((rho[k, v] - Lb[k, tuple(x - s for x, s in zip(v, sh))]) / h for v in vidx)
            lo = min((Lb[k, tuple(x + s for x, s in zip(v, sh))] - rho[k, v]) / h for v in vidx)
            ul[k] = (up, lo)
        res[d].append((ul["s"][1] - ul["t"][0], ul["s"][0] - ul["t"][1]))
for d in DIRS:
    print("dir %s: over 64 boxes D Phi >= %s (worst), D Phi <= %s (worst)"
          % (d, rdn(min(r[0] for r in res[d]), 4), rup(max(r[1] for r in res[d]), 4)))
print("certified dPhi/dg<0:", all(r[1] < 0 for r in res["g"]), " dPhi/dc<0:", all(r[1] < 0 for r in res["c"]),
      " dPhi/da>0:", all(r[0] > 0 for r in res["a"]), " dPhi along (0,1,1/2)<0:", all(r[1] < 0 for r in res["t"]))
print("control: boxes where 'dPhi/da<0' would be certified:", sum(r[1] < 0 for r in res["a"]),
      "; 'dPhi/dg>0':", sum(r[0] > 0 for r in res["g"]))
cl = [Lb[k, i] for k in "st" for i in itertools.product((0, 4), repeat=3)]
print("min certified lam_min(Bax+), lam_min(Bdg-) on box corners: >= %s (vs max Rayleigh of A1+ above)" % rdn(min(cl), 5))

print("== 3. exact Temple enclosures of F = Es - Et (beta = sigma)")
ms, mt, m0 = cert.by_name("Bax+"), cert.by_name("Bdg-"), cert.by_name("A1+")


def F_float(g, a, b):
    p = (g, a, g * b)
    return cert.low_eig(ms, p)[0][0] - cert.low_eig(mt, p)[0][0]


def F_cert(g, a, b):
    g, a, b = Fr(g), Fr(a), Fr(b)
    p = (g, a, g * b)
    pf = tuple(float(x) for x in p)
    rs, ls = cert.Ritz(ms, cert.low_eig(ms, pf)[1][:, 0]).temple(p, SIG)
    rt, lt = cert.Ritz(mt, cert.low_eig(mt, pf)[1][:, 0]).temple(p, SIG)
    lo, hi = ls - rt, rs - lt
    return (1 if lo > 0 else (-1 if hi < 0 else 0)), lo, hi


rows = [("open g", lambda x: (x, 0, 0), "0.52230389108", "0.52230389110", (1, -1)),
        ("a=0,b=0.02 g", lambda x: (x, 0, Fr("0.02")), "0.50863731710", "0.50863731712", (1, -1)),
        ("a=0.02,b=0 g", lambda x: (x, Fr("0.02"), 0), "0.53107901244", "0.53107901246", (1, -1)),
        ("g=0.5,a=0 b0", lambda x: (Fr("0.5"), 0, x), "0.03301782237", "0.03301782239", (1, -1)),
        ("g=0.55,b=0 a0", lambda x: (Fr("0.55"), x, 0), "0.06375835093", "0.06375835095", (-1, 1)),
        ("g=0.5,a=b=t t0", lambda x: (Fr("0.5"), x, x), "0.09813472225", "0.09813472227", (1, -1))]
for name, f, lo, hi, want in rows:
    s1, s2 = F_cert(*f(Fr(lo))), F_cert(*f(Fr(hi)))
    root = brentq(lambda x: F_float(*(float(v) for v in f(x))), float(lo) - 1e-6, float(hi) + 1e-6, xtol=1e-15)
    print("%-15s [%s, %s]: signs %+d %+d ok=%s  F(ends)~ %.3e %.3e  own float root %.13f"
          % (name, lo, hi, s1[0], s2[0], (s1[0], s2[0]) == want, float(s1[1]), float(s2[1]), root))
for name, f, lo, hi, want in rows[:1] + rows[3:4]:
    d = Fr(hi) - Fr(lo)
    print("control shifted bracket", name, "signs", F_cert(*f(Fr(hi)))[0], F_cert(*f(Fr(hi) + d))[0])
for q in [("0.5", 0, 0), ("0.55", 0, 0), ("0.5", "0.1", 0), ("0.55", "0.1", 0), ("0.5", 0, "0.1"), ("0.55", 0, "0.1"),
          ("0.5", "0.1", "0.1"), ("0.55", "0.1", "0.1"), ("0.5", 0, "0.02"), ("0.55", "0.02", 0),
          ("0.5", 0, "0.033"), ("0.55", "0.033", 0), ("0.5", 0, "0.0331")]:
    s, lo, hi = F_cert(*q)
    print("F%s in [%s, %s] sign %+d" % (str(q).replace("'", ""), rdn(lo, 12), rup(hi, 12), s))


def spin_cert(m, p, y):
    """Exact <S^2> of the Ritz vector and sin^2 of its angle to the exact lowest vector.
    The block has one eigenvalue below SIG (section 1), so ||(H-rho)v||^2 >= sin^2 (SIG-rho)^2,
    i.e. sin^2 <= eps^2/(SIG-rho)^2 = (rho-lower)/(SIG-rho).  S^2 commutes with H and the block
    symmetries, so <S^2>_v = cos^2 s1 + sin^2 <u|S^2|u> with 0 <= S^2 <= 72: |<S^2>_v - s1| <= 72 sin^2."""
    rz = cert.Ritz(m, y)
    rho, lo = rz.temple(p, SIG)
    sin2 = (rho - lo) / (SIG - rho)
    assert np.abs(m["S2"]).sum(axis=1).max() < 2 ** 38
    y64 = np.array(rz.yi, dtype=np.int64)
    y0 = y64 % (1 << 24)
    y1 = (y64 - y0) >> 24
    S2y = (m["S2"] @ y1).astype(object) * (1 << 24) + (m["S2"] @ y0).astype(object)
    s2 = Fr(3 * qsl.N * rz.gG + 2 * int(sum(S2y * np.array(rz.yi, dtype=object))), 4 * rz.gG)
    S = [S for S in range(9) if abs(s2 - S * (S + 1)) <= 72 * sin2]
    return s2, sin2, (S[0] if len(S) == 1 and 72 * sin2 < 1 else None)


pS = (Fr("0.525"), Fr("0.05"), Fr("0.02625"))
for nm, m in (("A1+", m0), ("Bax+", ms), ("Bdg-", mt)):
    s2, sin2, S = spin_cert(m, pS, cert.low_eig(m, tuple(float(x) for x in pS))[1][:, 0])
    print(nm, "at (g,a,b)=(0.525,0.05,0.05): exact <S^2>_v = %.12f, sin^2 <= %.1e, certified S = %s" % (float(s2), float(sin2), S))
Y2 = cert.low_eig(mt, tuple(float(x) for x in pS), 2)[1]
s2, sin2, S = spin_cert(mt, pS, np.sqrt(0.9) * Y2[:, 0] + np.sqrt(0.1) * Y2[:, 1])
print("control Bdg- vector mixed with 10%% of 2nd eigvec: 72 sin^2 <= %.2f, certified S = %s" % (float(72 * sin2), S))

print("== 4. open-boundary observables (float)")
P0 = [Ps[s] for s in Ps if qsl.sector_name(s) == "A1+"][0]
Bm = {}


def Bop(i, j):
    if (i, j) not in Bm:
        Bm[i, j] = qsl.bond_matrix([(i, j)]).astype(float) / 4.0
    return Bm[i, j]


for g in (0.5, 0.55):
    e0, Y0 = cert.low_eig(m0, (g, 0, 0))
    es, et = cert.low_eig(ms, (g, 0, 0))[0][0], cert.low_eig(mt, (g, 0, 0))[0][0]
    v = P0 @ Y0[:, 0]
    v = v / np.linalg.norm(v)
    eps = [(-1) ** ((i % 4) + (i // 4)) for i in range(16)]
    ms2 = (12.0 + sum(2 * eps[i] * eps[j] * (v @ (Bop(i, j) @ v)) for i in range(16) for j in range(i + 1, 16))) / 256
    Dx = sum((-1) ** x * Bop(qsl.site(x, y), qsl.site(x + 1, y)) for y in range(4) for x in range(3)) / 12
    Dy = sum((-1) ** y * Bop(qsl.site(x, y), qsl.site(x, y + 1)) for x in range(4) for y in range(3)) / 12
    dx, dy = v @ (Dx @ v), v @ (Dy @ v)
    dx2, dy2 = np.linalg.norm(Dx @ v) ** 2, np.linalg.norm(Dy @ v) ** 2
    out = {"E0/16": e0[0] / 16, "S(pi,pi)": 16 * ms2, "Ms2": ms2, "Dx": dx, "Dy": dy, "Dx2": dx2, "Dy2": dy2,
           "var": dx2 - dx * dx}
    for lab, (b1, b2) in (("h", ((4, 5), (6, 7))), ("v", ((1, 5), (9, 13)))):
        u1, u2 = Bop(*b1) @ v, Bop(*b2) @ v
        out.update({lab + "B": v @ u1, lab + "B'": v @ u2, lab + "BB'": u1 @ u2, lab + "conn": u1 @ u2 - (v @ u1) * (v @ u2)})
    out.update({"Es-E0": es - e0[0], "Et-E0": et - e0[0]})
    print("g=%.2f" % g, {k: round(float(x), 9) for k, x in out.items()})

print("== 5. 2x2 check")
sx = np.array([[0, 1], [1, 0]]) / 2; sy = np.array([[0, -1j], [1j, 0]]) / 2; sz = np.array([[1, 0], [0, -1]]) / 2


def op(o, i):
    out = np.array([[1]])
    for k in range(4):
        out = np.kron(out, o if k == i else np.eye(2))
    return out


def B4(i, j):
    return sum(op(o, i) @ op(o, j) for o in (sx, sy, sz)).real


edges, diags = [(0, 1), (0, 2), (1, 3), (2, 3)], [(0, 3), (1, 2)]
for g in (0, 0.5, 0.55, 1):
    ev = np.linalg.eigvalsh(sum(B4(*e) for e in edges) + g * sum(B4(*d) for d in diags))
    an = sorted(x for u, v in itertools.product((0, 1), repeat=2) for s in range(abs(u - v), u + v + 1)
                for x in [(s * (s + 1) + (g - 1) * (u * (u + 1) + v * (v + 1)) - 3 * g) / 2] * (2 * s + 1))
    print("2x2 g=%.2f max|ED - formula| = %.1e" % (g, np.abs(ev - an).max()))
H0 = sum(B4(*e) for e in edges)
Hd = H0 + B4(0, 1)
print("duplicated (0,1): E0 = %.8f, Tr H^2 %.0f -> %.0f, Tr H = %.0f"
      % (np.linalg.eigvalsh(Hd)[0], np.trace(H0 @ H0), np.trace(Hd @ Hd), np.trace(Hd)))
print("total time %.0f s" % (time.time() - T0))
