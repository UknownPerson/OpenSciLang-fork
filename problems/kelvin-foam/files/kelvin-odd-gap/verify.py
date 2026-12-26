"""Antiperiodic CR lower comparison for Weaire--Phelan in a doubled x cell.

Original implementation by dainuofei (OpenAI Codex, GPT-6), CC BY 4.0.
Input is a separate, unmodified JSON data file by Mingyu Jeong, Project
Kelvin v3.1.0-paper3, research_v2/goal_b/goal_b_coercivity_cert.json.
https://github.com/rathmango/project-kelvin/tree/6cf9bf96f940d0af0a2868072ed8fb23b8de515f
See the accompanying note for hypotheses. No upstream code is executed.
Run: python3 verify.py goal_b_coercivity_cert.json  (Python 3.10+, NumPy, SciPy).
No files are written. The SHA-256 pin establishes identity only. This checks
the new pencil and transfer, NOT whether the input geometry encloses a foam.

local_data: Sec. 3.5 and App. B of Jeong's 2612.02396v2, including a check
against his local matrix hash. cap_check: new terminal-arc estimates.
topology and sector: explicitly lift to 16 chambers, decompose by three
reflections and half-translation, without the translated coordinate swap.
assemble and inertia_bound: rational augmented system and exact integer
residual test in the spirit of App. B.5. transfer: uniform scalar bounds.
All checks use exact arithmetic, apart from floating candidate generation
and approximate displays. For comparison of the published sign, mesh and
file conventions see Jeong, research_v2/goal_b/verify_goal_b_coercivity.py.
This script neither imports that program nor reuses its LDL factors.
"""

import hashlib
import itertools as it
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import prod
from pathlib import Path

import numpy as np
import scipy
import scipy.sparse as sp
import scipy.sparse.linalg as sla

if not __debug__:
    raise SystemExit("Run without -O, the checks use assert.")
N = 20
TIPS = (
    ((0, 0), (0, N - 1), (N - 1, N - 1)),
    ((N - 1, 0), (N - 1, N - 1), (0, N - 1)),
    ((N - 1, 0), (N - 1, N - 1)),
)
TRACE = ((None, "a", "12", "-b"), (None, "8", "24", "-2"), (None, None, "flat24", "flat12"))
ENDS = ((0, 1), (0, 2), (1, 3), (2, 3))
SHA = "1a70abe424ed1fc6c62d67a3ddcd033a5ab9e1552e4cf2f7859cec071e2584bc"


def load_data(path):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA, "Input hash mismatch"
    print("Input SHA-256", SHA)
    return json.loads(raw)


def side(edge):
    # Boundary side and segment number in the local square.
    (i, j), (k, l) = edge
    if i == k and i in (0, N):
        return (1 if i == 0 else 2), j
    if j == l and j in (0, N):
        return (0 if j == 0 else 3), i
    return None


def triangles(i, j):
    ul, ur = (i, j + 1), (i + 1, j + 1)
    ll, lr = (i, j), (i + 1, j)
    if (i, j) in ((0, N - 1), (N - 1, 0)):
        return (ul, ur, lr), (ul, lr, ll)
    return (ll, lr, ur), (ll, ur, ul)


def upper_power(a, exponent):
    """Dyadic upper bound for a**(exponent/25), a in (0,1)."""
    assert 0 < a < 1 and exponent > 0
    target = a**exponent
    bot, top = 0, 1 << 80
    while bot + 1 < top:
        t = (bot + top) // 2
        if t**25 * target.denominator >= target.numerator << 2000:
            top = t
        else:
            bot = t
    return F(top, 1 << 80)


def upper_log(x):
    """log(x) from twice the positive atanh series incl. geometric tail."""
    assert x >= 1

    def small(v):
        t = (v - 1) / (v + 1)
        return 2 * (sum(t**i / i for i in range(1, 73, 2)) + t**73 / (73 * (1 - t * t)))

    m = 0
    while x > 2:
        x /= 2
        m += 1
    bound = m * small(F(2)) + small(x)
    return F(1 + int(bound * (1 << 80)), 1 << 80)


def cap_check(d):
    # B1 Sec. 4.2 with cyclic traces retained and the strip mass
    # transferred with unit polar Jacobian (or extra factor 1.25).
    # No floating point powers.
    b, ell = F(".085"), F(".84")
    cg, cm = F(27, 7), F(27, 10)  # delta = 7/20
    rho = F(".58")
    assert 3 * rho**2 > 1
    assert F("1.03") * F(".007") < F(".008")
    assert (2 * F(".23")) ** 50 < 3**25 * F(".27") ** 50 * F(".97") ** 18
    assert (1 + F(".086")) ** 2 < F("1.25")
    assert F("1.016") ** 2 > 1 + F(".175") ** 2
    caps = [[tuple(map(F, c)) for c in group] for group in d["caps"]]
    unique = {}
    ratios = []
    for f, group in enumerate(caps):
        z = F("1.016") if f != 2 else F(1)
        bulk = F(".23") ** 2 * z if f != 2 else F(0)
        for a, old_eta, grad, mass in group:
            if (f, a) in unique:
                assert unique[f, a] == (old_eta, grad, mass)
                continue
            unique[f, a] = (old_eta, grad, mass)
            assert 0 < a < F(".007") and min(old_eta, grad, mass) > 0
            ann = b * b - a * a
            log = upper_log(b / a)

            def moments(p, a=a, log=log, ann=ann):
                I = upper_power(a, p) * F(25, p)
                return I, I * (log * b * b / ann + F(25, p) - F(1, 2))

            i1, l1 = moments(16)
            i2, l2 = moments(32)
            h, eta = F(".27") * rho, old_eta * rho
            g = F("1.03") * max(eta, cg * (h * l1 / ell + h * h * l2 / eta))
            m = F("1.03") * (h * i1 / ell + h * h * i2 / eta)
            g2 = F("1.25") * z * z * (g + bulk * cg * l2)
            m2 = cm * (STRIP * m + F("1.25") * bulk * i2) / ann
            assert g2 <= CAP_G * grad and m2 <= CAP_M * mass
            ratios.append((g2 / grad, m2 / mass))
    assert len(unique) == 8
    assert all(a < F(".582") and b < F(".582") for a, b in ratios)
    if STRIP == 1:
        assert all(b < F(".466") for _, b in ratios)
    print("Max cap ratio estimates", *[float(max(v)) for v in zip(*ratios)])
    return caps


def charges(f, i, j, lo, hi, caps, w, V, improved):
    """Test placement of all cap costs, including the reflected tips."""
    corners = TIPS[f]
    dist = list(map(F, lo))
    assert len(dist) == len(caps[f]) and min(dist) >= 0
    active = [k for k, x in enumerate(dist) if x <= F(".085")]
    assert len(active) <= 1
    grad = mass = F(0)
    if active:
        a, _, grad, mass = caps[f][active[0]]
    assert w == 1 - grad
    if (i, j) in corners:
        t = corners.index((i, j))
        assert active == [t] and F(hi[t]) < a and V == 0
        assert all(x > F(".17") for k, x in enumerate(dist) if k != t)
        mass = F(0)
    else:
        s = min(F(".14"), min(dist))
        assert s > 0 and V >= mass
        if f != 2:
            # V-mass >= .23**2 * s**(-.72).
            assert (V - mass) ** 25 * s**18 >= F(".23") ** 50
    if improved:
        return 1 - CAP_G * grad, V - (1 - CAP_M) * mass
    return w, V


def local_data(d, caps, improved):
    """Independently assemble the three rational patch stencils.

    Jeong v2, Sec. 3.5, App. B. Read geometry and cap charges, verify
    the local error absorption and the hash of the reconstructed stencils.
    """
    nodes = list(map(F, d["knots"]))
    assert len(nodes) == N + 1 and all(nodes[i] + nodes[N - i] == 1 for i in range(N + 1))
    arcs = {tuple(k): tuple(map(F, v)) for k, v in d["robin"]}
    seen = set()

    def boundary(f, e, i, j):
        sl = side(e)
        if sl is None:
            return F(0), F(0)
        a, t = sl
        name = TRACE[f][a]
        if not name or name == "8":
            return F(0), F(0)
        if name[0] == "-":
            name, t = name[1:], N - 1 - t
        if terminal(name, t):
            assert (i, j) in TIPS[f]
            return F(0), F(0)
        seen.add((name, t))
        q, _, s0, s1 = arcs[name, t]
        width = nodes[t + 1] - nodes[t]
        return max(-q, F(0)) * s1 * width, max(q, F(0)) * s0 * width

    assert [tuple(key) for key, _ in d["cells"]] == list(it.product(range(3), range(N), range(N)))
    assert all(x < y for x, y in it.pairwise(nodes))
    data = [[], [], []]
    moments = [[F(0), F(0), F(0)] for _ in data]
    aux = iter(d["local_bounds"])
    k = F(0)
    for (f, i, j), (_, lo, hi, metrics) in d["cells"]:
        for vs, (abc, ell, j0, j1) in zip(triangles(i, j), metrics, strict=True):
            w, V, ak, ck_over_ak, h2, ev, er = map(F, next(aux))
            old_w, old_V = w, V
            w, V = charges(f, i, j, lo, hi, caps, w, V, improved)
            ell, j0, j1 = map(F, (ell, j0, j1))
            a, b, c = map(F, abc)
            assert 0 < j0 <= j1 and min(w, a, c, ell, ev, er, ak) > 0 and V >= 0
            edges = [tuple(sorted(vs[:t] + vs[t + 1 :])) for t in range(3)]
            # area times the three CR gradients, up to overall sign.
            g = [
                (
                    nodes[vs[t - 1][1]] - nodes[vs[t - 2][1]],
                    nodes[vs[t - 2][0]] - nodes[vs[t - 1][0]],
                )
                for t in range(3)
            ]
            area = abs(g[0][0] * g[1][1] - g[1][0] * g[0][1]) / 2
            z = [(a * x + b * y, c * y) for x, y in g]
            assert h2 == max(x * x + y * y for x, y in z) / (a * c) ** 2
            stiff = [[w * ell * (x * u + y * v) / area for u, v in z] for x, y in z]
            m = area * j1 / 3
            neg = F(0)
            for t, e in enumerate(edges):
                minus, plus = boundary(f, e, i, j)
                neg += minus
                r = (1 + er) * minus
                stiff[t][t] += plus - r - m * V * (1 + ev)
                for u, v in it.product((t - 1, t - 2), repeat=2):
                    stiff[u][v] += (-r if u == v else r) / 3
            cr = F(1893, 10000)
            ck = cr**2 * j1 * h2 / ell
            tk = cr * (1 + cr) * h2 / (area * ell)
            assert (
                old_w - (1 + 1 / ev) * old_V * ck - (1 + 1 / er) * neg * tk == ak
                and ck / ak == ck_over_ak
            )
            remainder = w - (1 + 1 / ev) * V * ck - (1 + 1 / er) * neg * tk
            assert remainder >= ak > F(".3346")
            k = max(k, ck / remainder)
            mid, rad = (j1 + j0) / 2, (j1 - j0) / 2
            data[f].append((edges, stiff, m, area * mid / 3))
            for t, num in enumerate((j0, mid**2 / j0, rad**2 / j0)):
                moments[f][t] += area * num
    assert next(aux, None) is None and seen == set(arcs) and len(seen) == 128
    assert k <= F(d["k"]) <= F(25511, 10**8)
    raw = json.dumps(data, separators=(",", ":"), default=str).encode() + b"\n"
    digest = hashlib.sha256(raw).hexdigest()
    if not improved:
        assert digest == d["local_matrices_sha256"]
    print("Improved" if improved else "Reference", "stencil hash", digest)
    sets = [Counter(e for row in group for e in row[0]) for group in data]
    assert sets[0] == sets[1] == sets[2]
    assert all(v == (1 if side(e) else 2) for e, v in sets[0].items())
    inner = {e: i for i, e in enumerate(sorted(e for e in sets[0] if side(e) is None))}
    assert len(inner) == 1160
    print("Max interpolation defect", float(k), flush=True)
    return data, moments, inner


# Symbolic positions in 1/100 units modulo (400,200,200). Only incidence
# matters. They are not numerical approximations for computing area.
CENTERS = [
    (0, 0, 0),
    (100, 100, 100),
    (50, 0, 100),
    (150, 0, 100),
    (100, 50, 0),
    (100, 150, 0),
    (0, 100, 50),
    (0, 100, 150),
]
CENTERS += [(x + 200, y, z) for x, y, z in CENTERS]
SIGNS = list(it.product((1, -1), repeat=3))
GROUP = list(it.product(SIGNS, (0, 1)))


def move(p, g):
    s, h = g
    return ((s[0] * p[0] + 200 * h) % 400, s[1] * p[1] % 200, s[2] * p[2] % 200)


def base(p):
    return p[0] % 200, p[1], p[2]


def topology(d):
    # Lift each coordinate by the unique short x difference to corner 00.
    # Check separately against all signed permuted unwrapped prototypes.
    patches = {}
    for vertices, (f, pair) in d["patches"]:
        for shift in (0, 200):

            def lift(p, x=vertices[0][0] + shift):
                delta = (p[0] - x + 100) % 200 - 100
                assert abs(delta) < 100
                return (x + delta) % 400, p[1], p[2]

            key = tuple(map(lift, vertices))
            cells = tuple(sorted(CENTERS.index(lift(CENTERS[c])) for c in pair))
            assert key not in patches
            patches[key] = f, cells
    assert Counter(f for f, _ in patches.values()) == {0: 96, 1: 96, 2: 48}
    A, S, U, D = (0, 29, 62), (0, 0, 63), (39, 39, 39), (0, 50, 100)
    seeds = [
        (((62, 0, 29), S, U, A), ((0, 0, 0), (50, 0, 100))),
        (((50, 50, 50), D, U, A), ((50, 0, 100), (0, 100, 50))),
        (((0, 0, 100), D, S, A), ((-50, 0, 100), (50, 0, 100))),
    ]
    independent = {}
    for perm, g in it.product(it.permutations(range(3)), GROUP):
        step = 0 if perm in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else 100

        def image(p, step=step, perm=perm, g=g):
            return move(tuple(step + p[a] for a in perm), g)

        for f, (vertices, centers) in enumerate(seeds):
            key = tuple(map(image, vertices))
            val = f, tuple(sorted(CENTERS.index(image(p)) for p in centers))
            assert independent.setdefault(key, val) == val
    assert independent == patches
    ref = {
        (tuple(map(tuple, pts)), q): (tuple(map(tuple, edge)), rev)
        for (pts, q), (edge, rev) in d["oriented_links"]
    }
    incidence = defaultdict(list)
    links = {}
    for p, (f, pair) in patches.items():
        for q, (i, j) in enumerate(ENDS):
            name = TRACE[f][q] or ""
            rev = name.startswith("-")
            e = (p[j], p[i]) if rev else (p[i], p[j])
            assert ref[tuple(map(base, p)), q] == (tuple(map(base, e)), rev)
            incidence[e].append((pair, name.lstrip("-")))
            links[p, q] = e, rev
    fibers = {p: pair for p, (_, pair) in patches.items()}
    counts = Counter()
    for e, occ in incidence.items():
        assert e[::-1] not in incidence
        ids = tuple(sorted({c for pair, _ in occ for c in pair}))
        fibers[e] = ids
        pairs = sorted(pair for pair, _ in occ)
        if len(occ) == 2:
            assert pairs == [ids, ids] and len(ids) == 2
        else:
            assert len(ids) == 3 and pairs == list(it.combinations(ids, 2))
        counts[tuple(sorted(name for _, name in occ))] += 1
    assert counts == {
        ("", ""): 144,
        ("12", "12", "flat12"): 48,
        ("24", "24", "flat24"): 48,
        ("2", "a", "b"): 96,
        ("8", "8", "8"): 32,
    }
    permutations = {g: [CENTERS.index(move(c, g)) for c in CENTERS] for g in GROUP}
    actions = {(k, g): tuple(move(p, g) for p in k) for k in fibers for g in GROUP}
    for (k, g), target in actions.items():
        assert tuple(sorted(permutations[g][i] for i in fibers[k])) == fibers[target]
        if k in patches:
            assert patches[k][0] == patches[target][0]
            for q in range(4):
                e, r = links[k, q]
                assert (actions[e, g], r) == links[target, q]
    # The graph on chamber labels is connected (rank 15 before parity).
    connected = {0}
    for _ in range(15):
        for _, pair in patches.values():
            if connected.intersection(pair):
                connected.update(pair)
    assert len(connected) == 16
    return patches, links, fibers, permutations, actions


def terminal(name, segment):
    """In common orientation, the 12 side starts at a mid-arc cut."""
    return segment == N - 1 or (segment == 0 and name not in ("12", "flat12"))


def audit_complex(d, topo):
    """Check the whole lifted incidence complex, not just its totals."""
    patches, links, fibers = topo[:3]
    by_edge = defaultdict(list)
    for (k, q), (edge, rev) in links.items():
        by_edge[edge].append((k, q, rev))
    adjacent = defaultdict(list)
    vertices = defaultdict(list)
    for edge, occ in by_edge.items():
        if len(occ) == 2:
            a, b = [k for k, _, _ in occ]
            adjacent[a].append(b)
            adjacent[b].append(a)
        else:
            for v in edge:
                vertices[v].append(fibers[edge])
    assert Counter(map(len, vertices.values())) == {4: 92, 2: 40}
    for incident in vertices.values():
        ids = sorted({a for t in incident for a in t})
        if len(incident) == 4:
            assert len(ids) == 4 and sorted(incident) == list(it.combinations(ids, 3))
        else:
            assert len(ids) == 3 and incident[0] == incident[1]

    # Exactly the three traces of the same physical segment must be
    # treated together. Check both common orientation and the actual tip.
    regular = {tuple(k) for k, _ in d["robin"]}
    counts = Counter()
    for edge, occ in by_edge.items():
        if len(occ) == 2:
            continue
        for t in range(N):
            kinds = set()
            for patch, q, rev in occ:
                f = patches[patch][0]
                name = TRACE[f][q].lstrip("-")
                if name == "8":
                    kinds.add("axis")
                elif terminal(name, t):
                    kinds.add("terminal")
                    assert (name, t) not in regular
                    end = int(t == N - 1)
                    assert len(vertices[edge[end]]) == 4
                    pos = ENDS[q][end ^ rev]
                    assert patch[pos] == edge[end]
                    corner = (pos % 2 * (N - 1), pos // 2 * (N - 1))
                    assert corner in TIPS[f]
                else:
                    kinds.add("regular")
                    assert (name, t) in regular
            assert len(kinds) == 1
            counts[kinds.pop()] += 1
    assert counts == {"terminal": 336, "regular": 3504, "axis": 640}
    faces, degrees = Counter(), Counter()
    remaining = set(patches)
    while remaining:
        key = remaining.pop()
        group = {key}
        todo = [key]
        while todo:
            for other in adjacent[todo.pop()]:
                if other not in group:
                    group.add(other)
                    remaining.remove(other)
                    todo.append(other)
        assert all(patches[p] == patches[key] for p in group)
        f, pair = patches[key]
        faces[f, len(group)] += 1
        degrees.update(pair)
    assert faces == {(0, 2): 48, (1, 2): 48, (2, 4): 12}
    assert [degrees[i] for i in range(16)] == ([12, 12] + [14] * 6) * 2
    print("16 chambers, 108 faces, 92 fourfold vertices, 40 arc cuts")
    print("Triple segments: 336 terminal, 3504 regular, 640 axial")


def signed_orbits(ids, stabilizer, perms, chi):
    """Potential coordinates on a fiber, before quotient by constants."""
    covered = set()
    out = []
    for i in ids:
        if i in covered:
            continue
        targets = [(perms[g][i], chi[g]) for g in stabilizer]
        vec = dict(targets)
        assert not covered.intersection(vec)
        covered.update(vec)
        if all(vec[j] == sign for j, sign in targets):
            out.append(vec)
    assert covered == set(ids)
    # If chi is trivial on the stabilizer, remove the constant potential.
    if all(chi[g] == 1 for g in stabilizer):
        out.pop()
    return out


def sector(topo, sig, parity=-1):
    patches, _, fibers, perms, actions = topo
    chi = {g: parity ** g[1] * prod(t for t, z in zip(sig, g[0]) if z == -1) for g in GROUP}
    tests = signed_orbits(range(16), GROUP, perms, chi)
    for vec in tests:
        for g in GROUP:
            assert all(vec.get(perms[g][i], 0) == chi[g] * vec.get(i, 0) for i in range(16))
    reps = []
    coords = {}
    n = 0
    done = set()
    for key, ids in fibers.items():
        if key in done:
            continue
        orbit = {actions[key, g] for g in GROUP}
        stab = [g for g in GROUP if actions[key, g] == key]
        assert not orbit.intersection(done) and len(stab) * len(orbit) == len(GROUP)
        done.update(orbit)
        width = 1160 if key in patches else N
        if key in patches:
            reps.append((key, len(orbit)))
        columns = signed_orbits(ids, stab, perms, chi)
        for g in GROUP:
            target = actions[key, g]
            inv = {perms[g][i]: i for i in ids}
            for a, b in it.combinations(fibers[target], 2):
                row = []
                for j, col in enumerate(columns):
                    factor = chi[g] * (col.get(inv[a], 0) - col.get(inv[b], 0))
                    if factor:
                        row.append((n + j * width, factor))
                assert coords.setdefault((target, (a, b)), row) == row
        n += len(columns) * width
    assert done == set(fibers)
    # Independent character trace. For a fixed fiber its contribution
    # is the number of fixed incident chambers, minus the constant.
    tr = tr_volume = 0
    for g in GROUP:
        tr_volume += chi[g] * (sum(i == v for i, v in enumerate(perms[g])) - 1)
        for key, ids in fibers.items():
            other = actions[key, g]
            if other == key:
                tr += (
                    chi[g]
                    * (1160 if key in patches else N)
                    * (sum(perms[g][i] == i for i in ids) - 1)
                )
            for a, b in it.combinations(ids, 2):
                i, j = perms[g][a], perms[g][b]
                fac = chi[g] * (1 if i < j else -1)
                assert coords[other, tuple(sorted((i, j)))] == [
                    (v, fac * x) for v, x in coords[key, (a, b)]
                ]
    assert tr == n * len(GROUP) and tr_volume == len(tests) * len(GROUP)
    return n, tests, reps, coords


def assemble(local, topo, space, lam, P):
    rows, moments, inner = local
    patches, links = topo[:2]
    n, tests, reps, coord = space
    totals = [[F(0)] * 3 for _ in tests]
    A = defaultdict(F)
    # All patches of an orbit give the same quadratic and flux products:
    # the field and each chamber difference transform with the same signs.
    for patch, count in reps:
        f, pair = patches[patch]
        weights = [p.get(pair[0], 0) - p.get(pair[1], 0) for p in tests]
        for t, w in enumerate(weights):
            for c, y in enumerate(moments[f]):
                totals[t][c] += count * w * w * y

        def row(e, patch=patch, pair=pair):
            if e in inner:
                key, idx = patch, inner[e]
            else:
                q, idx = side(e)
                key, rev = links[patch, q]
                if rev:
                    idx = N - 1 - idx
            return [(i + idx, a) for i, a in coord[key, pair]]

        for labels, stiff, m, mflux in rows[f]:
            B = list(map(row, labels))
            for u, col in enumerate(B):
                for i, a in col:
                    for v, other in enumerate(B):
                        for j, b in other:
                            if j <= i:
                                z = stiff[u][v] - (lam * m if u == v else 0)
                                A[i, j] += (count * a * b) * z
                    for t, w in enumerate(weights):
                        if w:
                            A[n + t, i] += (count * a * w) * mflux
    for t, (area, _, _) in enumerate(totals):
        assert area > 0
        A[n + t, n + t] = -area / P
    Gamma = sum((b / a for a, b, c in totals), F(0))
    Dv = sum((c / a for a, b, c in totals), F(0))
    return dict(A), Gamma, Dv


def floating(A, n, shift):
    rr, cc = zip(*A)
    col = sp.csc_matrix(
        (np.fromiter(map(float, A.values()), dtype=float), (rr, cc)), shape=(n, n)
    )
    a = col + sp.tril(col, k=-1).T - shift * sp.eye(n, format="csc")
    lu = sla.splu(
        a.tocsc(),
        permc_spec="MMD_AT_PLUS_A",
        diag_pivot_thresh=0.0,
        options={"SymmetricMode": True, "Equil": False},
    )
    assert np.array_equal(lu.perm_r, lu.perm_c)
    return lu


def inertia_bound(A, n, r):
    """Exact one-sided inertia via a fresh witness. No stored factors."""
    lu = floating(A, n, 2.0**-24)
    lower = lu.L.tocsc()
    lower.sort_indices()
    perm = lu.perm_c.tolist()
    assert sorted(perm) == list(range(n))
    scale = 1 << 80

    def encode(v):
        x, y = float(v).as_integer_ratio()
        return (x * scale) // y

    D = list(map(encode, lu.U.diagonal()))
    assert len(D) == n and all(D)
    negative = sum(x < 0 for x in D)
    assert negative == r, (negative, r)
    # Integer upper triangle at scale 2^240. Floor error in a diagonal
    # only helps. For off-diagonals allow one unit on each affected row.
    rows = [{} for _ in range(n)]
    bounds = [0] * n
    for (u, v), x in A.items():
        assert 0 <= v <= u < n
        i, j = sorted((perm[u], perm[v]))
        z, rem = divmod(x.numerator << 240, x.denominator)
        assert j not in rows[i]
        rows[i][j] = z
        if rem and i != j:
            bounds[i] -= 1
            bounds[j] -= 1
    count = 0
    ind, ptr = lower.indices.tolist(), lower.indptr.tolist()
    values = list(map(encode, lower.data))
    assert len(ptr) == n + 1 and ptr[0] == 0 and ptr[-1] == len(values) == len(ind)
    for k, pivot in enumerate(D):
        start, end = ptr[k : k + 2]
        assert start < end and ind[start] == k and values[start] == scale
        assert ind[end - 1] < n and all(ind[i] < ind[i + 1] for i in range(start, end - 1))
        for i in range(start, end):
            row = rows[ind[i]]
            w = pivot * values[i]
            count += end - i
            for j in range(i, end):
                a = ind[j]
                row[a] = row.get(a, 0) - w * values[j]
    for i, row in enumerate(rows):
        bounds[i] += row.pop(i)
        for j, x in row.items():
            assert i < j
            bounds[i] -= abs(x)
            bounds[j] -= abs(x)
    margin = F(min(bounds), 1 << 240)
    assert margin > 0, ("No certificate from this proposal", float(margin))
    return negative, count, margin


def transfer(d):
    # Uniform rational envelope, Jeong v2 Prop. 3.6, with new P and tau.
    k, G, D = F(".00025511"), F("3.17"), F(".00255")
    eg, em, j = F(".000010624"), F(".001209"), F(".000002062")
    alpha, C = F(".38849"), F("180.269")
    x, y = F("1.781"), F(".0505")
    assert x * x >= G and y * y >= D
    # Check the direction of rounding of each imported comparison constant.
    for key, v in [("j", j), ("eps_grad", eg), ("eps_mass", em), ("C", C)]:
        assert 0 < F(d["bridge"][key]) <= v
    assert eg < alpha <= F(d["bridge"]["alpha"])
    tau = F(5)
    f = P * (1 + tau) * k * G
    loss = P * (1 + 1 / tau) * ((1 + j) * y + j * x) ** 2
    assert f < 1
    m = LAMBDA / (1 + LAMBDA * k / (1 - f)) - loss
    mu = ((1 - eg / alpha) * m - em - eg * C / alpha) / (1 + j)
    print("Transfer f, d, m, mu:", *[float(v) for v in (f, loss, m, mu)])
    assert mu > (F(".15548") if STRIP == 1 else F(".075"))
    bound = "0.15" if STRIP == 1 else "0.075"
    print(f"PASS: certified finite comparison. Conditional continuum bound Q >= {bound} M.")


P = 6
LAMBDA = F(".18")
STRIP, CAP_G, CAP_M = F(1), F(".60"), F(".48")


def traces(topo, values):
    """Count mismatches for patchwise constant, pair-oriented test data."""
    patches, links, fibers = topo[:3]
    by_edge = defaultdict(list)
    for (p, q), (edge, rev) in links.items():
        by_edge[edge].append((patches[p][1], values[p]))
    bad = Counter()
    for edge, rows in by_edge.items():
        a, b, *rest = fibers[edge]
        if not rest:
            if rows[0][1] != rows[1][1]:
                bad["seam"] += 1
        else:
            u = dict(rows)
            (c,) = rest
            if u[a, b] - u[a, c] + u[b, c] != 0:
                bad["triple"] += 1
    return bad


def controls(d, topo, local):
    """Two lifts of a synthetic field. No volume constraint in this test."""
    patches, _, _, perms, actions = topo
    p = [1 << i for i in range(8)]

    def potential(q):
        return {k: q[a] - q[b] for k, (_, (a, b)) in patches.items()}

    even = potential(p + p)
    odd = potential(p + [-v for v in p])
    flip = {k: v if k[0][0] < 200 else -v for k, v in even.items()}
    shift = ((1, 1, 1), 1)
    for field, sign in [(even, 1), (odd, -1), (flip, -1)]:
        for k, (_, (a, b)) in patches.items():
            s = 1 if perms[shift][a] < perms[shift][b] else -1
            assert field[actions[k, shift]] == s * sign * field[k]
    assert not traces(topo, even) and not traces(topo, odd)
    broken = traces(topo, flip)
    assert broken == {"triple": 44}
    print("Naive corner-based sign flip fails:", dict(broken))
    # Compare K, M and all midpoint fluxes without using orbit weights.
    squares = []
    for patch in local[0]:
        k = sum(sum(map(sum, Q)) for _, Q, m, I in patch)
        mass = 3 * sum(m for _, Q, m, I in patch)
        flux = 3 * sum(I for _, Q, m, I in patch)
        squares.append((k, mass, flux))

    def evaluate(n, items):
        k, m = F(0), F(0)
        flux = [F(0)] * n
        for f, (a, b), u in items:
            kk, mm, cc = squares[f]
            k += kk * u * u
            m += mm * u * u
            flux[a] += cc * u
            flux[b] -= cc * u
        return k, m, flux

    k, m, c = evaluate(8, ((f, (a, b), p[a] - p[b]) for _, (f, (a, b)) in d["patches"]))
    for field, sg in [(even, 1), (odd, -1)]:
        kk, mm, cc = evaluate(16, ((f, pair, field[key]) for key, (f, pair) in patches.items()))
        assert cc[8:] == [sg * v for v in cc[:8]] and any(cc)
        if sg == 1:
            assert (kk, mm, cc) == (2 * k, 2 * m, c + c)
    print("Even lift: K16=2K8, M16=2M8, flux16=(flux8,flux8) exactly.")
    even_spaces = [sector(topo, s, 1)[:2] for s in SIGNS]
    assert sum(n for n, _ in even_spaces) == d["dimension"] == 145120
    assert sum(len(t) for _, t in even_spaces) == d["volume_rank"] == 7
    print("Periodic control: 145120 DOFs, 7 independent volume rows.")


def negative_control(old, topo, sig):
    """Witness a negative direction of the unsharpened LOWER pencil.
    Inverse iteration proposes integer data. The sign is checked in Q.
    This is not a trial direction of the true continuous form.
    """
    space = sector(topo, sig)
    n, tests = space[:2]
    r = len(tests)
    A, _, _ = assemble(old, topo, space, 0, P)
    B, _, _ = assemble(old, topo, space, 1, P)
    mass_entries = {ij: A[ij] - val for ij, val in B.items() if A[ij] != val}
    ii, jj = zip(*mass_entries)
    mat = sp.csc_matrix(
        (np.array(list(map(float, mass_entries.values()))), (ii, jj)), shape=(n + r, n + r)
    )
    mass = mat + sp.tril(mat, k=-1).T
    lu = floating(A, n + r, 0)
    x = np.random.default_rng(107).standard_normal(n + r)
    for _ in range(10):
        x = lu.solve(mass @ x)
        x /= np.max(np.abs(x[:n]))
    u = [round(float(v) * (1 << 25)) for v in x[:n]]

    def quadratic(matrix):
        return sum(
            (a * ((1 if i == j else 2) * u[i] * u[j]) for (i, j), a in matrix.items() if i < n),
            F(0),
        )

    numerator = quadratic(A)
    for t in range(n, n + r):
        dot = sum(v * u[j] for (i, j), v in A.items() if i == t and j < n)
        numerator -= dot**2 / A[t, t]
    denom = quadratic(mass_entries)
    threshold = F("-.29") if sig == (1, 1, -1) else F("-.19")
    assert denom > 0 and numerator / denom < threshold
    print("Old lower pencil witness", label(sig), "Rayleigh", float(numerator / denom))


def label(sig):
    return "".join("+" if s > 0 else "-" for s in sig)


class MixedTest:
    """Cross-check one mixed character vector by direct, full-cell summation.

    Use integers on the edge space and rationals in all forms. No orbit
    multiplicities in finish(). This checks assembly, not the proof of SPD.
    """

    def __init__(self):
        from random import Random

        self.rng = Random(41402)
        self.expected = F(0)
        self.flux_tests = []
        self.field = {}

    def add(self, space, matrix):
        n, tests, _, coord = space
        x = [self.rng.randrange(-13, 14) for _ in range(n)]
        x.extend(self.rng.randrange(1, 14) for _ in tests)
        self.expected += sum(
            a * x[i] * x[j] * (1 if i == j else 2) for (i, j), a in matrix.items()
        )
        self.flux_tests.extend(zip(x[n:], tests))
        for (key, pair), cols in coord.items():
            width = 1160 if len(key) == 4 else N
            out = self.field.setdefault((key, pair), [0] * width)
            for base_index, sign in cols:
                for j in range(width):
                    out[j] += sign * x[base_index + j]

    def finish(self, topo, local):
        patches, links, fibers = topo[:3]
        data, moments, inner = local
        assert len(self.flux_tests) == 8
        for key, ids in fibers.items():
            if len(ids) == 3:
                a, b, c = ids
                fields = [self.field[key, p] for p in ((a, b), (b, c), (a, c))]
                assert all(x + y == z for x, y, z in zip(*fields))

        # Sum the integer outer products first. Each local stencil then
        # needs just one rational contraction for all patches of a type.
        actual, triangles_seen = F(0), 0
        for kind, cells in enumerate(data):
            terms, squared = [], 0
            for patch, (f, pair) in patches.items():
                if kind != f:
                    continue
                a, b = pair
                flux = [t * (p.get(a, 0) - p.get(b, 0)) for t, p in self.flux_tests]
                squared += sum(x * x for x in flux)
                values = dict(zip(inner, self.field[patch, pair]))
                for q, (start, end) in enumerate(ENDS):
                    left, right = (patch[start], patch[end])
                    edge, rev = links[patch, q]
                    assert ((right, left) if rev else (left, right)) == edge
                    boundary = self.field[edge, pair]
                    for j, val in enumerate(reversed(boundary) if rev else boundary):
                        nodes = (((j, 0), (j+1, 0)), ((0, j), (0, j+1)),
                                 ((N, j), (N, j+1)), ((j, N), (j+1, N)))
                        values[nodes[q]] = val
                assert len(values) == 1160 + 4 * N
                terms.append((values, sum(flux)))
            actual -= moments[kind][0] * squared / P
            for edges, stiff, m, im in cells:
                products = [[0] * 3 for _ in range(3)]
                linear = 0
                for values, w in terms:
                    triangles_seen += 1
                    t = [values[e] for e in edges]
                    linear += sum(t) * w
                    for i, a in enumerate(t):
                        for j, b in enumerate(t):
                            products[i][j] += a * b
                actual += 2 * im * linear
                for i in range(3):
                    actual -= LAMBDA * m * products[i][i]
                    actual += sum(stiff[i][j] * products[i][j] for j in range(3))
        assert triangles_seen == 192000 and actual == self.expected != 0
        print("Mixed test: 192000 triangles and 8 flux tests agree exactly with 8 blocks.")


def main(path):
    print("Python", sys.version.split()[0], "NumPy", np.__version__, "SciPy", scipy.__version__)
    print("P, lambda", P, LAMBDA)
    print("Strip factor, gradient and mass fractions:", STRIP, CAP_G, CAP_M)
    d = load_data(path)
    topo = topology(d)
    audit_complex(d, topo)
    caps = cap_check(d)
    old = local_data(d, caps, False)
    local = local_data(d, caps, True)
    controls(d, topo, local)
    for sig in [(1, 1, -1), (1, -1, 1)]:
        negative_control(old, topo, sig)
    mixed = MixedTest()
    total = rank = products = 0
    print("sx sy sz (joined), dimension, r, negative pivots, products, margin, Gamma, Dv")
    for sig in SIGNS:
        space = sector(topo, sig)
        n, tests = space[:2]
        r = len(tests)
        A, G, D = assemble(local, topo, space, LAMBDA, P)
        assert G <= F("3.17") and D <= F(".00255")
        mixed.add(space, A)
        neg, count, margin = inertia_bound(A, n + r, r)
        print(label(sig), n, r, neg, count, float(margin), float(G), float(D), flush=True)
        total += n
        rank += r
        products += count
    assert (total, rank) == (145120, 8)
    print("antiperiodic dofs, chamber rows, products", total, rank, products)
    mixed.finish(topo, local)
    transfer(d)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] == "--extra-mass":
        STRIP, CAP_G, CAP_M = F("1.25"), F(".582"), F(".582")
        LAMBDA = F(".10")
    elif len(sys.argv) != 2:
        raise SystemExit("Usage: python3 verify.py goal_b_coercivity_cert.json [--extra-mass]")
    main(sys.argv[1])
