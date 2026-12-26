"""Near-wall pipe-variance holdouts. dainuofei, CC BY 4.0.
Python 3.9+ and NumPy. Run offline with: python3 pipe.py
Data sources, assumptions, and column definitions in README.md and the entry.
"""
import csv
from hashlib import sha256
from itertools import combinations, product
from math import erf, exp, pi, sqrt
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
LABELS = ("B", "C", "D", "E", "F", "G", "Y549", "Y998", "Y2001", "Y5197")
# Sapienza README cases and Yao et al. (2023), tables 1, 3. No nominal filenames.
RE = np.array([495.6, 1132.2, 1972.0, 3026.8, 6006.4, 12054.5, 549, 998, 2001, 5197])
ROME_HEADER = [495.6, 1132.2, 1972.0, 3027.3, 6007.9, 12054.6]
TIME = np.array([192.9, 50.4, 45.1, 26.9, 18.2, 6.99])
PAPER = np.array([7.587, 7.968, 8.522, 9.117])
PAPER_SD = PAPER * [0.0014, 0.0023, 0.0014, 0.0021]
EYE = np.eye(10)
Y = EYE[9] - EYE[6:9].mean(axis=0)
# G and F use the Rome intercept; Y is the external increment after offset cancellation.
TARGETS = np.stack([EYE[5], Y, EYE[4]])
LAWS = {"log": np.log, "inv4": lambda r: -r ** (-0.25)}
CUT = 7.814727903251179  # 0.95 quantile for 3 degrees of freedom
GROUPS = (tuple(range(6)), tuple(range(6, 10)))


def fmt(v):
    return " ".join(f"{x:.7f}" for x in v)


def peak(y, p, lo=5, hi=40):
    inside = np.flatnonzero((y >= lo) & (y <= hi))
    if len(inside) < 3 or not np.all(np.diff(y) > 0):
        raise ValueError("bad window or non-monotone y")
    i = inside[p[inside].argmax()]
    if i == inside[0] or i == inside[-1]:
        raise ValueError("peak at window edge")
    # Quadratic in y+, shifted to the central point. Nonuniform spacing.
    x = y[i-1:i+2] - y[i]
    a, b, c = np.linalg.solve(np.column_stack([x*x, x, np.ones(3)]), p[i-1:i+2])
    if a >= 0 or not x[0] < -b/(2*a) < x[2]:
        raise ValueError("invalid vertex")
    t = -b / (2*a)
    # Gradient of the vertex VALUE, conditional on this triplet (envelope theorem).
    weights = np.linalg.solve(np.vstack([np.ones(3), x, x*x]), [1, t, t*t])
    return i, y[i] + t, c + b*t/2, weights


def read_profiles():
    path = BASE / "profiles.csv"
    assert sha256(path.read_bytes()).hexdigest() == (
        "403fa3c63c9e818f4e7d74d2530d95a64ebe7c81c1d3f42ba681084df76477ea")
    groups = {name: [] for name in LABELS}
    with path.open(newline="", encoding="ascii") as f:
        rows = csv.reader(f)
        next(rows)
        for name, *values in rows:
            groups[name].append([float(x) if x else np.nan for x in values])
    data, profiles = [], []
    alternate = list(ROME_HEADER)
    print("case n y_grid P_grid y_quad P_quad s_node s_grad_L1 P15 s15")
    for j, name in enumerate(LABELS):
        y, p, r, distance, u, sy, s, rr, tt, rt, rz, tz = np.array(groups[name]).T
        if j < 6:
            s = 0.006 * p  # sensitivity, not measured peak uncertainties
        else:
            file_re = y[1] / distance[1]
            alternate.append(file_re)
            slope = np.log(p[2]/p[1]) / np.log(y[2]/y[1])
            # Integrate 2*r*U+ from axis to wall. r*U+ vanishes at the missing axis.
            g = np.r_[r*u, 0.]
            ub = -np.diff(np.r_[r, 0.]) @ (g[1:] + g[:-1])
            rb = 2 * file_re * ub
            target_rb = [19000, 37700, 83000, 240000][j-6]
            delta_y = np.max(np.abs(sy-y)[(y >= 5) & (y <= 40)])
            assert 1.99 < slope < 2.01 and abs(rb/target_rb-1) < 1e-5
            # Check the covariance labels and the shear magnitude without
            # assuming the same radial sign convention in all files.
            w = (y >= 5) & (y <= 40)
            ratio = np.array([abs(cross[w])/np.sqrt(a[w]*b[w])
                              for a, b, cross in ((rr, tt, rt), (rr, p, rz), (tt, p, tz))])
            bad = (ratio > 1).sum(axis=1)
            assert (bad == [w.sum() if name == "Y998" else 0, 0, 0]).all()
            residual = (np.gradient(u, y) + abs(rz) - r)[w]
            print(f"  {name}: n_window={w.sum()} Cauchy failures rt,rz,tz={bad.tolist()} "
                  f"rt ratio min,max={fmt([ratio[0].min(),ratio[0].max()])} "
                  f"max_rz_tz={ratio[1:].max():.7f} "
                  f"sign_uruz={int(np.sign(rz[w][0]))} max_momentum_residual={max(abs(residual)):.7f}")
            assert (np.sign(rz[w]) == np.sign(rz[w][0])).all()
            print(f"  {name}: Re_file={file_re:.6f} Re_bulk={rb:.4f} "
                  f"wall_power={slope:.6f} max_dy_stdev={delta_y:.6f} "
                  f"Table3 P={PAPER[j-6]:.3f} sd={PAPER_SD[j-6]:.7f}")
        i, yp, height, grad = peak(y, p)
        for bounds in [(3, 30), (8, 25), (5, 60)]:
            assert peak(y, p, *bounds)[0] == i
        assert np.allclose(grad @ p[i-1:i+2], height, atol=1e-10, rtol=0)
        s_grad = abs(grad) @ s[i-1:i+2]  # worst linearized SD over local correlations
        v15, s15 = np.interp(15, y, p), np.interp(15, y, s)
        print(name, len(y), fmt([y[i], p[i], yp, height, s[i], s_grad, v15, s15]))
        data.append([p[i], height, s[i], s_grad, v15, s15])
        window = (y >= 5) & (y <= 40)
        profiles.append((y[window], p[window], s[window]))
    # Table 4 reports 683 samples 0.25 R/Ub apart for Y5197.
    print("Y5197: (683-1)*0.25*2*5197/240000 =", 682*.25*2*5197/240000,
          "vs Table 1 Tu_tau/R = 4.6")
    return np.array(data).T, np.array(alternate), profiles


def prediction(x, first=0):
    """Equal-weight OLS row h(r) padded with zeros, using B:E (or C:E)."""
    xi = x[first:4]
    z = xi - xi.mean()
    return (1/len(xi) + np.outer(x - xi.mean(), z)/(z @ z)) @ EYE[first:4]


def residual_rows(x, first=0):
    return TARGETS @ (EYE - prediction(x, first))


def check_forecast(p):
    text = (BASE / "forecast.txt").read_bytes()
    assert sha256(text).hexdigest() == (
        "64483dc383fb1b8292534ea270a46968369f5a8c8dd5362931c062a3ffce1f75")
    saved = [row.split() for row in text.decode().splitlines() if not row.startswith("#")]
    assert np.array_equal([float(row[0]) for row in saved[:-1]], RE[4:])
    for k, law in enumerate(LAWS.values()):
        forecast = prediction(law(RE)) @ p
        want = [float(row[k+1]) for row in saved]
        np.testing.assert_allclose(np.r_[forecast[4:], Y @ forecast], want, rtol=0, atol=5e-9)
    print("B:E forecasts match forecast.txt to the saved 8 decimals")


def inspect(name, law, re, p, sd, first=0, details=False):
    x = law(re)
    A = residual_rows(x, first)
    e = A @ p
    C = (A * sd) @ (A * sd).T  # not diagonal even for independent runs
    q = e @ np.linalg.solve(C, e)
    w = A[0] - A[1]   # G minus the calibrated Y5197 residual
    sigma = np.linalg.norm(w*sd)
    print(f"{name:<14} {fmt(e)} D={w@p:+.7f} sdD={sigma:.7f} "
          f"Q={q:.6f}")
    if details:
        rho = C[0, 1]/sqrt(C[0, 0]*C[1, 1])
        print("   sd(G Y F)", fmt(np.sqrt(C.diagonal())),
              f"rho_GY={rho:.6f} sdD_if_unpaired={sqrt(C[0,0]+C[1,1]):.6f}")
        print("   covariance rows G Y F")
        for row in C:
            print("    ", fmt(row))
        print("   D weights", fmt(w))
        print("   worst_sdD_any_correlation=%.7f" % (abs(w) @ sd))
        print("   F-Y=%+.7f sd=%.7f" % (e[2]-e[1], np.linalg.norm((A[2]-A[1])*sd)))


def tests(p, sd):
    # Independent fit path, plus tests of offsets, known laws, and cross-fit failure.
    assert abs(erf(sqrt(CUT/2))-sqrt(2*CUT/pi)*exp(-CUT/2)-.95) < 1e-12
    shift = np.r_[np.full(6, .19), np.full(4, -.35)]
    for name, law in LAWS.items():
        x = law(RE)
        A = residual_rows(x)
        np.testing.assert_allclose(A @ shift, 0, atol=1e-13)
        design = np.column_stack([np.ones(10), x])
        def direct(values):
            beta = np.linalg.lstsq(design[:4], values[:4], rcond=None)[0]
            return TARGETS @ (values-design @ beta)
        jac = np.column_stack([direct(p + s*unit) - direct(p)
                               for unit, s in zip(EYE, sd)])
        np.testing.assert_allclose(jac, A * sd, atol=1e-12, rtol=0)
        generated = (3 + .7*x if name == "log" else 11 + 17*x) + shift
        other = LAWS["inv4" if name == "log" else "log"]
        np.testing.assert_allclose(A @ generated, 0, atol=1e-12)
        assert np.linalg.norm(residual_rows(other(RE)) @ generated) > .1
    try:
        peak(np.array([6., 10., 20., 50.]), np.array([3., 2., 1., 9.]))
    except ValueError:
        pass
    else:
        raise AssertionError("edge peak accepted")
    i, x, h, _ = peak(np.array([7., 13., 16., 18., 45.]),
                      np.array([-55., 5., 8., 0., 100.]))
    assert i == 2 and abs(x - 15) < 1e-10 and abs(h - 9) < 1e-10
    print("controls passed: peak/edge, both generators, offsets, direct OLS")


def main():
    (grid, p, node_sd, gradient_sd, p15, sd15), file_re, profiles = read_profiles()
    check_forecast(p)
    tests(p, node_sd)
    s2 = np.r_[np.hypot(.125/np.sqrt(TIME), .004), node_sd[6:]]
    print("Re_file:", fmt(file_re))
    print("Y increment: quad/grid/printed:", fmt([Y @ p, Y @ grid, Y[6:] @ PAPER]))
    for name, law in LAWS.items():
        x = law(RE)
        h = prediction(x)
        fitted = h @ p
        beta, alpha = np.polyfit(x[:4], p[:4], 1)
        assert beta > 0
        print(f"\n{name} intercept={alpha:.8f} slope={beta:.8f}")
        print("F G Y549 Y998 Y2001 Y5197 predictions:", fmt(fitted[4:]))
        print("signed errors:", fmt((p-fitted)[4:]))
        print("absolute errors:", fmt(abs(p-fitted)[4:]))
        print("Y contrast prediction", fmt([Y @ fitted]),
              "calibrated Y5197", fmt([Y @ fitted + np.mean(p[6:9])]))
        print("local Y - Rome B:F interpolant (diagnostic only):",
              fmt(p[6:] - np.interp(x[6:], x[:5], p[:5])))
        print("scenario        e_G e_Y e_F, D=e_G-e_Y, sd(D), Q (conditional only)")
        inspect("quad-node", law, RE, p, node_sd, details=True)
        inspect("grid-node", law, RE, grid, node_sd)
        inspect("grid-Table3", law, RE, np.r_[grid[:6], PAPER], np.r_[node_sd[:6], PAPER_SD])
        inspect("quad-gradient", law, RE, p, gradient_sd)
        inspect("fixed15", law, RE, p15, sd15)
        inspect("quad-S2", law, RE, p, s2, details=True)
        inspect("file-Re", law, file_re, p, node_sd)
        inspect("drop-B", law, RE, p, node_sd, first=1)
        inspect("drop-B-S2", law, RE, p, s2, first=1)

    run_bounds(profiles, file_re)


def vertex_branch(y, lower, upper, i):
    """Closed range when node i is a (possibly tied) discrete maximum.

    l,r: spacings. a,b: drops from the center to its neighbors.
    The center m ranges from max(lower) to upper[i]. Raising m keeps all
    feasible neighbors feasible and raises the vertex for fixed neighbors.
    Lowering it with neighbors clipped at m also lowers the vertex (when a
    neighbor follows m its Lagrange weight at the vertex is nonnegative).
    """
    l, r = y[i] - y[i-1], y[i+1] - y[i]

    def value(m, a, b):
        if a + b == 0:
            return m
        return m + (r*r*a-l*l*b)**2 / (4*l*r*(l+r)*(r*a+l*b))

    def drops(m, j):
        return max(0., m-upper[j]), m-lower[j]

    # At minimum m, hit zero derivative if possible. Otherwise, shrinking
    # the dominant drop and growing the other one brings the vertex down.
    m = lower.max()
    amin, amax = drops(m, i-1)
    bmin, bmax = drops(m, i+1)
    if r*r*amin > l*l*bmax:
        lo = value(m, amin, bmax)
    elif l*l*bmin > r*r*amax:
        lo = value(m, amax, bmin)
    else:
        lo = m
    # At maximum m the function is convex (maximum of linear interpolants
    # at fixed evaluation positions), hence a corner attains the maximum.
    m = upper[i]
    hi = max(value(m, a, b) for a, b in product(drops(m, i-1), drops(m, i+1)))
    return lo, hi


def interval(profile, scale, mode):
    """Deterministic perturbations of *every* in-window node, not confidence bands."""
    y, p, s = profile
    lower, upper = p-scale*s, p+scale*s
    winners = np.flatnonzero(upper >= lower.max())
    if winners[0] == 0 or winners[-1] == len(y)-1:
        raise ValueError("possible edge maximum")
    if mode == "grid":
        return lower.max(), upper.max()
    if mode == "locked":
        # One standardized perturbation shared across all radii within a run.
        # The same node wins at the two endpoints and therefore in between.
        i, _, lo, _ = peak(y, lower)
        j, _, hi, _ = peak(y, upper)
        assert i == j
        # The derivative of peak height w.r.t. the common perturbation is the
        # quadratic through s at the current vertex. Check positivity over
        # every possible vertex location, within half a spacing of the winner.
        x = y[i-1:i+2] - y[i]
        a, b, c = np.linalg.solve(np.column_stack([x*x, x, np.ones(3)]), s[i-1:i+2])
        h = abs(x).max()/2
        assert c - abs(b)*h - abs(a)*h*h > 0
        return lo, hi
    assert mode == "free"
    pieces = sorted(vertex_branch(y, lower, upper, i) for i in winners)
    lo, hi = pieces[0]
    for left, right in pieces[1:]:
        # Do not silently fill an unattainable gap between different winners.
        if left > hi + 1e-11:
            raise ValueError("disconnected attainable set")
        hi = max(hi, right)
    return lo, hi


def ranges(profiles, q, mode="free"):
    return np.array([interval(profile, q, mode) for profile in profiles])


def pair_limits(bands, groups, x, t):
    """Each pair ij gives a_ij - K*w_ij <= slope <= b_ij + K*w_ij."""
    lo, hi = bands.T
    pairs = [pair for group in groups for pair in combinations(group, 2)]
    i, j = np.array(pairs).T
    dx = x[j] - x[i]
    assert (dx > 0).all() and (hi[j] > lo[i]).all()  # positive upper slope
    a = (lo[j] - hi[i]) / dx
    b = (hi[j] - lo[i]) / dx
    w = (t[j] - t[i]) / dx
    return pairs, a, b, w


def required_drift(bands, law, groups=GROUPS, re=RE):
    """Exact feasibility with one positive slope, free offsets and bounded drift."""
    x, t = law(re), np.log2(re)
    lo, hi = bands.T
    pairs, a, b, w = pair_limits(bands, groups, x, t)
    need = (a[:, None] - b[None, :]) / (w[:, None] + w[None, :])
    u, v = np.unravel_index(need.argmax(), need.shape)
    K = max(0., need[u, v])
    left = max(0., (a-K*w).max())
    right = (b+K*w).min()
    assert left <= right + 1e-10 and right > 0
    slope = (left + right) / 2
    # The smallest K-Lipschitz majorant of the lower endpoints after
    # subtracting the trend also respects the upper endpoints.
    example = np.full(len(re), np.nan)
    for group in groups:
        ix = list(group)
        distance = abs(t[ix, None] - t[None, ix])
        offset = (lo[ix]-slope*x[ix]-K*distance).max(axis=1)
        example[ix] = slope*x[ix]+offset
        assert (example[ix] >= lo[ix]-1e-10).all()
        assert (example[ix] <= hi[ix]+1e-10).all()
        assert (abs(np.diff(offset)) <= K*np.diff(t[ix])+1e-10).all()
    if K > 1e-10:
        assert a[u] - (K-1e-10)*w[u] > b[v] + (K-1e-10)*w[v]
    active = ["-".join(LABELS[n] for n in pairs[k]) for k in (u, v)] if K else []
    return K, left, right, active, example


def zero_drift_threshold(profiles, mode, law, groups):
    """Largest tested scale is 3. Bracket the first feasibility at K=0."""
    low, high = 0., 3.
    assert required_drift(ranges(profiles, high, mode), law, groups)[0] == 0
    for _ in range(30):
        mid = (low + high) / 2
        if required_drift(ranges(profiles, mid, mode), law, groups)[0] > 0:
            low = mid
        else:
            high = mid
    return high


def projected(bands, law, groups, K, target):
    """Admissible peak at a later Rome case, before its own measurement error.

    target must follow the last training case in the first series.
    For each feasible slope, intersect constraints linking target to all
    previous Rome cases. Both ends increase with slope for this target.
    """
    x, t = law(RE), np.log2(RE)
    _, a, b, w = pair_limits(bands, groups, x, t)
    left, right = (a-K*w).max(), (b+K*w).min()
    if not 0 < left <= right:
        raise ValueError("need nonempty, strictly positive slope range")
    i = list(groups[0])
    dx, dt = law(target) - x[i], np.log2(target) - t[i]
    assert (dx > 0).all()
    low = (bands[i, 0] + left*dx - K*dt).max()
    high = (bands[i, 1] + right*dx + K*dt).min()
    assert low <= high
    return np.array([low, high])


def next_case(profiles):
    print("\nRome projection, all training cases q=2. Columns: subset, target, K,"
          " log range, inv4 range, log lower - inv4 upper, half gap if disjoint.")
    for name, start, ystart in [("C/Y998", 1, 1), ("D/Y2001", 2, 2),
                                ("C/Y2001", 1, 2), ("C/Y998-paper", 1, 1)]:
        groups = (GROUPS[0][start:], GROUPS[1][ystart:])
        for q in (1, 2):
            bands = ranges(profiles, q)
            if name.endswith("-paper"):
                # Replace this one whole peak interval, without adding its file error.
                bands[7] = PAPER[1] + q*PAPER_SD[1]*np.array([-1, 1])
            print(name, "K_min log inv4 q=%d" % q,
                  fmt([required_drift(bands, law, groups)[0] for law in LAWS.values()]))
        for target in (RE[5], 20000., 24000.):
            # Withhold G for its retrospective check. Include G for future cases.
            groups = (GROUPS[0][start:5 if target == RE[5] else 6], GROUPS[1][ystart:])
            def forecast(K):
                log, inv = [projected(bands, law, groups, K, target)
                            for law in LAWS.values()]
                assert log[1] >= inv[0]  # no separation in the other direction
                return log, inv, log[0]-inv[1]
            for K in (0., .01, .02):
                log, inv, gap = forecast(K)
                print(name, target, K, fmt([*log, *inv, gap, max(0., gap/2)]))
            # Increasing K nests feasible sets. If separated at zero, find
            # the first overlap, i.e. where even a perfect point can be ambiguous.
            if forecast(0.)[2] > 0:
                lo, hi = 0., .05
                assert forecast(hi)[2] < 0
                for _ in range(32):
                    mid = (lo+hi)/2
                    if forecast(mid)[2] > 0:
                        lo = mid
                    else:
                        hi = mid
                print("  first overlap K=%.8f" % hi)


def run_bounds(profiles, file_re):
    print("\nDeterministic peak intervals: independent node bounds, any winner, q=1")
    full = ranges(profiles, 1)
    for label, (lo, hi), (_, p, s) in zip(LABELS, full, profiles):
        n = np.count_nonzero(p+s >= (p-s).max())
        print(label, fmt([lo, hi]), "eligible winners", n)
    rates = [(full[j, a] - full[i, b]) / np.log2(RE[j]/RE[i])
             for i, j, a, b in [(7, 8, 0, 1), (3, 5, 1, 0)]]
    print("Y998:Y2001 min vs E:G max per doubling", fmt(rates))
    assert abs((rates[0]-rates[1])/2 - required_drift(full, np.log)[0]) < 1e-12
    for profile in profiles:
        np.testing.assert_allclose(interval(profile, 0, "free"), peak(*profile[:2])[2],
                                   rtol=0, atol=1e-12)
        for q in [1, 2]:
            a, b = interval(profile, q, "free")
            c, d = interval(profile, q, "locked")
            assert a <= c+1e-12 and b >= d-1e-12
    cases = [tuple(group[i:] for group in GROUPS) for i in range(3)]
    for label, law in LAWS.items():
        print(f"\n{label}: K_min per doubling. q0 = smallest q allowing K=0.")
        for mode in ("free", "locked", "grid"):
            for k, groups in enumerate(cases):
                samples = [required_drift(ranges(profiles, q, mode), law, groups)
                           for q in (0, .5, 1, 2)]
                q0 = zero_drift_threshold(profiles, mode, law, groups)
                K, left, right, pairs, witness = samples[2]
                print(mode, f"omit_first={k} K(0,.5,1,2)", fmt([s[0] for s in samples]),
                      f"q0={q0:.7f} slope(q=1)=[{left:.6f},{right:.6f}]", *pairs)
                if mode == "free" and k == 0:
                    print("   feasible peak vector at q=1:", fmt(witness))
        for subset, groups in [("Rome", [GROUPS[0]]), ("Yao", [GROUPS[1]])]:
            print(subset, "alone, K(1) %.7f" % required_drift(full, law, groups)[0])
        print("K(1) file-Re %.7f" % required_drift(full, law, re=file_re)[0])
        table = ranges(profiles, 1, "grid")
        table[6:, 0] = PAPER - PAPER_SD
        table[6:, 1] = PAPER + PAPER_SD
        print("K(1) Rome grid and Yao Table 3, omit_first=0/1/2",
              fmt([required_drift(table, law, groups)[0] for groups in cases]))
        print("K(1) with one case omitted, order", *LABELS)
        print(fmt([required_drift(full, law, [tuple(i for i in group if i != j)
                                             for group in GROUPS])[0] for j in range(10)]))
        print("C:G and Y998:Y5197, q=2 except q=1 for one retained case")
        for i in cases[1][0] + cases[1][1]:
            trial = ranges(profiles, 2)
            trial[i] = full[i]
            K, _, _, active, _ = required_drift(trial, law, cases[1])
            print(LABELS[i], "%.7f" % K, *active)
    next_case(profiles)


if __name__ == "__main__":
    main()
