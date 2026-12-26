"""Post-comparison stability bounds. Called only by enclose.py.
dainuofei, CC BY 4.0. All comparisons after the proposals use integers or Fraction.
"""

from fractions import Fraction as Q
from math import isqrt

import numpy as np
from witness import PAIRS, apply

M = len(PAIRS)
Q0 = 10**18
EPS = Q("1e-8") + Q("5e-13")


def require(ok, what):
    if not ok:
        raise ValueError(what)


def inf_norm(z):
    return max(abs(z).sum(axis=1))


def upper(x, scale=10**4):
    return Q(-(-x * scale // 1), scale)


def sqrt_upper(x, decimals=12):
    u = 10**decimals
    k = isqrt(x.numerator * u**2 // x.denominator) + 1
    require(k * k * x.denominator > x.numerator * u**2, "round up")
    return Q(k, u)


def trial_matrices(v, a, maps, eta):
    """D = covariance, F = energy-weighted covariance. Round to fixed common grid."""
    vec = np.array(v, dtype=object)
    n = vec @ vec
    require(type(n) is int and M == 42 and len(a) == len(maps) == M, "array types")
    perm = np.tile(np.arange(len(v)), (M, 1))
    for row, cycles in zip(perm, maps, strict=True):
        i, j = np.array(cycles).T
        row[i], row[j] = j, i
        require(np.array_equal(row[row], np.arange(len(v))), "involution")
    images = vec[perm]
    p = images @ vec
    d = (images @ images.T) * n - np.outer(p, p)
    d = (Q0 * d + 2 * n**2) // (4 * n**2)
    # comm[j] = 40 [H,P_j]v. Disjoint transpositions commute.
    comm = np.zeros_like(images)
    for j, pair in enumerate(PAIRS):
        for k, other in enumerate(PAIRS):
            if a[k] and len(set(pair).intersection(other)) == 1:
                comm[j] += a[k] * (images[j, perm[k]] - images[k, perm[j]])
    require(not np.any(np.array(a, dtype=object) @ comm), "commutator with H")
    # Cross-check a deterministic linear combination against full Hamiltonian actions.
    weights = np.array([(i**2 + 7 * i + 3) % 11 - 5 for i in range(M)], dtype=object)
    full = np.array(apply(v, maps, a), dtype=object)
    alt = weights @ full[perm] - np.array(apply(weights @ images, maps, a), dtype=object)
    require(np.array_equal(alt, weights @ comm), "direct commutator")
    f = images @ comm.T
    f = (Q0 * (f + f.T) + 160 * n) // (320 * n)
    require(
        3 * eta * Q0 / 2 + Q(1, 2) <= 3 and sum(a) * eta * Q0 / 40 + Q(1, 2) <= 19, "trial error"
    )
    require(all(type(x) is int for z in (d, f) for x in z.flat), "unbounded arithmetic")
    return d, f


def constants(d, f, a):
    """Enclose G=(D+11^T)^-1-JJ^T/W^2 and R=GFG in maximum row sum norm."""
    ident = np.eye(M, dtype=object)
    target = d + Q0  # add the all-ones matrix times Q0
    h = 10**12
    guess = np.linalg.inv(target.astype(float) / Q0) * h
    z = np.array([[round(float(x)) for x in row] for row in guess], dtype=object)
    z = (2 * h * Q0 * ident - z @ target) @ z
    h *= h * Q0
    z = z + z.T
    h *= 2
    residual = Q(inf_norm(h * Q0 * ident - z @ target) + 3 * M * inf_norm(z), h * Q0)
    require(0 <= residual < Q("1e-9"), "inverse")
    eg = residual / (1 - residual) * Q(inf_norm(z), h)
    u = sum(a)
    g = z * u**2 - h * np.outer(np.array(a, dtype=object), np.array(a, dtype=object))
    t = h * u**2
    r = g @ f @ g
    ng = Q(inf_norm(g), t)
    er = eg * (2 * ng + eg) * Q(inf_norm(f), Q0) + (ng + eg) ** 2 * Q(19 * M, Q0)
    require(all(type(x) is int for x in r.flat) and np.array_equal(r, r.T), "exact symmetry")

    def pair(x, denom, err):
        return upper(Q(abs(x).sum(), denom) + M * err), upper(Q(max(x.diagonal()), denom) + err)

    mg, dg = pair(g, t, eg)
    mr, dr = pair(r, t * t * Q0, er)
    print(
        "  G,R error norms below",
        f"{float(upper(eg, 10**9)):.9f}",
        f"{float(upper(er, 10**9)):.9f}",
    )
    print("  M_G,d_G,M_R,d_R <=", *(f"{float(x):.4f}" for x in (mg, dg, mr, dr)))
    return (mg, dg, mr, dr), g[:, 0]


def bounds(mg, dg, mr, dr, kappa, eps=EPS):
    """Normalized coefficient sum W. kappa is total energy excess, not per site."""
    # tau^2 <= (eps*tau + kappa) * (M_R + tau M_G).
    a = 1 - eps * mg
    b = eps * mr + kappa * mg
    c = kappa * mr
    require(a > 0 and b > 0 and c >= 0, "quadratic")
    t = upper((b + sqrt_upper(b * b + 4 * a * c, 18)) / (2 * a), 10**12)
    require(a * t * t - b * t - c > 0, "positive root")
    maximum = sqrt_upper((eps * t + kappa) * (dr + t * dg))
    return t, maximum


def near_example(d, column, gap):
    """Keep the original state. Change J_01 by 0.0008, compensating on other bonds."""
    scale = 10**10
    coeff = np.array([round(Q(8000000 * x, column[0])) for x in column], dtype=object)
    coeff[-1] -= sum(coeff)
    require(sum(coeff) == 0 and coeff[0] == max(abs(coeff)) == 8000000, "normalized example")
    tau = Q(sum(abs(coeff)), scale)
    var = Q(coeff @ d @ coeff + 3 * sum(abs(coeff)) ** 2, Q0 * scale**2)
    require(0 < tau < gap and 0 < var < Q("1e-8") * (gap - tau), "Temple example")
    print("  near-state change in units of 1e-10:", list(coeff))
    print(
        f"  L1={float(tau):.10f}, max=0.0008, excess<={float(upper(var / (gap - tau), 10**13)):.13f}"
    )


def certify(v, a, maps, eta, cut, rho):
    d, f = trial_matrices(v, a, maps, eta)
    values, column = constants(d, f, a)
    gap = cut - rho
    require(gap > 0, "reference gap")
    mg = values[0]
    r = sqrt_upper(EPS * mg)
    # Any nonzero exact-ground-state candidate must have positive sum.
    require(-cut > Q(sum(a), 100) and (1 - r) / 5 - 3 * r / 4 - EPS > 0, "sum sign")
    print(f"  initial L1 ratio < {float(r):.12f} (exact ground state)")
    for e, k in [("5e-13", "0"), ("1e-8", "0"), ("1e-8", "1e-10"), ("1e-8", "1e-8")]:
        eps = Q(e) + Q("5e-13")
        tau, worst = bounds(*values, Q(k), eps)
        if Q(k) == 0:
            # Eigenstate identity applied to each pure ground component.
            for _ in range(3):
                factor = (gap + 2 * tau) / (2 * gap + 2 * tau)
                tau, worst = bounds(*values, Q(0), eps * factor)
            require(worst < Q("0.0008"), "separation from near example")
        else:
            require(worst > Q("0.0008") or Q(k) < Q("1e-8"), "near example inside bound")
        print(f"  CSV tol={e}, excess<={k}: L1<={float(tau):.12f}, max<={float(worst):.12f}")
    near_example(d, column, gap)
