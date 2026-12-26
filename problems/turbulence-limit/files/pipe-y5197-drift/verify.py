"""Optional numerical cross-checks. dainuofei, CC BY 4.0. Needs NumPy and SciPy."""
from contextlib import redirect_stdout
import io
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning

import pipe
import friction


def lp(bands, x, groups, prediction=None):
    # Independent formulation. Variables: admissible heights z_i, slope and K.
    # Constrain adjacent differences only, using the same z_i on both sides.
    re = pipe.RE
    bounds = list(bands)
    k_bound = (0, None)
    if prediction is not None:
        target, K, sign_target, transformed = prediction
        re = np.r_[re, target]
        x = np.r_[x, transformed]
        groups = (groups[0] + (len(bounds),), groups[1])
        bounds.append((None, None))
        k_bound = (K, K)
    n = len(bounds)
    cost = np.zeros(n+2)
    if prediction is not None:
        cost[n-1] = sign_target
    else:
        cost[n+1] = 1
    rows = []
    for group in groups:
        for i, j in zip(group, group[1:]):
            for sign in [-1, 1]:
                row = np.zeros(n+2)
                row[i], row[j] = -sign, sign
                row[n] = -sign*(x[j]-x[i])
                row[n+1] = -np.log2(re[j]/re[i])
                rows.append(row)
    with warnings.catch_warnings():
        # SciPy forwards this native HiGHS option after warning about its name.
        warnings.filterwarnings("ignore", r"Unrecognized options detected.*threads",
                                category=OptimizeWarning)
        sol = linprog(cost, A_ub=rows, b_ub=np.zeros(len(rows)),
                      bounds=[*bounds, (0, None), k_bound], method="highs",
                      options={"threads": 1, "primal_feasibility_tolerance": 1e-9,
                               "dual_feasibility_tolerance": 1e-9})
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.fun if prediction is None else sol.x[n-1]


def check_peaks(profiles):
    # Stress test the set inclusion, not a Monte Carlo model of sampling noise.
    rng = np.random.default_rng(62026)
    n = 1000
    switched = 0
    for q in (.5, 1., 2.):
        for y, p, s in profiles:
            lo, hi = pipe.interval((y, p, s), q, "free")
            batch = p + q*s*rng.uniform(-1, 1, (n, len(p)))
            winner = batch.argmax(axis=1)
            switched += np.count_nonzero(winner != p.argmax())
            assert (winner > 0).all() and (winner < len(y)-1).all()
            idx = winner[:, None] + [-1, 0, 1]
            # Solve unshifted Vandermonde systems directly, even after reselection.
            Y = y[idx]
            M = np.stack([Y**2, Y, np.ones_like(Y)], axis=-1)
            values = np.take_along_axis(batch, idx, axis=1)
            a, b, c = np.linalg.solve(M, values[..., None])[..., 0].T
            result = c - b*b/(4*a)
            assert (a < 0).all() and result.min() >= lo-1e-10 and result.max() <= hi+1e-10
    assert switched > 0
    print(f"{3*n*len(profiles)} perturbed profiles within bounds, {switched} switched winners")
    # Uneven spacing. A flat triple is allowed and a tied right neighbor at the
    # upper center gives 2 + (2*x-x*x)/3, x=y-8, for a left drop of 1.
    y = np.array([7., 8., 10.])
    L, U = np.ones(3), np.full(3, 2.)
    np.testing.assert_allclose(pipe.vertex_branch(y, L, U, 1), [1., 7/3], atol=1e-13, rtol=0)


def coupled_lp(bands, law, eta, mode, target=None, sign=1):
    """Use one offset at each end of each u_tau segment; constrain neighbors only."""
    eta = np.broadcast_to(eta, pipe.RE.shape)
    groups = [list(range(1, 6)), list(range(7, 10))]
    # b at each of the 16 endpoints, b at target, beta, K, common slack.
    bstar, beta, drift, slack, n = 16, 17, 18, 19, 20
    eye = np.eye(n)
    rows, rhs = [], []
    count = 0
    for group_index, group in enumerate(groups):
        locations = []
        for i in group:
            # Early endpoint supplies the upper constraint and late the lower.
            for direction, index in [(1, 1), (-1, 0)]:
                f = 1 - direction*eta[i]
                r = pipe.RE[i]*f
                row = direction*(eye[count] + law(r)*eye[beta]) - eye[slack]
                rows.append(row)
                rhs.append(direction*bands[i, index]/f**2)
                locations.append((np.log(r)/np.log(2), count))
                count += 1
        if target is not None and group_index == 0:
            locations.append((np.log(target)/np.log(2), bstar))
        for (ta, a), (tb, b) in zip(locations, locations[1:]):
            assert tb >= ta
            for s in (-1, 1):
                rows.append(s*(eye[b]-eye[a]) - (tb-ta)*eye[drift])
                rhs.append(0.)
    assert count == 16
    bounds = [(None, None)]*17 + [(0, None), (0, .1), (0, 0)]
    if mode == "drift":
        obj = eye[drift]
    elif mode == "slack":
        bounds[drift] = (0, 0)
        bounds[slack] = (None, None)
        obj = eye[slack]
    else:
        assert mode == "target"
        obj = sign * (eye[bstar] + law(target)*eye[beta])
        bounds[drift] = (.01, .01)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", r"Unrecognized options detected.*threads",
                                category=OptimizeWarning)
        res = linprog(obj, A_ub=rows, b_ub=rhs, bounds=bounds, method="highs",
                      options={"threads": 1, "primal_feasibility_tolerance": 1e-10,
                               "dual_feasibility_tolerance": 1e-10})
    if not res.success:
        raise ArithmeticError(res.message)
    return res.fun*sign


def check_coupled(profiles):
    from scipy.optimize import brentq
    one, two = [pipe.ranges(profiles, q) for q in (1, 2)]
    log, power = pipe.LAWS.values()
    diffs = []
    for eta in (0., .0001, .00025, .0005, .001, .002, .005, .01, np.eye(10)[7]*.001):
        for law in (log, power):
            pred = friction.min_drift(friction.endpoints(one, law, eta))
            diffs.append(abs(pred - coupled_lp(one, law, eta, "drift")))
            for target in (20000., 24000.):
                pred = friction.forecast(friction.endpoints(two, law, eta), law, .01, target)
                for value, sign in zip(pred, (1, -1)):
                    diffs.append(abs(value-coupled_lp(two, law, eta, "target", target, sign)))
    print(f"{len(diffs)} coupled LP checks, maximum absolute difference {max(diffs):.3g}")
    assert max(diffs) < 1e-8
    test = lambda h: coupled_lp(one, log, h, "slack")
    critical = [brentq(test, 0., .01, xtol=1e-13)]
    for r in (20000., 24000.):
        def gap(h):
            return (coupled_lp(two, log, h, "target", r, 1)
                    - coupled_lp(two, power, h, "target", r, -1))
        critical.append(brentq(gap, 0., .01, xtol=1e-13))
    print("coupled LP critical eta", " ".join(f"{x:.11f}" for x in critical))
    np.testing.assert_allclose(critical, [.00170904564, .00006616989, .00030240887],
                               rtol=0, atol=1e-9)


def main():
    with redirect_stdout(io.StringIO()):
        _, _, profiles = pipe.read_profiles()
    check_peaks(profiles)
    errors = []
    for mode in ("free", "locked", "grid"):
        for q in (0., .5, 1., 1.5, 2., 2.5, 3.):
            bands = pipe.ranges(profiles, q, mode)
            for law in pipe.LAWS.values():
                for k in range(3):
                    groups = tuple(g[k:] for g in pipe.GROUPS)
                    exact = pipe.required_drift(bands, law, groups)[0]
                    errors.append(abs(exact - lp(bands, law(pipe.RE), groups)))
    print(f"{len(errors)} LP comparisons, maximum absolute difference {max(errors):.3g}")
    assert max(errors) < 1e-8
    # The out-of-sample value has no observational bounds. Optimize it in both
    # directions with fixed K and only adjacent within-series constraints.
    endpoints = []
    for start, ystart, printed in [(1, 7, False), (2, 8, False), (1, 8, False), (1, 7, True)]:
        bands = pipe.ranges(profiles, 2.)
        if printed:
            bands[7] = 7.968 * np.array([1-.0023*2, 1+.0023*2])
        for target in (pipe.RE[5], 20000., 24000.):
            end = 5 if target == pipe.RE[5] else 6
            groups = (tuple(range(start, end)), tuple(range(ystart, 10)))
            for law in pipe.LAWS.values():
                for K in (0., .01, .02):
                    exact = pipe.projected(bands, law, groups, K, target)
                    for sign, value in zip((1, -1), exact):
                        plan = (target, K, sign, law(target))
                        endpoints.append(abs(value - lp(bands, law(pipe.RE), groups, plan)))
    print(f"{len(endpoints)} projected endpoints, maximum LP difference {max(endpoints):.3g}")
    assert max(endpoints) < 1e-8
    check_coupled(profiles)


if __name__ == "__main__":
    main()
