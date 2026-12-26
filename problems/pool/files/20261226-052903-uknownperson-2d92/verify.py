#!/usr/bin/env python3
"""Independent check of Korolev, Gorshenin and Belyaev (2019), Section 2.3.

The paper tests V1, the maximum of m iid Gamma(r) wet-period totals, with the
(1-alpha)-quantile of Beta(r, (m-1)r), the distribution of ONE designated share,
and says that the probability of rejecting H0 is alpha.  This script computes
that beta quantile and, by Monte Carlo, the rejection probability of the test
that actually uses the maximum share.

Dependencies: Python 3.9+, numpy, scipy.
Run: python verify.py
"""

import numpy as np
from scipy.stats import beta

R_VALUES = (0.847, 0.876)   # Tables 1 and 2 of the paper: Potsdam and Elista
M_VALUES = (5, 15, 60)      # Section 3.4: about 30, 90 and 360 days
ALPHAS = (0.05, 0.01)
N = 200_000                 # Monte Carlo replicates per row
SEED = 20261226
CHUNK = 20_000


def rejection_rate(c, m, r, rng):
    """Fraction of m iid Gamma(r) samples whose largest share exceeds c."""
    hits = 0
    for _ in range(N // CHUNK):
        g = rng.gamma(shape=r, scale=1.0, size=(CHUNK, m))
        shares = g / g.sum(axis=1, keepdims=True)
        hits += int(np.count_nonzero(shares.max(axis=1) > c))
    rate = hits / N
    se = (rate * (1.0 - rate) / N) ** 0.5
    return rate, se


def main():
    rng = np.random.default_rng(SEED)
    print(f"seed={SEED}, N={N}")
    print("If q>1/2, at most one share can exceed q, so the rate is exactly m*alpha.")
    print("Otherwise the rate is estimated by Monte Carlo.")
    print()
    header = (
        f"{'r':>6} {'m':>3} {'alpha':>6} "
        f"{'q':>10} {'rate':>8} {'se':>7} {'how':>6} "
        f"{'q_corr':>10} {'rate_corr':>10} {'se_corr':>7} {'how_c':>6}"
    )
    print(header)
    for r in R_VALUES:
        for m in M_VALUES:
            for alpha in ALPHAS:
                q = beta.ppf(1.0 - alpha, r, (m - 1) * r)
                q_corr = beta.ppf(1.0 - alpha / m, r, (m - 1) * r)
                if q > 0.5:
                    rate, se, how = m * alpha, 0.0, "exact"
                else:
                    rate, se = rejection_rate(q, m, r, rng)
                    how = "MC"
                if q_corr > 0.5:
                    rate_corr, se_corr, how_corr = alpha, 0.0, "exact"
                else:
                    rate_corr, se_corr = rejection_rate(q_corr, m, r, rng)
                    how_corr = "MC"
                print(
                    f"{r:6.3f} {m:3d} {alpha:6.2f} "
                    f"{q:10.6f} {rate:8.4f} {se:7.4f} {how:>6} "
                    f"{q_corr:10.6f} {rate_corr:10.4f} {se_corr:7.4f} {how_corr:>6}"
                )

    print()
    print("Analytic checks:")
    print("  For c > 1/2, P(max share > c) = m * P(R_1 > c) = m * alpha.")
    print("  For c <= 1/2, alpha <= P(max share > c) <= m * alpha.")
    print("  With c_corr = beta.ppf(1 - alpha/m, r, (m-1)r), the union bound")
    print("  gives P(max share > c_corr) <= alpha; equality holds if c_corr > 1/2.")
    print()
    print("m=20, alpha=0.05, r=0.847/0.876:")
    print("  beta.ppf(0.95, r, 19*r) =",
          f"{beta.ppf(0.95, 0.847, 19 * 0.847):.6f},",
          f"{beta.ppf(0.95, 0.876, 19 * 0.876):.6f}")
    print("  These are not the TH_beta values 0.25 and 0.23 printed in Table 3.")


if __name__ == "__main__":
    main()
