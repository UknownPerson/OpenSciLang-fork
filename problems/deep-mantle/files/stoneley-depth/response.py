"""Degree-by-degree forward responses and deterministic error bounds.
dainuofei, CC BY 4.0. No covariance matrix is imputed.
"""

from types import SimpleNamespace

import inputs
import numpy as np
from modes import CMB, SEEDS, R, kernels, mesh, solve

DEPTHS = (0, 50, 91, 100, 150, 191, 200, 291, 391)


def assemble(root, db, obs, width=60):
    """Stack by s, then mode, then file column. Rows 0:45 cover structural degree two."""
    m = mesh(root, width, extra=R - np.r_[db.edges, 400, 670, 1000, 2000])
    sol = [solve(m, n) for n in SEEDS]
    names = []
    errors = []
    data = []
    degrees = []
    labels = []
    volume = []
    cmb = []
    projections = []
    for s in range(2, 11, 2):
        Q = db.project(s)
        cols = ["0"] + [part + str(i) for i in range(1, s + 1) for part in ("Re", "Im")]
        for o in sol:
            key = o.name
            if s not in obs[key]:
                continue
            c, e = obs[key][s]
            k, H = kernels(o, s)
            labels.extend([f"{key}:{s}:{j}" for j in cols])
            names.extend([key] * len(c))
            degrees.extend([s] * len(c))
            data.extend(c)
            errors.extend(e)
            volume.extend([k] * len(c))
            cmb.extend([H] * len(c))
            projections.extend(Q)
    assert len(data) == 220 and sum(s == 2 for s in degrees) == 45
    # The factors R and w are dr in km. The kernels already contain r².
    return SimpleNamespace(
        m=m,
        db=db,
        sol=sol,
        c=np.array(data),
        err=np.array(errors),
        s=np.array(degrees),
        names=np.array(names),
        labels=np.array(labels),
        H=np.array(cmb),
        kw=np.array(volume) * m.w * R,
        Q=np.array(projections),
        h=m.r * R - CMB,
    )


def regions(db, limit=-0.65, recenter=False):
    x = db.vs.copy()
    if recenter:
        x -= (x @ db.w)[:, None]
    # Longitude sectors, retaining minor disconnected patches.
    a = (db.x >= -80) & (db.x < 100)
    ll = x < limit / 100
    return {"Africa": ll & a, "Pacific": ll & ~a, "union": ll}


def signals(q, masks, fixed=False):
    """µHz for +1 percentage point in 0<h<d; zero mean per depth."""
    z = R - q.m.r * R
    index = np.searchsorted(q.db.edges, z)
    patterns = masks @ q.Q.T
    # Stack the contributions of the slabs intersecting the bottom 391 km.
    first = np.searchsorted(q.db.edges, R - CMB - max(DEPTHS))

    def shell(d):
        return (
            sum(
                patterns[-1 if fixed else j] * (q.kw[:, 2] @ ((q.h > 0) & (q.h < d) & (index == j)))
                for j in range(first, len(patterns))
            )
            / 100
        )

    return {d: shell(d) for d in DEPTHS}


def minimax(x, y):
    """min_a ||x-a*y||_infinity, with a>=0. Return the sharp two-row certificate."""
    # To attain radius t, intervals [(x_i-t)/y_i,(x_i+t)/y_i] (sorted)
    # must intersect. Each two-row determinant gives a lower bound.
    cross = np.abs(np.outer(x, y) - np.outer(y, x))
    den = np.abs(y[:, None]) + np.abs(y[None, :])
    bounds = np.divide(cross, den, out=np.zeros_like(cross), where=den > 0)
    ij = np.unravel_index(np.argmax(bounds), bounds.shape)
    active = y != 0
    if not np.any(active):
        raise ValueError("Zero comparator")
    t = max(bounds[ij], np.max(np.abs(x[~active]), initial=0.0))
    left, right = interval(x, y, t)
    if right < 0:
        return 0.0, np.max(abs(x)), ()
    a = max(0.0, 0.5 * (left + right))
    assert abs(np.max(abs(x - a * y)) - t) < 1.0e-9
    return a, t, ij


def interval(x, y, t):
    active = y != 0
    if np.any(abs(x[~active]) > t):
        return np.inf, -np.inf
    u, v = x[active] / y[active], t / abs(y[active])
    return max(0.0, np.max(u - v)), np.min(u + v)


def compare(q):
    db = q.db
    print("n, min/median/max error (µHz), first s=2 then all")
    for e in (q.err[:45], q.err):
        print(len(e), np.round([min(e), np.median(e), max(e)], 5))
    results = {}
    masks = regions(db)
    for name, mask in masks.items():
        print(
            "sector, area fraction, mean Vs (%), TX F10V1 net density without/with composition (%)"
        )
        slow = mask[-1]
        vs = db.vs[-1]

        def mean(v, slow=slow):
            return (db.w * slow) @ v / (db.w @ slow)

        # Richards TX2011 F10V1, LLM only, centred on the same-depth mean.
        light = 0.1 * vs
        heavy = light + 0.01 * masks["union"][-1]
        print(
            name,
            np.round(
                [
                    db.w @ slow,
                    100 * mean(vs),
                    100 * (mean(light) - db.w @ light),
                    100 * (mean(heavy) - db.w @ heavy),
                ],
                6,
            ),
        )
        b = signals(q, mask)
        results[name] = b
        print("d, peak/error (s2, higher s), N>1 (all, s2), active component")
        for d in DEPTHS[1:]:
            x = abs(b[d] / q.err)
            print(
                d,
                round(max(x[:45]), 6),
                round(max(x[45:]), 6),
                sum(x > 1),
                sum(x[:45] > 1),
                q.labels[x.argmax()],
            )
    np.testing.assert_allclose(
        np.stack(list(results["Africa"].values())) + np.stack(list(results["Pacific"].values())),
        np.stack(list(results["union"].values())),
        atol=1.0e-12,
    )
    print("191 vs 391 km: geometry, N, best amplitude a, peak/error D, binding rows, interval D<=1")
    intervals = []
    for name, mask, fixed in [
        ("fixed", masks["union"], True),
        ("sliced", masks["union"], False),
        ("-0.5%", regions(db, -0.50)["union"], False),
        ("-0.8%", regions(db, -0.80)["union"], False),
        ("centred", regions(db, recenter=True)["union"], False),
        ("Africa", masks["Africa"], False),
        ("Pacific", masks["Pacific"], False),
    ]:
        b = signals(q, mask, fixed)
        for size in (45, len(q.err)):
            x = (b[191] / q.err)[:size]
            y = (b[391] / q.err)[:size]
            a, t, ij = minimax(x, y)
            print(
                name,
                size,
                round(a, 6),
                round(t, 6),
                q.labels[list(ij)],
                np.round(interval(x, y, 1), 6),
            )
            if size == 220:
                intervals.append(interval(x, y, 1))
    print(
        "Intersection of intervals",
        max(lo for lo, hi in intervals),
        min(hi for lo, hi in intervals),
    )
    b = results["union"]
    x, y = b[191] / q.err, b[391] / q.err
    a, t, ij = minimax(x, y)
    np.testing.assert_allclose([a, t], [0.395990, 0.851281], atol=1.0e-5)
    print("Binding rows: label, b191, b391 [µHz], normalized residual")
    for j in ij:
        print(q.labels[j], b[191][j], b[391][j], x[j] - a * y[j])
    print(
        "D and summed squared discrepancy at a=.4",
        max(abs(x - 0.4 * y)),
        np.sum((x - 0.4 * y) ** 2),
    )
    # Equal integrated excess before removing degree zero.
    idx = np.searchsorted(db.edges, R - q.m.r * R)
    mass = q.m.rho * q.m.r**2 * q.m.w * (masks["union"] @ db.w)[idx]
    same = mass[(q.h > 0) & (q.h < 191)].sum() / mass[(q.h > 0) & (q.h < 391)].sum()
    print("Equal excess before centring, a and D", same, max(abs(x - same * y)))
    # If two rows share (s,t), their CMB coefficients multiply a single unknown.
    # Find an attainable lower bound for the distance from a pure relief signal.
    rise = q.H * (q.Q @ masks["union"][-1])
    a, t, ij = minimax(x, -rise / q.err)
    i, j = sorted(ij, reverse=True)
    assert q.labels[i].split(":", 1)[1] == q.labels[j].split(":", 1)[1]
    beta = q.H[i] / q.H[j]
    scale = q.err[i] + abs(beta) * q.err[j]

    def contrast(v):
        return v[i] - beta * v[j]

    np.testing.assert_allclose(abs(contrast(b[191])) / scale, t, atol=1e-10)
    print("CMB cancellation: i,j,beta, observed ± scale, b100, b191, D, equivalent depression (km)")
    print(
        q.labels[i],
        q.labels[j],
        np.round([beta, contrast(q.c), scale, contrast(b[100]), contrast(b[191]), t, a], 7),
    )
    _, mask_dist = joint_relief(q, x, y, rise, False)
    _, free_dist = joint_relief(q, x, y, rise, True)
    assert 0 < free_dist < mask_dist < 0.85129
    # A different parameter convention: fix the anomaly *inside* the mask relative to
    # the shell mean and compensate uniformly outside. This realizes the original toy.
    mask = masks["union"]
    area = mask @ db.w
    net = signals(q, mask / (1 - area)[:, None])
    print(
        "Toy with exterior compensation: bottom d, uniform comparison %, D, D if e reduced by .005"
    )
    for d in (100, 191):
        for uniform in (-0.20, 0, 0.12, 0.14, 0.60):
            delta = 0.8 * net[d] - (0.20 + uniform) * net[391]
            print(
                d,
                uniform,
                round(max(abs(delta / q.err)), 6),
                round(max(abs(delta / (q.err - 0.005))), 6),
            )
    return b


def joint_relief(q, x, y, rise, free):
    """Fit the broader layer together with either a common or a free CMB map.

    For a fixed amplitude, eliminate each unknown relief by pairwise intersection
    of the allowed intervals. Remaining constraints are scalar in amplitude.
    """
    label = "free" if free else "mask"
    groups = np.array([s.split(":", 1)[1] for s in q.labels]) if free else np.zeros(len(x))
    h = (q.H if free else rise) / q.err
    assert np.all(h != 0)
    i, j = np.triu_indices(len(x), 1)
    same = groups[i] == groups[j]
    i, j = i[same], j[same]

    def eliminate(r):
        return (h[j] * r[i] - h[i] * r[j]) / (abs(h[i]) + abs(h[j]))

    u, v = eliminate(x), eliminate(y)
    lo, hi = 0.0, max(abs(u))
    for _ in range(60):
        mid = (lo + hi) / 2
        left, right = interval(u, v, mid)
        if left > right:
            lo = mid
        else:
            hi = mid
    left, right = interval(u, v, hi)
    assert 0 < left <= right
    a = (left + right) / 2
    # Independent lower bound on D by two original pairs, attained numerically.
    use = np.flatnonzero(v)
    p = use[np.argmax((u[use] / v[use]) - hi / abs(v[use]))]
    r = use[np.argmin((u[use] / v[use]) + hi / abs(v[use]))]
    bound = abs(u[p] * v[r] - u[r] * v[p]) / (abs(v[p]) + abs(v[r]))
    # Exhibit one common height per group. The minimum-norm point of each
    # admissible interval keeps unused coefficients at zero where possible.
    coeff = np.zeros_like(x)
    for key in np.unique(groups):
        ids = groups == key
        center = (x[ids] - a * y[ids]) / h[ids]
        radius = (hi + 1e-12) / abs(h[ids])
        l, t = max(center - radius), min(center + radius)
        assert l <= t
        coeff[ids] = np.clip(0.0, l, t)
    residual = max(abs(x - a * y - coeff * h))
    np.testing.assert_allclose([hi, residual], bound, atol=1e-9, rtol=0)
    print(
        "Joint replacement (391 km and relief): type, a, D, coefficient range [km]",
        label,
        np.round([a, hi, min(coeff), max(coeff)], 8),
    )
    for k in [p, r]:
        print(" binding pair", *q.labels[[i[k], j[k]]], u[k], v[k])
    if free:
        # One real map. Bound its height uniformly using the addition theorem.
        total = 0.0
        for s in np.unique(q.s):
            _, ids = np.unique(groups[q.s == s], return_index=True)
            vals = coeff[q.s == s][ids]
            assert len(ids) == 2 * s + 1
            weights = np.where(np.char.endswith(groups[q.s == s][ids], ":0"), 1.0, 2.0)
            norm = np.sqrt((vals**2) @ weights)
            total += np.sqrt((2 * s + 1) / (4 * np.pi)) * norm
        print("Uniform upper bound on absolute height [km]", round(total, 7))
    return a, hi


def backgrounds(q, root, models):
    db, m = q.db, q.m
    z = R - m.r * R
    mantle = (q.h > 0) & (z > 24.4)
    idx = np.searchsorted(db.edges, z)
    vtx = (db.vs @ db.project(2).T)[idx] * mantle[:, None]

    def vs(key):
        return inputs.spline(inputs.complex_coeff(models[key], 2))(m.r * R) * mantle[:, None]

    # First coefficient of each s=2 block has the same radial kernels as the other four.
    kp, ks, kr = q.kw[:45:5].transpose(1, 0, 2)
    # TX2011 F10V1 R_rho from Table S3, extended with 0.15 above 400 km.
    sc = np.array([0.15, 0.2, 0.2, 0.0, 0.4, 0.1])[np.searchsorted([400, 670, 1000, 2000, 2700], z)]

    def base(v, vp=None, vden=None):
        p = 0.5 * v if vp is None else vp
        density = (v if vden is None else vden) * sc[:, None]
        return (kp @ p + ks @ v + kr @ density).ravel()

    s20, s40 = vs("S20RTS"), vs("S40RTS")
    bg = {
        "TX": base(vtx),
        "S20": base(s20),
        "S40": base(s40),
        "SP12": base(vs("SP12RTS..ES"), vs("SP12RTS..EP")),
        "TX/S40shallow": base(np.where((z >= 400)[:, None], vtx, s40)),
        "TX/VP0.25": base(vtx, vtx * 0.25),
        "S20/rhoTX": base(s20, vden=vtx),
        "SP12/rhoTX": base(vs("SP12RTS..ES"), vs("SP12RTS..EP"), vden=vtx),
        "S40/rhoTX": base(s40, vden=vtx),
    }
    Hcr = np.array([[kernels(o, hr=r)[1] for r in (R, 6368.0, 6356.0, 6346.6)] for o in q.sol])
    return bg, (Hcr @ inputs.crust(root)).ravel()


def scores(q, root, models, b):
    bg, cr = backgrounds(q, root, models)
    obs = q.c[:45].reshape(9, 5)
    err = q.err[:45].reshape(9, 5)

    def loss(p, metric):
        delta = p.reshape(9, 5) - obs
        return np.sum(metric * delta**2, axis=1) / np.sum(metric * obs**2, axis=1)

    def pair(p0, p1, metric):
        # Exact range over the error box, keeping the observed power denominators fixed.
        dm = (p1 - p0).reshape(9, 5)
        span = 2 * np.sum(metric * abs(dm) * err, axis=1) / np.sum(metric * obs**2, axis=1)
        diff = loss(p1, metric) - loss(p0, metric)
        return np.array([diff, diff - span, diff + span])[:, -2:].mean(1)

    def evaluate(label, p0, b, metric):
        pred = np.stack([p0 + b[d][:45] for d in DEPTHS])
        v = np.stack([loss(p, metric) for p in pred])
        train = v[:, :7].mean(1)
        choice = DEPTHS[np.argmin(train)]
        held = v[:, 7:].mean(1)
        i = DEPTHS.index(191)
        print(
            label,
            "choice",
            choice,
            "test(0,100,191,391,selected)",
            np.round(held[[0, 3, i, -1, np.argmin(train)]], 6),
            "191-0",
            np.round(pair(p0, pred[i], metric), 6),
            "191-broad",
            np.round(pair(p0 + 0.4 * b[391][:45], pred[i], metric), 6),
        )
        return train, held

    h = q.H[:45] * (q.Q[:45] @ regions(q.db)["union"][-1])
    print("Degree 2 test pair: 2S25, 3S26. Positive differences favour the comparator.")
    primary = []
    for name, p in bg.items():
        if name == "SP12/rhoTX":
            continue
        train, test = evaluate(name, p, b, 1.0)
        if name not in ("TX", "S20", "S40", "SP12"):
            continue
        primary.append([*train, *test])
        print(" train", np.round(train, 9), "test", np.round(test, 6))
        d191 = p + b[191][:45]
        print(
            "  individual change",
            np.round((loss(d191, 1.0) - loss(p, 1.0))[-2:], 6),
            "baseline/191 hits in 45",
            *(sum(abs(x - q.c[:45]) < q.err[:45]) for x in (p, d191)),
            "max/err",
            round(max(abs((d191 - q.c[:45]) / q.err[:45])), 4),
        )
        for shift in [-1, 1]:
            evaluate(name + f" CMB{shift:+}km", p + shift * h, b, 1.0)
        evaluate(name + " crust", p + cr, b, 1.0)
        evaluate(name + " power", p, b, [1, 2, 2, 2, 2])
        for th in [-0.5, -0.8]:
            evaluate(name + f" {th}%", p, signals(q, regions(q.db, th)["union"]), 1.0)
    return np.array(primary)
