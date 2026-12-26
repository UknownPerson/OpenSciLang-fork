"""Edge-angle lower bound for convex polyhedra with length-weighted mean dihedral <= 120 deg.

Part A: interval certificate of the bound  S/V^(2/3) >= sigma0.
Part B: controls -- S, M, Lambda, D and the inequality chain on explicit polyhedra.
Part C (heuristic, not a proof): random search for convex polyhedra with D >= 0 and small S.

Usage: python dihedral_bound.py [A|B|C|all]      (C takes about 2-4 minutes)
"""
import sys
import numpy as np
from mpmath import iv, mp, mpf
from scipy.optimize import minimize_scalar, minimize
from scipy.spatial import HalfspaceIntersection, ConvexHull

ISO = (36 * np.pi) ** (1 / 3)


# ---------------------------------------------------------------- Part A
def bound_profile(c):
    """Parabolic-profile domes: S (1 + c^2/6) >= (36 pi)^(1/3) (1 + c pi/12)^(2/3)."""
    return ISO * (1 + c * np.pi / 12) ** (2 / 3) / (1 + c * c / 6)


def bound_tent(c):
    """Tent domes phi = c d: S sqrt(1 + c^2) >= (36 pi)^(1/3) (1 + c pi/8)^(2/3)."""
    return ISO * (1 + c * np.pi / 8) ** (2 / 3) / np.sqrt(1 + c * c)


def part_a():
    print("== Part A: certified lower bounds (V = 1) ==")
    print("isoperimetric (36 pi)^(1/3) =", repr(ISO))
    for name, f in [("tent", bound_tent), ("profile", bound_profile)]:
        r = minimize_scalar(lambda c: -f(c), bounds=(0, 3), method="bounded",
                            options={"xatol": 1e-12})
        print(f"{name:8s} float optimum c = {r.x:.9f}  bound = {-r.fun:.12f}")
    iv.dps = 40
    pi = iv.pi
    iso = (36 * pi) ** (iv.mpf(1) / 3)
    third2 = iv.mpf(2) / 3
    # any c >= 0 gives a valid bound; use rational c near the optimum
    c = iv.mpf(1) / 2
    lo_profile = iso * (1 + c * pi / 12) ** third2 / (1 + c * c / 6)
    c2 = iv.mpf(1) / 4
    lo_tent = iso * (1 + c2 * pi / 8) ** third2 / iv.sqrt(1 + c2 * c2)
    print("interval, profile, c = 1/2 :", lo_profile)
    print("interval, tent,    c = 1/4 :", lo_tent)
    lo = float(mpf(lo_profile.a.a))
    print("certified (lower end of the c = 1/2 interval, rounded down): S/V^(2/3) > %.9f" % (lo - 1e-9))
    return lo


# ---------------------------------------------------------------- polyhedron tools
def polyhedron(normals, h):
    """Polyhedron {x : n_i . x <= h_i} (0 must be interior). Returns dict of measures."""
    normals = np.asarray(normals, float)
    nrm = np.linalg.norm(normals, axis=1)
    normals = normals / nrm[:, None]
    h = np.asarray(h, float) / nrm
    hs = HalfspaceIntersection(np.hstack([normals, -h[:, None]]), np.zeros(3))
    verts = hs.intersections
    hull = ConvexHull(verts)
    verts = verts[hull.vertices]
    scale = np.max(np.abs(verts))
    tol = 1e-9 * max(scale, 1.0)
    faces = {}
    for i, (n, hi) in enumerate(zip(normals, h)):
        idx = np.where(np.abs(verts @ n - hi) < tol)[0]
        if len(idx) < 3:
            continue
        P = verts[idx]
        cen = P.mean(axis=0)
        u = P[0] - cen
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        ang = np.arctan2((P - cen) @ w, (P - cen) @ u)
        order = idx[np.argsort(ang)]
        poly = verts[order]
        area = 0.5 * np.dot(np.sum(np.cross(poly, np.roll(poly, -1, axis=0)), axis=0), n)
        per = np.sum(np.linalg.norm(poly - np.roll(poly, -1, axis=0), axis=1))
        faces[i] = dict(n=n, h=hi, idx=set(order.tolist()), area=area, per=per, poly=poly)
    keys = list(faces)
    S = sum(f["area"] for f in faces.values())
    V = sum(f["h"] * f["area"] for f in faces.values()) / 3
    M = Lam = D = 0.0
    edges = []
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            fa, fb = faces[keys[a]], faces[keys[b]]
            common = sorted(fa["idx"] & fb["idx"])
            if len(common) < 2:
                continue
            P = verts[common]
            d = np.max(np.linalg.norm(P[:, None] - P[None], axis=2))
            theta = np.arccos(np.clip(np.dot(fa["n"], fb["n"]), -1, 1))  # exterior angle
            if d < tol:
                continue
            alpha = np.pi - theta
            edges.append((d, alpha))
            M += 0.5 * d * theta
            Lam += d
            D += d * (2 * np.pi / 3 - alpha)
    sum_a2p = sum(f["area"] ** 2 / f["per"] for f in faces.values())
    return dict(S=S, V=V, M=M, Lam=Lam, D=D, nf=len(faces), ne=len(edges), nv=len(verts),
                sum_a2p=sum_a2p, faces=faces, edges=edges)


def normalized(p):
    s = p["V"] ** (1 / 3)
    return dict(S=p["S"] / s ** 2, M=p["M"] / s, Lam=p["Lam"] / s, D=p["D"] / s,
                sum_a2p=p["sum_a2p"] / s ** 3)


def signs(m):
    out = []
    for s in m:
        out.append(np.array(s, float))
    return out


def all_signs(v):
    import itertools
    res = set()
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product([1, -1], repeat=3):
            res.add(tuple(sg[k] * v[perm[k]] for k in range(3)))
    return [np.array(r, float) for r in res]


def fibonacci(n):
    k = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * k / n)
    th = np.pi * (1 + 5 ** 0.5) * k
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)


def test_polyhedra():
    g = (1 + 5 ** 0.5) / 2
    out = []
    cube = all_signs((1, 0, 0))
    out.append(("cube", cube, [1] * len(cube), True))
    to = all_signs((1, 0, 0)) + all_signs((1, 1, 1))
    hto = [2 if np.count_nonzero(n) == 1 else 3 for n in to]
    out.append(("truncated octahedron", to, hto, True))
    rd = all_signs((1, 1, 0))
    out.append(("rhombic dodecahedron", rd, [1] * len(rd), True))
    hexn = [np.array([np.cos(k * np.pi / 3), np.sin(k * np.pi / 3), 0]) for k in range(6)]
    hexn += [np.array([0, 0, 1.0]), np.array([0, 0, -1.0])]
    out.append(("hexagonal prism (height = 2 x apothem)", hexn, [1] * 8, True))
    tri = [np.array([np.cos(k * 2 * np.pi / 3), np.sin(k * 2 * np.pi / 3), 0]) for k in range(3)]
    tri += [np.array([0, 0, 1.0]), np.array([0, 0, -1.0])]
    out.append(("triangular prism", tri, [1, 1, 1, 1, 1], True))
    dod = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            for v in [(0, s1, s2 * g), (s1, s2 * g, 0), (s2 * g, 0, s1)]:
                dod.append(np.array(v, float))
    out.append(("regular dodecahedron (does not tile)", dod, [1] * 12, False))
    for n in (32, 100, 400):
        fn = fibonacci(n)
        out.append((f"circumscribed polyhedron, {n} Fibonacci normals", fn, [1] * n, False))
    return out


def dome_volume_check(face, c, grid=400):
    """Numerically integrate the parabolic dome over one face; compare with c a^2/(3p)."""
    poly, n = face["poly"], face["n"]
    cen = poly.mean(axis=0)
    u = poly[0] - cen
    u /= np.linalg.norm(u)
    w = np.cross(n, u)
    P2 = np.stack([(poly - cen) @ u, (poly - cen) @ w], 1)
    a, p = face["area"], face["per"]
    lo, hi = P2.min(0), P2.max(0)
    xs = np.linspace(lo[0], hi[0], grid)
    ys = np.linspace(lo[1], hi[1], grid)
    X, Y = np.meshgrid(xs, ys)
    pts = np.stack([X.ravel(), Y.ravel()], 1)
    dmin = np.full(len(pts), np.inf)
    inside = np.ones(len(pts), bool)
    for k in range(len(P2)):
        A, B = P2[k], P2[(k + 1) % len(P2)]
        e = B - A
        nrm_in = np.array([-e[1], e[0]]) / np.linalg.norm(e)  # CCW polygon -> inward
        dist = (pts - A) @ nrm_in
        inside &= dist >= 0
        dmin = np.minimum(dmin, dist)
    t = np.clip(dmin, 0, a / p)
    G = t - p * t * t / (2 * a)  # G(s) = int_0^s (1 - p x / a) dx, capped at s = a/p
    cell = (xs[1] - xs[0]) * (ys[1] - ys[0])
    vol = c * np.sum(G[inside]) * cell
    return vol, c * a * a / (3 * p)


def part_b(sigma0):
    print("\n== Part B: controls (all values scaled to V = 1) ==")
    print(f"{'polyhedron':48s} {'f':>4s} {'S':>9s} {'M':>8s} {'Lambda':>8s} {'D':>9s}"
          f" {'S^2/3-M':>8s} {'sum a2/p - S^2/2L':>18s}")
    for name, nr, h, tiles in test_polyhedra():
        p = polyhedron(nr, h)
        m = normalized(p)
        chk1 = m["S"] ** 2 / 3 - m["M"]
        chk2 = m["sum_a2p"] - m["S"] ** 2 / (2 * m["Lam"])
        print(f"{name:48s} {p['nf']:4d} {m['S']:9.6f} {m['M']:8.4f} {m['Lam']:8.4f} {m['D']:9.4f}"
              f" {chk1:8.4f} {chk2:18.4f}")
        assert chk1 >= -1e-9 and chk2 >= -1e-9
        if m["D"] >= -1e-9:
            assert m["S"] >= sigma0, name
        # general single-cell inequality S(1+c^2/6) >= ISO (1 + c S^2/(6 Lambda))^(2/3)
        c = 0.5
        assert m["S"] * (1 + c * c / 6) >= ISO * (1 + c * m["S"] ** 2 / (6 * m["Lam"])) ** (2 / 3)
    print("Kelvin (truncated octahedron) exact: D = 0 since all 36 edges have length sqrt2 and")
    print("  24 edges at arccos(-1/sqrt3), 12 at arccos(-1/3): 24(2pi/3-a1)+12(2pi/3-a2) =",
          24 * (2 * np.pi / 3 - np.arccos(-1 / 3 ** 0.5)) + 12 * (2 * np.pi / 3 - np.arccos(-1 / 3)))
    p = polyhedron(test_polyhedra()[1][1], test_polyhedra()[1][2])
    for k in list(p["faces"])[:1] + list(p["faces"])[-1:]:
        vol, lb = dome_volume_check(p["faces"][k], 0.5)
        print(f"dome volume check on a face with {len(p['faces'][k]['poly'])} sides:"
              f" numeric {vol:.5f} >= bound {lb:.5f}")


# ---------------------------------------------------------------- Part D: flat A15 cells
def part_d():
    """Equal-volume flat Weaire-Phelan (A15) power diagram, cubic period 4.
    Sites 2a: (0,0,0),(2,2,2) with power weight w = 4*2^(1/3) - 5; 6c: weight 0.
    Power cell of s_i: |x-s_i|^2 - w_i <= |x-s_j|^2 - w_j for all periodic images s_j."""
    print("\n== Part D: per-cell D in the flat equal-volume A15 (Weaire-Phelan) foam ==")
    w = 4 * 2 ** (1 / 3) - 5
    sites = [((0, 0, 0), w), ((2, 2, 2), w), ((1, 0, 2), 0), ((3, 0, 2), 0), ((2, 1, 0), 0),
             ((2, 3, 0), 0), ((0, 2, 1), 0), ((0, 2, 3), 0)]
    imgs = []
    for s, wi in sites:
        for a in (-4, 0, 4):
            for b in (-4, 0, 4):
                for c in (-4, 0, 4):
                    imgs.append((np.array(s, float) + (a, b, c), wi))
    totS = totV = totD = 0.0
    for s, wi in sites:
        s = np.array(s, float)
        nr, hh = [], []
        for t, wj in imgs:
            d = t - s
            if np.dot(d, d) < 1e-12:
                continue
            # 2 d.y <= |d|^2 - wj + wi, with y = x - s
            nr.append(2 * d)
            hh.append(np.dot(d, d) - wj + wi)
        p = polyhedron(nr, hh)
        totS += p["S"]
        totV += p["V"]
        totD += p["D"]
        m = normalized(p)
        print(f"site {tuple(int(v) for v in s)}: faces {p['nf']:2d}, V = {p['V']:.12f},"
              f" S/V^(2/3) = {m['S']:.6f}, D/V^(1/3) = {m['D']:+.6f}")
    print(f"sum of V = {totV:.12f} (period volume 64); foam S = A/V^(2/3) = "
          f"{(totS / 8) / (totV / 8) ** (2 / 3):.12f}; sum of D over the period = {totD:+.2e}")


# ---------------------------------------------------------------- Part C (heuristic)
def objective(x, nf, pen=200.0):
    nr = x[: 3 * nf].reshape(nf, 3)
    h = np.exp(x[3 * nf:])
    try:
        p = polyhedron(nr, h)
    except Exception:
        return 1e3
    if p["V"] <= 1e-9 or p["nf"] < 4:
        return 1e3
    m = normalized(p)
    return m["S"] + pen * max(0.0, -m["D"]) ** 2


def part_c(seed=1):
    print("\n== Part C (heuristic search, NOT a proof): min S subject to D >= 0 ==")
    rng = np.random.default_rng(seed)
    best = (np.inf, None)
    dod = test_polyhedra()[5][1]
    starts = [(12, "dodecahedron + 3% noise", np.array(dod) / np.linalg.norm(dod[0]))]
    starts += [(nf, "Fibonacci + 15% noise", fibonacci(nf)) for nf in (13, 14)]
    for nf, label, base in starts:
        for trial in range(2):
            noise = 0.03 if nf == 12 else 0.15
            nr = base + noise * rng.standard_normal((nf, 3))
            x0 = np.concatenate([nr.ravel(), 0.02 * rng.standard_normal(nf)])
            r = minimize(objective, x0, args=(nf,), method="Powell",
                         options={"maxfev": 2500, "xtol": 1e-6, "ftol": 1e-10})
            nrm = r.x[: 3 * nf].reshape(nf, 3)
            p = polyhedron(nrm, np.exp(r.x[3 * nf:]))
            m = normalized(p)
            tag = ""
            if m["D"] >= 0 and m["S"] < best[0]:
                best = (m["S"], (nrm, np.exp(r.x[3 * nf:])))
                tag = " *"
            print(f"start {label}, f={nf:2d}, trial {trial}: faces {p['nf']:2d}, S = {m['S']:.6f},"
                  f" D = {m['D']:+.2e}{tag}")
    nrm, h = best[1]
    p = polyhedron(nrm, h)
    s = p["V"] ** (1 / 3)
    nr_u = nrm / np.linalg.norm(nrm, axis=1)[:, None]
    h_u = h / np.linalg.norm(nrm, axis=1)
    keep = sorted(p["faces"])
    hull = ConvexHull(HalfspaceIntersection(np.hstack([nr_u, -h_u[:, None]]), np.zeros(3)).intersections)
    print(f"best feasible: faces {p['nf']}, edges {p['ne']}, vertices {p['nv']},"
          f" S/V^(2/3) = {p['S'] / s ** 2:.9f}, D/V^(1/3) = {p['D'] / s:+.6f},"
          f" min dihedral {np.degrees(min(a for _, a in p['edges'])):.2f} deg,"
          f" max {np.degrees(max(a for _, a in p['edges'])):.2f} deg")
    print("  face sizes:", sorted(len(p["faces"][k]["poly"]) for k in keep))
    print(f"  cross-check with scipy ConvexHull: S/V^(2/3) = {hull.area / hull.volume ** (2 / 3):.9f}")
    import json
    with open("best_D_nonneg.json", "w") as fh:
        json.dump({"description": "convex polyhedron {x : n_i . x <= h_i}, unit normals, "
                   "scaled so that V = 1; found by heuristic search with D >= 0",
                   "normals": nr_u[keep].tolist(), "h": (h_u[keep] / s).tolist()}, fh, indent=1)
    print("  geometry written to best_D_nonneg.json")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    s0 = part_a() if what in ("A", "B", "all") else None
    if what in ("B", "all"):
        part_b(s0)
    if what in ("D", "all"):
        part_d()
    if what in ("C", "all"):
        part_c()
