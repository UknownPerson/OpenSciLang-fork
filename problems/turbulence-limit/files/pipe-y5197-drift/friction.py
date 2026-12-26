"""Coupled rescaling by friction velocity. dainuofei, CC BY 4.0.
Numerical checks of the formulas in the README. Offline, NumPy only.
"""
from contextlib import redirect_stdout
import csv
import io

import numpy as np

import pipe

GROUPS = (tuple(range(1, 6)), tuple(range(7, 10)))
SUB = tuple(i for g in GROUPS for i in g)
ETA = .01
KMAX = .25


def check_windows(profiles):
    """No winning node or its neighbors can cross the shifted window ends."""
    with (pipe.BASE / "profiles.csv").open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    for name, current in zip(pipe.LABELS, profiles):
        seq = [r for r in rows if r["case"] == name]
        y = np.array([float(r["y_plus"]) for r in seq])
        p = np.array([float(r["uzuz_plus"]) for r in seq])
        s = np.array([float(r["stdev_uzuz_plus"]) if r["stdev_uzuz_plus"]
                      else .006*float(r["uzuz_plus"]) for r in seq])
        common = (y*(1-ETA) >= 5) & (y*(1+ETA) <= 40)
        union = (y*(1+ETA) >= 5) & (y*(1-ETA) <= 40)
        candidates = np.flatnonzero(union & (p+2*s >= (p-2*s)[common].max()))
        assert len(candidates) and np.all(common[candidates[:, None]+[-1, 0, 1]])
        # Direct extraction at the extremes, including changed window membership.
        for f in (1-ETA, 1+ETA):
            keep = (y*f >= 5) & (y*f <= 40)
            obs = (y[keep]*f, p[keep]/f**2, s[keep]/f**2)
            for q in (0, 1, 2):
                np.testing.assert_allclose(pipe.interval(obs, q, "free"),
                                           np.array(pipe.interval(current, q, "free"))/f**2,
                                           atol=3e-13, rtol=0)


def endpoints(bands, law, eta):
    """Lower constraint at the later end, upper at the earlier end."""
    eta = np.broadcast_to(eta, pipe.RE.shape)
    assert np.all((eta >= 0) & (eta <= ETA))
    low, high = bands.T
    l, u = low/(1+eta)**2, high/(1-eta)**2
    assert 2*np.log(2.)*min(l) > KMAX
    late, early = pipe.RE*(1+eta), pipe.RE*(1-eta)
    return l, u, np.log2(late), np.log2(early), law(late), law(early)


def pairs(data):
    l, u, t1, t0, x1, x0 = data
    i, j = np.array([(i, j) for g in GROUPS for i in g for j in g if i < j]).T
    assert (t1[i] < t0[j]).all() and (u[j] > l[i]).all()
    a = (l[j]-u[i])/(x1[j]-x0[i])
    b = (u[j]-l[i])/(x0[j]-x1[i])
    w = (t1[j]-t0[i])/(x1[j]-x0[i])
    v = (t0[j]-t1[i])/(x0[j]-x1[i])
    return a, b, w, v


def min_drift(data):
    a, b, w, v = pairs(data)
    K = max(0., np.max((a[:, None]-b)/(w[:, None]+v)))
    assert 0 <= K < KMAX
    return K


def slopes(data, K):
    a, b, w, v = pairs(data)
    lo, hi = max(a-K*w), min(b+K*v)
    assert 0 < lo <= hi+1e-11 and 0 <= K <= KMAX
    return lo, hi


def forecast(data, law, K, target):
    beta_lo, beta_hi = slopes(data, K)
    l, u, t1, t0, x1, x0 = data
    i = list(GROUPS[0])
    t, x = np.log2(target), law(target)
    assert t > max(t1[i])
    return (max(l[i]+beta_lo*(x-x1[i])-K*(t-t1[i])),
            min(u[i]+beta_hi*(x-x0[i])+K*(t-t0[i])))


def realize(bands, law, eta, beta, K, target=None):
    """Recover one physical multiplier and nominal peak per retained run.
    Check them in the original nonlinear constraints. No separate multiplier
    for each pair or for the two axes. Target has no rescaling uncertainty.
    """
    eta = np.broadcast_to(eta, pipe.RE.shape)
    l, _, t1, _, x1, _ = endpoints(bands, law, eta)
    out = np.ones(len(pipe.RE))
    for ix, g in enumerate(GROUPS):
        t, b = t1[list(g)], (l-beta*x1)[list(g)]
        if ix == 0 and target is not None:
            r, z = target
            t, b = np.r_[t, np.log2(r)], np.r_[b, z-beta*law(r)]
        def offset(y):
            return max(b-K*abs(y-t))

        def nominal(i, f):
            r = pipe.RE[i]*f
            return (beta*law(r)+offset(np.log2(r)))*f*f

        zvals = []
        for i in g:
            left, right = 1-eta[i], 1+eta[i]
            if nominal(i, left) >= bands[i, 0]:
                right = left
            else:
                for _ in range(48):
                    mid = (left+right)/2
                    if nominal(i, mid) < bands[i, 0]:
                        left = mid
                    else:
                        right = mid
            f = right
            p = nominal(i, f)
            out[i] = f
            assert 1-eta[i] <= f <= 1+eta[i]
            assert bands[i, 0]-1e-10 <= p <= bands[i, 1]+1e-10
            zvals.append((pipe.RE[i]*f, p/f**2))
        if ix == 0 and target is not None:
            zvals.append(target)
        r, z = np.array(zvals).T
        assert np.all(abs(np.diff(z-beta*law(r))) <= K*np.diff(np.log2(r))+1e-10)
    return out[list(SUB)]


def threshold(feasible):
    lo, hi = 0., ETA
    assert not feasible(lo) and feasible(hi)
    for _ in range(40):
        mid = (lo+hi)/2
        if feasible(mid):
            hi = mid
        else:
            lo = mid
    return lo, hi


def main():
    with redirect_stdout(io.StringIO()):
        _, alternate, profiles = pipe.read_profiles()
    check_windows(profiles)
    laws = tuple(pipe.LAWS.values())
    one, two = (pipe.ranges(profiles, q) for q in (1, 2))
    print("Coupled u_tau sensitivity, C:G and Y998:Y5197, in nominal table units")
    print("all 10 windows checked for q <= 2 and eta <= 1%")
    print("eta / K(log,inv4) q=1 / separation at 20000,24000 q=2 and K=.01")
    for eta in (0., .0001, .00025, .0005, .001, .002, .005, .01):
        result = []
        for law in laws:
            data = endpoints(one, law, eta)
            K = min_drift(data)
            if not eta:
                ref = pipe.required_drift(one, law, GROUPS)[0]
                assert abs(ref-K) < 1e-12
            for beta in slopes(data, K):
                realize(one, law, eta, beta, K)
            result.append(K)
        for r in (20000., 24000.):
            ranges = []
            for law in laws:
                data = endpoints(two, law, eta)
                z = forecast(data, law, .01, r)
                for beta, value in zip(slopes(data, .01), z):
                    realize(two, law, eta, beta, .01, (r, value))
                ranges.append(z)
                if not eta:
                    np.testing.assert_allclose(z, pipe.projected(two, law, GROUPS, .01, r),
                                               atol=1e-12, rtol=0)
            result.append(ranges[0][0]-ranges[1][1])
        print(f"{eta:.6f}", pipe.fmt(result))

    # Pure rescaling without any additive profile perturbation.
    zero = pipe.ranges(profiles, 0.)
    for name, law in pipe.LAWS.items():
        def only_scale(eta):
            return min_drift(endpoints(zero, law, eta)) == 0
        lo, hi = threshold(only_scale)
        data = endpoints(zero, law, hi)
        realize(zero, law, hi, np.mean(slopes(data, 0)), 0)
        print(f"q=0 {name} K=0 first feasible eta {hi:.11f}")

    def fixed(eta):
        return min_drift(endpoints(one, np.log, eta)) == 0

    lo, hi = threshold(fixed)
    data = endpoints(one, np.log, hi)
    factors = realize(one, np.log, hi, np.mean(slopes(data, 0)), 0)
    print("q=1 log K=0 first feasible eta %.11f" % hi)
    print("multipliers", *(pipe.LABELS[i] for i in SUB))
    print("           ", pipe.fmt(factors))
    for r in (20000., 24000.):
        def overlaps(eta):
            a, b = [forecast(endpoints(two, law, eta), law, .01, r) for law in laws]
            assert b[0] < a[1]
            return a[0] <= b[1]
        lo, hi = threshold(overlaps)
        print(f"q=2 K=.01 first overlap eta for {r:.0f}: {hi:.11f}")
    for scope, eta in (("Rome only", np.r_[np.full(6, .001), np.zeros(4)]),
                       ("Y only", np.r_[np.zeros(6), np.full(4, .001)]),
                       ("Y998 only", np.eye(10)[7]*.001),
                       ("absolute table-to-file fractions", abs(alternate/pipe.RE-1))):
        print(scope, "K(log,inv4) q=1",
              pipe.fmt([min_drift(endpoints(one, law, eta)) for law in laws]))
    # A single common factor merely rescales drift; check at both ends.
    for f in (.99, 1.01):
        for law in laws:
            old = pipe.required_drift(one, law, GROUPS)[0]
            new = pipe.required_drift(one/f**2, law, GROUPS, pipe.RE*f)[0]
            assert abs(new-old/f**2) < 1e-12
    print("nonlinear witnesses, zero-width and single-factor controls passed")


if __name__ == "__main__":
    main()
