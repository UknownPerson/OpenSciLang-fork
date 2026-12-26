"""Recalculate the cylinder holdouts from the local v3 PDF. See methods.md.
Original code by dainuofei, CC BY 4.0. No Monte Carlo samples or network calls.
"""
import argparse
from fractions import Fraction as F

import numpy as np

from bounds import UNIT, cone_widths, first_cap, future, project, units
from extract import L, check, load, refit, require, secant
from paired import compare


# Half-open slices: train i:j, test j:k. Last three folds stay within DMRG.
FOLDS = [(0, 4, 5), (1, 4, 5), (0, 3, 5), (1, 3, 5),
         (0, 3, 4), (1, 3, 4), (0, 2, 4)]
POWERS = [(1,), (2,), (1, 2), (2, 3), (2, 6)]
BUDGETS = [.0001, .001, .003, .005, .01]


def fmt(v):
    return " ".join(f"{float(x): .8f}" for x in v)


def widths(interval):
    return "empty" if interval is None else f"[{float(interval[0]):.8f},{float(interval[1]):.8f}]"


def fit(sizes, y, n, powers):
    """Ordinary least squares. Only the first n rows determine coefficients.
    The test block is used for scoring and an after-the-fact break-even diagnostic.
    """
    x = (6. / sizes[:, None])**np.array(powers)
    z = np.column_stack((np.ones(len(sizes)), x))
    if not len(powers) < n < len(sizes) or np.linalg.matrix_rank(z[:n]) < z.shape[1]:
        raise ValueError("insufficient distinct training or test sizes")
    # For equal weights, midpoint and signed gap decouple. Fit the former once.
    mid = y.mean(axis=1)
    d = y[:, 1] - y[:, 0]
    midpoint = z[n:] @ np.linalg.lstsq(z[:n], mid[:n], rcond=None)[0]
    free = np.linalg.lstsq(z[:n], d[:n], rcond=None)[0]
    w = free[0]
    M = x[n:] @ np.linalg.pinv(x[:n])
    d0 = M @ d[:n]
    q = 1 - M.sum(axis=1)

    def score(width):
        pred = d0 + width*q
        gap_error = pred - d[n:]
        mse = np.mean((midpoint-mid[n:])**2 + gap_error**2/4)
        # Cross-check by joint least squares with a_T - a_Q fixed at width.
        both = np.column_stack((np.ones(2*len(y)), np.kron(x, np.eye(2))))
        offset = np.tile([0., width], len(y))
        coef = np.linalg.lstsq(both[:2*n], y[:n].ravel()-offset[:2*n], rcond=None)[0]
        test = ((both @ coef)+offset)[2*n:].reshape(-1, 2)
        check(test[:, 1]-test[:, 0], pred, 2e-12, "paired gap prediction")
        check(np.mean((test-y[n:])**2), mse, 1e-14, "joint loss")
        return np.sqrt(mse), gap_error

    a, b = score(0), score(w)
    check(d0+w*q, z[n:] @ free, 1e-12, "free prediction")
    # Fixed width w' beats zero iff 0 < w' < B, when restricted to positive widths.
    weights = 2*np.r_[-q @ M, q]/(q @ q)
    B = weights @ d
    check(b[0]**2-a[0]**2, (q @ q)*w*(w-B)/(4*len(q)), 1e-14, "break-even formula")
    return w, a, b, b if w > 0 else a, B, weights


def holdouts(y, bars):
    print("\n[3] OLS on Fig. 2a. RMSE for both columns. d-errors are predicted - observed.")
    print("  powers train test   w_free   RMSE0   RMSEfree   RMSE+   B   "
          "|B|/(2||weights||1)   Bmax(bars)   d-errors(0) / d-errors(+)")
    for powers in POWERS:
        for i, j, k in FOLDS:
            if j-i <= len(powers):
                continue
            w, a, b, c, B, weights = fit(L[i:k], y[i:k], j-i, powers)
            eps = abs(B)/(2*abs(weights).sum())
            bmax = B + abs(weights) @ bars[i:k].sum(axis=1)
            print(" ", "+".join(map(str, powers)), f"{L[i]}-{L[j-1]} {L[j]}-{L[k-1]}",
                  fmt([w, a[0], b[0], c[0], B, eps, bmax]), fmt(a[1]), "/", fmt(c[1]))
    print("  Full-data unrestricted OLS: powers Lmin Lmax a_Q a_T signed width")
    for powers in POWERS:
        for i, k in [(0, 5), (1, 5), (0, 4), (1, 4)]:
            z = (6. / L[i:k, None])**np.array((0, *powers))
            u, v = np.linalg.lstsq(z, y[i:k], rcond=None)[0][0]
            print(" ", "+".join(map(str, powers)), L[i], L[k-1], fmt([u, v, v-u]))


def sensitivity(variants):
    print("\n[4] Replace panel, truncation window or readout precision. As in [3].")
    print("  input powers train test w_free RMSE0 RMSEfree RMSE+ B")
    for name, y in variants.items():
        for p in (1, 2):
            for i, j, k in FOLDS:
                w, a, b, c, B, _ = fit(L[i:k], y[i:k], j-i, (p,))
                print(f"  {name} {p} {L[i]}-{L[j-1]} {L[j]}-{L[k-1]}",
                      fmt([w, a[0], b[0], c[0], B]))


def feasibility(y, bars, alt, hb, windows):
    print("\n[5] Rounded inputs. Required extra e, then signed widths at", BUDGETS)
    print("  panel Lmin Lmax p baseline e_free e_ordered e_common e_fixed.01 intervals")
    for name, z, r in [("2a", y, bars), ("2b", alt, hb)]:
        for i, k in [(0, 5), (1, 5), (0, 4), (1, 4)]:
            for p in [1, 2]:
                for base in [0, 1]:
                    e, interval = project(L[i:k], z[i:k], p, r[i:k]*base)
                    print(" ", name, L[i], L[k-1], p, ("bars" if base else "zero"), fmt(e),
                          *(widths(interval(b)) for b in BUDGETS))
    print("\n[6] Curvature cap f. Width target 0.01, smallest grid f in [0,0.5] (step 0.00001).")
    print("  input e f_first  signed widths for f=0, .05, .10, .21, .50")
    inputs = {"2a": y, "2b": alt, **windows}
    for name, z in inputs.items():
        for e in ([.002, .003, .005] if name == "2a" else [.003]):
            err = np.full_like(z, e)
            row = [cone_widths(L, z, err, F(f, 100)) for f in [0, 5, 10, 21, 50]]
            print(" ", name, e, first_cap(L, z, err), *(widths(t) for t in row))
            # At f=0 our data are increasing enough for the slope sign to be inactive.
            ref = project(L, z, 1, err*0)[1](e)
            if ref is not None:
                check(list(map(float, row[0])), ref, 1e-13, "linear projection")
            else:
                require(row[0] is None, "infeasible linear projection")


def certificate(y):
    """An explicit upper bound and a witness attaining it for Fig. 2a, e=.003.
    Uses two observations per column to construct the curves; test every other row.
    """
    print("\n[6a] Four-point certificate: cap  min a_Q  max a_T  attained max width")
    e = F(3, 1000)
    t = [F(6, int(size)) for size in L]
    for cap in [F(0), F(4361, 100000), F(4362, 100000), F(5, 100)]:
        intercepts = []
        for col, i, j, sign in [(0, 2, 4, 1), (1, 0, 3, -1)]:
            center = [F(units(z), UNIT) for z in y[:, col]]
            x = [u*(1 + sign*cap*u) for u in t]
            left, right = center[i]+sign*e, center[j]-sign*e
            require(left < right, "pair order")
            b = (left-right)/(x[i]-x[j])
            a = left - b*x[i]
            require(b < 0 and max(abs(a+b*u-z) for u, z in zip(x, center)) <= e,
                    "proposed endpoint fails a box")
            intercepts.append(a)
        w = intercepts[1]-intercepts[0]
        lo, hi = cone_widths(L, y, np.full_like(y, float(e)), cap)
        require(w == hi and lo <= 0, "pair bound vs elimination")
        print(f"  {float(cap):.5f}", fmt(intercepts), f"{float(w):.11f}")


    print("\n[6b] Enclosure of first admissible grid cap, 2a, e=.003, center perturbation delta")
    for delta in (1e-8, 5e-6, .0001, .0005):
        ends = [first_cap(L, y, np.full_like(y, .003+d)) for d in (delta, -delta)]
        print(f"  delta={delta:g}", *ends)


def examples(y, alt, four):
    print("\n[7] Constructive examples. Max abs errors vs 2a / 2b / all4, then max |c/b|.")
    # Rows Q,T; columns constant, t, t^2. Designed on all points, not predictions.
    curves = [
        [[.53808, -.17713, 0], [.53808, -.05092, 0]],
        [[.53808, -.17713, 0], [.54808, -.07825, .01640]],
        [[.53126, -.16098, -.00804], [.54126, -.05788, .00289]],
    ]
    for i, theta in enumerate(curves):
        t = 6./L
        a, b, c = np.array(theta).T
        pred = a + t[:, None]*b + t[:, None]**2*c
        deriv = np.stack([b, b+2*c])
        require((deriv < 0).all() and (deriv[:, 1] > deriv[:, 0]).all(),
                "nonmonotone crossing or spacing")
        errors = [np.max(abs(pred-x)) for x in (y, alt, four)]
        require(max(errors if i < 2 else errors[:1]) <= .003, "counterexample tolerance")
        check(a[1]-a[0], .01 if i else 0, 1e-12, "counterexample width")
        print(" ", i, fmt([*errors, np.max(abs(c/b))]))


def design(y, alt, four):
    print("\n[8] Conditional future T-Q ranges, two fixed widths. Old e=0.003.")
    print("  input f Lnew [w=0] [w=.01] signed separation/4")
    for name, z in [("2a", y), ("2b", alt), ("all4", four)]:
        for cap in [F(5, 100), F(10, 100), F(21, 100)]:
            err = np.full_like(z, .003)
            curves = [future(L, z, err, cap, w) for w in [F(0), F(1, 100)]]
            if None in curves:
                print(f"  {name} {float(cap)} at least one hypothesis already infeasible")
                continue
            first = {}
            for k in range(16, 102, 2):
                p, q = (c(k) for c in curves)
                margin = (q[0]-p[1])/4
                require(p[0] <= q[1], "reverse interval ordering")
                for r in [0, F(1, 2000), F(1, 1000)]:
                    if margin > r:
                        first.setdefault(r, k)
                if k in [16, 20, 24, 28, 32, 36, 40, 50]:
                    print(" ", name, float(cap), k, widths(p), widths(q), fmt([margin]))
            print("   first even L in 16..100 with disjoint intervals for new e=0,.0005,.001:",
                  *(first.get(r, "-") for r in [0, F(1, 2000), F(1, 1000)]))


def controls():
    print("[0] Synthetic checks.")
    # Dyadic t=6/L at L=6,12,24,48 avoids decimal ambiguity in the boxes.
    sizes = np.array([6, 12, 24, 48])
    t = 6. / sizes[:, None]
    for p in [1, 2]:
        for width in [0., .02, -.02]:
            y = np.array([.50, .50 + width]) + t**p * [-.18, -.04]
            w, shared, free, ordered, _, _ = fit(sizes, y, 3, (p,))
            check(w, width, 2e-13, "injected width")
            check(free[0], 0, 1e-13, "planted prediction")
            if width > 0:
                require(shared[0] > .001 and ordered[0] < 1e-12, "two-boundary control")
            if width < 0:
                require(ordered[0] == shared[0] > .001, "negative-width control")
            e, interval = project(sizes, y, p, y*0)
            check(interval(0), [width, width], 1e-12, "point identified in exact data")
            require((e[2] == 0) == (width == 0) and (e[1] == 0) == (width >= 0),
                    "incorrect sign or intersection")
            if p == 1:
                curve = future(sizes, y, y*0, F(1, 10), F(str(width)))
                check(list(map(float, curve(60))), width + .14*.1, 1e-13, "future range")
    # Distort one channel so a single slope can no longer fit.
    y[1, 0] += .015
    require(project(sizes, y, 2, y*0)[1](.0001) is None, "kink was missed")
    for bad in [lambda: project(np.array([6, 6, 24, 48]), y, 1, y*0),
                lambda: fit(sizes, y, 2, (1, 2)),
                lambda: secant([.1, .2], [3., 3.])]:
        try:
            bad()
        except ValueError:
            continue
        raise ArithmeticError("invalid input was accepted")
    for fs, expected, bracket in [([-1., 1.], .45, True), ([-2., -1.], .60, False)]:
        root, inside = secant([.4, .5], fs)
        check(root, expected, 1e-13, "secant")
        require(inside == bracket, "bracket")
    x = np.array([[1., 2., 3., 4.], [2., 4., 6., 8.]])*1e-5
    pair = np.stack([x, np.array([-190., -189.])[:, None] + x*200], axis=-1)
    check(refit(pair, slice(None)), [-190., -189.], 1e-11, "truncation fit")
    print("  OK: planted shared, positive and reversed widths, future range, "
          "infeasible kink, invalid inputs, secants, unequal truncation errors.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", help="arXiv:2309.13630v3 local PDF")
    parser.add_argument("--source", help="also check local v3 source tar.gz using pdftocairo")
    parser.add_argument("--details", action="store_true", help="show extracted points locally")
    args = parser.parse_args()
    np.set_printoptions(precision=10, suppress=True)
    controls()
    y, h, alt, hb, windows = load(args.pdf, args.details, args.source)
    holdouts(y, h)
    sensitivity({"2b": alt, **windows, "4dec": y.round(4), "3dec": y.round(3)})
    feasibility(y, h, alt, hb, windows)
    certificate(y)
    examples(y, alt, windows["all4"])
    design(y, alt, windows["all4"])
    compare(y, alt, windows["all4"])


if __name__ == "__main__":
    main()
