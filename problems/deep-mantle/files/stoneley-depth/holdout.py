"""Quantify how moving the upper layer changes a prediction test.
The parameter is fitted to training modes only. The uncertainty experiment
refits at every perturbation with fixed denominators. dainuofei, CC BY 4.0.
"""

import csv
from fractions import Fraction as F
from itertools import pairwise
from types import SimpleNamespace

import figures
import numpy as np
import response
import reweight

NAMES = figures.NAMES
ALL = tuple(range(5))
UNIT = np.ones(5)
POWER = np.array([1, 2, 2, 2, 2])


def experiment(q, maps):
    def get(name, v):
        return v[(q.s == 2) & (q.names == name)]

    def shell(d, u):
        return np.stack([figures.integrated(q, name, d, u)[:5] for name in NAMES])

    return SimpleNamespace(
        c=np.stack([get(k, q.c) for k in NAMES]),
        e=np.stack([get(k, q.err) for k in NAMES]),
        H=np.stack([get(k, q.H) for k in NAMES]),
        # Fig. S4 c,h,m, S5 c and Fig. 2h. Never use a plotted observation as data.
        a=np.stack([maps[k][1, :5] for k in NAMES]),
        shell=shell,
    )


def fit(g, ll, d, u, sel=ALL, low=-2, metric=UNIT, change=0):
    """Relative to SP12RTS default R=0.3. Fit R_LL on (d,u) twice.
    The candidate in (0,d) has R=low. Outside LL the default is unchanged.
    """
    ids = np.asarray(sel)
    train = ids < 3
    test = ~train
    c, e = g.c[ids], g.e[ids]
    base = (g.a + change)[ids]
    measure = np.broadcast_to(metric, g.c.shape)[ids]
    W = measure / np.sum(c**2 * measure, axis=1, keepdims=True)
    x = g.shell(d, u)[ids] * ll[: c.shape[1]]
    lower = g.shell(0, d)[ids] * ll[: c.shape[1]] * (low - 0.3)
    P = W[train] * x[train] / np.sum(W[train] * x[train] ** 2)

    def refit(data):
        p = []
        coeff = []
        for z in (np.zeros_like(lower), lower):
            b = np.sum(P * (data - base - z)[train])
            p.append(base + z + x * b)
            coeff.append(0.3 + b)
        indiv = np.sum(W * (np.array(p) - data) ** 2, axis=-1)
        held = indiv[:, test].mean(1)
        return SimpleNamespace(
            p=np.array(p),
            R=np.array(coeff),
            indiv=indiv,
            train=indiv[:, train].mean(1),
            held=held,
            delta=held[1] - held[0],
        )

    result = refit(c)
    # Gradient with respect to c, including the refit on training data.
    G = (result.p[1] - result.p[0])[test] * W[test] * 2 / sum(test)
    grad = np.zeros_like(c)
    grad[test] = -G
    grad[train] = P * np.sum(G * x[test])
    span = np.sum(abs(grad) * e)
    t = abs(result.delta) / span
    corner = np.sign(grad) * e
    tie = refit(c - t * np.sign(result.delta) * corner)
    np.testing.assert_allclose(tie.delta, 0, atol=1e-12)
    for sign in (-1, 1):
        trial = refit(c + sign * corner)
        np.testing.assert_allclose(trial.delta, result.delta + sign * span, atol=1e-12)
    result.grad = grad
    result.span = span
    result.tie = t
    result.tieR = tie.R
    result.Rspan = np.sum(abs(P) * e[train])
    result.refit = refit
    result.maxres = np.max(abs((result.p - c) / e)[:, test], axis=(1, 2))
    return result


def contrast(g, label, ll, d=200, sel=ALL, verbose=False, **kw):
    fixed, lifted = [fit(g, ll, d, u, sel, **kw) for u in (391, d + 391)]
    if verbose:
        for u, r in zip([391, d + 391], (fixed, lifted), strict=True):
            print(
                "d,u",
                d,
                u,
                "R_LL(0.3,low), train, held, max residual/error",
                np.round(np.r_[r.R, r.train, r.held, r.maxres], 7),
            )
            print(
                " held per-mode changes",
                np.round(np.diff(r.indiv[:, -2:], axis=0)[0], 7),
                "R half-range",
                round(r.Rspan, 6),
            )
            print(
                " Δ, e-box radius, first tie at t, tie R",
                np.round(np.r_[r.delta, r.span, r.tie, r.tieR], 7),
            )
    ids = np.asarray(sel)
    err = g.e[ids]
    diff = lifted.delta - fixed.delta
    grad = lifted.grad - fixed.grad
    span = np.sum(abs(grad) * err)
    # A stress test only. The empirical reading errors do not bound unknown baselines.
    reader = np.where(ids == 4, 0.20, 0.04)[:, None]
    stress = np.sum(abs(grad) * (reader + 0.005 + 0.005))
    for sign in (-1, 1):
        perturbed = g.c[ids] + sign * err * np.sign(grad)
        value = lifted.refit(perturbed).delta - fixed.refit(perturbed).delta
        np.testing.assert_allclose(value, diff + sign * span, atol=1e-12)
    if label is not None:
        print(label, d, np.round([fixed.delta, lifted.delta, diff, span, stress], 7))
    return fixed, lifted, diff, span


def check_table3(q, g, ll, sr, table, base, label):
    """Table 3, H=0. Allow the fast surroundings in the bottom layer a common scale."""
    c, e = g.c[1], g.e[1]
    residuals, slopes = [], []
    for top, _, h, low, rll, rsr, _, _ in table:
        if np.isnan(h):
            h, low = 0, 0.3
        lower = figures.integrated(q, "2S16", 0, h)[0]
        upper = figures.integrated(q, "2S16", h, 2891 - top)[0]
        b = base - c + upper * ((rll - 0.3) * ll[:5] + (rsr - 0.3) * sr[:5])
        residuals.append(b + lower * (low - 0.3) * ll[:5])
        slopes.append(lower * sr[:5])
    b, m = np.array(residuals), np.array(slopes)
    target = table[:, 6]
    assert np.all(table[6:, 5] == 1)
    print("KDR17 Table 3", label, "no basal layer: computed P vs table")
    score = np.sum((abs(b[:6]) < e) / e, axis=1) / sum(1 / e)
    print(np.round(score, 5), target[:6])
    b, m = b[6:], m[6:]
    for w in (0.3, 1):
        err = b + (w - 0.3) * m
        score = np.sum((abs(err) < e) / e, axis=1) / sum(1 / e)
        matches = sum(np.round(score, 2) == target[6:])
        print("lower R_SR, N matching, P, Re(c22) residual/e", w, matches)
        print(np.round(score, 5), np.round(err[:, 3] / e[3], 5))
        if w == 1:
            assert matches == 8
            print(
                "min absolute distance to a hit boundary in µHz",
                round(np.min(abs(abs(err) - e)), 8),
            )

    # Exact breakpoints conditional on computed b and m. The inequalities
    # defining hits are strict, so test the breakpoints as separate readings.
    E = [F(str(float(v))) for v in e]
    den = sum(1 / v for v in E)
    hits = []
    cuts = {F(-4), F(4)}
    for br, mr in zip(b, m, strict=True):
        row = []
        for a, v, scale in zip(br, mr, E, strict=True):
            ends = sorted(F(3, 10) + (s * scale - F(float(a))) / F(float(v)) for s in (-1, 1))
            row.append(ends)
            cuts.update(w for w in ends if -4 < w < 4)
        hits.append(row)
    cuts = sorted(cuts)

    def matches_all(w):
        for row, p in zip(hits, target[6:], strict=True):
            hit = sum(1 / v for (l, r), v in zip(row, E, strict=True) if l < w < r)
            if abs(hit / den - F(str(float(p)))) >= F(1, 200):
                return False
        return True

    good = [(l, r) for l, r in pairwise(cuts) if matches_all((l + r) / 2)]
    assert not any(matches_all(w) for w in cuts)
    assert len(good) == 1 and good[0][0] < 1 < good[0][1]
    print("Common open R_SR interval for eight entries", np.round(list(map(float, good[0])), 8))


def run(q, root, models, coef, maps, table3, main_default, export=None):
    g = experiment(q, maps)
    ll, sr, _, mask, _, _ = figures.fields(coef)
    print("200 km bottom/upper integrated density kernel ratios. Rows", NAMES)
    print(
        np.round(
            np.column_stack([g.shell(0, 200)[:, 0] / g.shell(200, u)[:, 0] for u in (391, 591)]), 6
        )
    )
    check_table3(q, g, ll, sr, table3, g.a[1], "S5")
    check_table3(q, g, ll, sr, table3, main_default, "Fig2")
    print("Held-out degree two. label, d, Δfixed, Δlifted, gap, e-box radius on gap,")
    print("additional radius for map and file rounding stress")
    for d in [100, 191, 200]:
        a, b, gap, radius = contrast(g, "primary", ll, d, verbose=True)
        reweight.check(g, ll, d, gap)
        if d == 200:
            np.testing.assert_allclose(
                [a.delta, b.delta, radius], [-0.001990872, 0.003780689, 0.0019839], atol=2e-6
            )
            assert gap > radius and a.tie < 1 and b.tie < 1
    if export is not None:
        with (export / "holdout200.csv").open("x", newline="") as stream:
            w = csv.writer(stream)
            w.writerow(
                [
                    "mode",
                    "column",
                    "obs",
                    "error",
                    "map_base",
                    "fixed_default",
                    "fixed_lower",
                    "lifted_default",
                    "lifted_lower",
                    "grad_fixed",
                    "grad_lifted",
                ]
            )
            for i, name in enumerate(NAMES):
                for j, col in enumerate(["0", "Re1", "Im1", "Re2", "Im2"]):
                    w.writerow(
                        [
                            name,
                            col,
                            g.c[i, j],
                            g.e[i, j],
                            g.a[i, j],
                            *a.p[:, i, j],
                            *b.p[:, i, j],
                            a.grad[i, j],
                            b.grad[i, j],
                        ]
                    )
    sectors(q, models, coef, (a, b))
    depth_check(q, models, coef, maps, g)
    scores_and_components(q, maps, g, ll, (a, b))
    center = np.array([a.delta, b.delta, b.delta - a.delta])
    for j, name in enumerate(NAMES):
        contrast(g, "omit " + name, ll, sel=tuple(i for i in ALL if i != j))
    contrast(g, "power", ll, metric=POWER)
    for r in [-1, -4]:
        contrast(g, f"Rlow{r}", ll, low=r)
    for lim in [-0.05, -0.15, -0.25]:
        contrast(g, f"VS<{lim}%", figures.fields(coef, threshold=lim)[0])
    fine_ll, fine_sr, *_ = figures.fields(coef, step=1)
    contrast(g, "1deg", fine_ll)
    print("1 degree angular grid")
    check_table3(q, g, fine_ll, fine_sr, table3, g.a[1], "S5 fine")
    for shift in [-1, 0.5, 1]:
        fg, _, _, _ = contrast(g, f"CMB{shift:+}km", ll, change=shift * g.H * mask[:5])
        if shift == 1:
            z0 = np.r_[np.diff(a.indiv[:, 3:], axis=0)[0], a.delta]
            z1 = np.r_[np.diff(fg.indiv[:, 3:], axis=0)[0], fg.delta]
            print("Fixed-top zeros of Δ (mode 1, mode 2, mean), km", np.round(z0 / (z0 - z1), 7))
    bg, _ = response.backgrounds(q, root, models)
    indices = [list(q.names[:45:5]).index(name) for name in NAMES]
    for model in ("TX", "S20", "S40"):
        # Replace only the elastic background, keeping the same density and baseline crust.
        key = model if model == "TX" else model + "/rhoTX"
        change = (bg[key] - bg["SP12/rhoTX"]).reshape(9, 5)[indices]
        if model == "TX":
            t1, t2, gap, span = contrast(g, "30% TX velocity change", ll, change=0.3 * change)
            print(" R at mixture", np.round(np.r_[t1.R, t2.R], 5))
            print(" fixed-weight Q bounds", np.round([gap - span, gap + span], 8))
            step = (np.array([t1.delta, t2.delta, gap]) - center) / 0.3
            print(
                " Slopes in TX fraction and roots of Δfixed, Δlifted, Q",
                np.round(np.r_[step, -center / step], 8),
            )
            alt = (bg["TX/VP0.25"] - bg["SP12/rhoTX"]).reshape(9, 5)[indices]
            _, _, g25, _ = contrast(g, "30% TX using VP ratio 0.25", ll, change=0.3 * alt)
            print(" Ratio at Q=0 for this fraction", round(0.25 - g25 / (gap - g25) * 0.25, 8))
        a, b, _, _ = contrast(g, model + " velocities", ll, change=change)
        print(" unconstrained R in this stress", np.round(np.r_[a.R, b.R], 5))


def scores_and_components(q, maps, g, ll, original):
    """Change the retained observations, their weights, or just the test score."""
    fixed, lifted = original
    for name, result in [("fixed", fixed), ("lifted", lifted)]:
        ok = abs(result.p[:, 3:] - g.c[3:]) < g.e[3:]
        hit = ((ok / g.e[3:]).sum(2) / (1 / g.e[3:]).sum(1)).mean(1)
        print("Test hit scores on unchanged degree-2 fits", name, np.round(hit, 8))
    counts = [sum(q.names == k) for k in NAMES]
    assert counts == [14, 27, 5, 27, 14]

    def stack(fn, fill=0):
        return np.stack(
            [
                np.pad(fn(k), (0, 27 - n), constant_values=fill)
                for k, n in zip(NAMES, counts, strict=True)
            ]
        )

    whole = SimpleNamespace(
        c=stack(lambda k: q.c[q.names == k]),
        a=stack(lambda k: maps[k][1]),
        e=stack(lambda k: q.err[q.names == k], 1),
        shell=lambda d, u: stack(lambda k: figures.integrated(q, k, d, u)),
    )
    degrees = stack(lambda k: q.s[q.names == k])
    np.testing.assert_allclose(whole.a[:, :5], g.a, atol=0)
    power = np.full(27, 2)
    power[[0, 5, 14]] = 1
    for top, factor in [(2, 1), (2, power), (4, 1), (6, 1), (6, power)]:
        metric = factor * ((degrees > 0) & (degrees <= top))
        first, second, diff, span = contrast(whole, "up to s=" + str(top), ll, metric=metric)
        print(
            " count, m>0 weight, lifted changes by mode, Q +/- span",
            np.count_nonzero(metric),
            metric[0, 1],
            np.round(np.r_[np.diff(second.indiv[:, 3:], axis=0)[0], diff, span], 8),
        )
        if top == 2 and metric[0, 1] == 1:
            np.testing.assert_allclose(
                [first.delta, second.delta], [fixed.delta, lifted.delta], atol=1e-12
            )
        if top == 6:
            assert first.delta < second.delta < 0 and diff > span
    changes = []
    print("Deleting individual degree-2 entries (mode, index, deltas if same sign)")
    for i, j in np.ndindex(g.c.shape):
        keep = np.ones_like(g.c)
        keep[i, j] = 0
        a, b, diff, _ = contrast(g, None, ll, metric=keep)
        if a.delta * b.delta >= 0:
            changes.append((i, j))
            print(NAMES[i], j, np.round([a.delta, b.delta], 8))
        assert diff > 0
    assert changes == [(2, 0), (2, 3)]


def depth_check(q, models, coef, maps, g):
    """Replace the 2850 km template by the depth-dependent SP12RTS field."""
    db = figures.inputs.grid(np.arange(-89, 90, 2), np.arange(1, 360, 2))
    A = np.column_stack(
        [figures.inputs.basis(s, db.y, db.x) * np.array([1.0] + [0.5, -0.5] * s) for s in range(13)]
    )
    keep = (q.h > 0) & (q.h < 591)
    h = q.h[keep]
    y = A @ figures.inputs.spline(models["SP12RTS..ES"])(figures.R - 2891 + h).T
    w = A @ coef
    ref = np.stack([maps[k][3, :5] - maps[k][2, :5] for k in NAMES])
    Q = db.project(2)
    K = np.stack([q.kw[(q.s == 2) & (q.names == k), 2][:, keep] for k in NAMES])
    for label, vel, mask in [
        ("fixed", w[:, None], w[:, None] < -0.001),
        ("variable speed", y, w[:, None] < -0.001),
        ("variable both", y, y < -0.001),
    ]:
        weighted = K * (Q @ (vel * mask))

        def shell(lo, hi, weighted=weighted):
            return weighted @ ((h > lo) & (h < hi))

        err = np.linalg.norm(8 * shell(0, 391) - ref, axis=1) / np.linalg.norm(ref, axis=1)
        print(label, "degree-2 map difference relative error", np.round(err, 6))
        model = SimpleNamespace(c=g.c, a=g.a, e=g.e, shell=shell)
        fi, li, diff, _ = contrast(model, label, UNIT)
        print("fit parameters", np.round(np.r_[fi.R, li.R], 4))
        if label == "fixed":
            np.testing.assert_allclose(diff, 0.00577156, atol=1e-7)


def sectors(q, models, coef, solutions):
    """Conditional mean density, per sector. Project out the spherical mean at each depth.
    The additive change uses the same fixed 2850-km pattern as the map calibration.
    """
    db = figures.inputs.grid(np.arange(-89, 90, 2), np.arange(1, 360, 2))
    v = figures.synthesize(coef, db.y, db.x)
    ll = v < -0.001
    lon = (db.x + 180) % 360 - 180
    africa = (lon >= -80) & (lon < 100)
    raw = figures.inputs.spline(models["SP12RTS..ES"])(q.m.r * figures.R)
    raw[:, 0] = 0
    mass = q.m.w * q.m.r**2 * q.m.rho
    pulse = v * ll
    pulse -= db.w @ pulse

    def mean_velocity(lo, hi):
        w = mass * ((q.h > lo) & (q.h < hi))
        f = figures.synthesize((w @ raw) / w.sum(), db.y, db.x)
        return f - db.w @ f

    speed = [mean_velocity(0, 200), mean_velocity(200, 391), mean_velocity(200, 591)]
    print("SP12 sectors: area, mean raw 2850-km VS, 0–200 mean density [Rlow=.3,-2],")
    print("upper density [fixed then lifted, two fitted R each], all anomalies in %")
    for name, m in [("Africa", ll & africa), ("Pacific", ll & ~africa), ("union", ll)]:
        w = db.w * m
        area = w.sum()
        w /= area
        net = [w @ (0.3 * speed[0] + (r - 0.3) * pulse) for r in (0.3, -2)]
        for a, k in zip(solutions, speed[1:], strict=True):
            net.extend(w @ (0.3 * k + (r - 0.3) * pulse) for r in a.R)
        print(name, np.round(np.r_[area, 100 * (w @ v), np.array(net) * 100], 6))
