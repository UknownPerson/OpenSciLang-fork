"""Shape derivative of the original energy integral at s>0.
Material branches continued to mapped Gauss points, angular variation before expansion.
Independent of reduced interface formula. Uses the same radial eigenfunctions.
dainuofei, CC BY 4.0.
"""

import modes
import numpy as np
from numpy.polynomial.legendre import Legendre, legder, leggauss, legvander

R, rc, G = modes.R, modes.CMB / modes.R, modes.G4


def P(l, x):
    p = Legendre.basis(l)
    return p(x), -np.sqrt(1 - x * x) * p.deriv()(x), (1 - x * x) * p.deriv(2)(x) - x * p.deriv()(x)


def compute(o, s, move=0.003, level=2):
    """Zonal P_s interface deformation, peak move in km on each side."""
    m = o.mesh
    x, wx = leggauss(56)
    cot = x / np.sqrt(1 - x**2)
    Y, yt, ytt = P(int(o.name.split("S")[1]), x)
    Z, zt, ztt = P(s, x)
    gaunt = (Y * Y * Z) @ wx
    r = m.r
    idx = np.searchsorted(r, rc)
    ne = m.nq
    rr = r.reshape(-1, ne)
    half = (rr[:, -1] - rr[:, 0]) / (m.xx[-1] - m.xx[0])
    centers = (rr[:, -1] + rr[:, 0]) / 2
    a = centers[idx // ne - level] - half[idx // ne - level]
    b = centers[idx // ne + level - 1] + half[idx // ne + level - 1]
    left = r < rc
    z = (r - rc) / np.where(left, rc - a, b - rc)
    f = np.where(abs(z) < 1, (1 - z * z) ** 2, 0.0)
    df = np.where(abs(z) < 1, -4 * z * (1 - z * z) / np.where(left, rc - a, b - rc), 0.0)
    MV = np.linalg.inv(legvander(m.xx, ne - 1))
    DM = legvander(m.xx, ne - 2) @ legder(MV, axis=0)

    def derive(A):
        return ((A.reshape(-1, ne) @ DM.T) / half[:, None]).ravel()

    # density jump from the two one-sided values in the published PREM table
    end = modes.interp(m.xx, [-1, 1])
    rhojump = end[1] @ m.rho[idx - ne : idx] - end[0] @ m.rho[idx : idx + ne]
    assert abs(rhojump - (9.90344 - 5.56646)) < 1e-9
    n = np.where(r < rc, s, -s - 1)
    psi = -G * rc * rhojump / (2 * s + 1) * (r / rc) ** n
    psi1 = n * psi / r
    psi2 = n * (n - 1) * psi / r**2
    g = m.g
    g1 = G * m.rho - 2 * g / r
    g2 = G * derive(m.rho) - 2 * g1 / r + 2 * g / r**2
    U, dU, V, dV, p, dp = [u[:, None] for u in (o.U, o.dU, o.V, o.dV, o.P, o.dP)]
    mats = [o.A, o.C, o.F, o.L, o.N, m.rho]
    dm = [derive(u)[:, None] for u in mats]
    f, df, psi, psi1, psi2, g, g1, g2 = [u[:, None] for u in (f, df, psi, psi1, psi2, g, g1, g2)]

    def energy(eps):
        shift = eps * f * Z
        slope = eps * f * zt
        jac = 1 + eps * df * Z
        rad = r[:, None] + shift
        A, C, F, L, N, rho = [q[:, None] + shift * d for q, d in zip(mats, dm)]
        # Correct the radial displacement for the tilted normal on a slip boundary.
        ur = U * Y + V * yt * slope / rad
        ut = V * yt
        # Differentiate at fixed physical radial coordinate, accounting for the map.
        u_R = (
            dU * Y + eps * (df * V + f * dV) * yt * zt / rad - jac * V * yt * slope / rad**2
        ) / jac
        t_R = dV * yt / jac
        u_T = (
            U * yt
            + eps * f * V * (ytt * zt + yt * ztt) / rad
            - V * yt * slope**2 / rad**2
            - slope * u_R
        )
        t_T = V * ytt - slope * t_R
        pr = dp * Y / jac
        pt = p * yt - slope * pr
        rr = u_R
        tt = (ur + t_T) / rad
        pp = (ur + ut * cot) / rad
        tr = t_R + (u_T - ut) / rad
        elastic = (
            C * rr**2
            + 2 * F * rr * (tt + pp)
            + (A - N) * (tt + pp) ** 2
            + N * (tt - pp) ** 2
            + L * tr**2
        )
        div = rr + tt + pp
        ar = ur * (u_R - div) + ut * (u_T - ut) / rad
        at = ur * t_R + ut * (tt - div)
        gr = g + shift * g1 + eps * psi1 * Z
        gt = eps * psi * zt / rad
        hrr = g1 + shift * g2 + eps * psi2 * Z
        hrt = eps * (psi1 - psi / rad) * zt / rad
        htt = gr / rad + eps * psi * ztt / rad**2
        grav = ur**2 * hrr + 2 * ur * ut * hrt + ut**2 * htt + ar * gr + at * gt
        dyn = 2 * (ur * pr + ut * pt / rad) - o.e * (ur**2 + ut**2)
        total = elastic + rho * (grav + dyn) + (pr**2 + (pt / rad) ** 2) / G
        return total * jac * rad**2

    v = (energy(move / R) - energy(-move / R)) / (2 * move)
    result = o.f / (2 * o.e * o.norm) * (m.w @ (v @ wx)) / gaunt
    return result


def verify(q, fine, obs):
    err = []
    for o in q.sol:
        for s in [0, *obs[o.name]]:
            target = modes.kernels(o, s)[1]
            err.append(
                [
                    abs(compute(o, s, move, level) / target - 1)
                    for move, level in ((0.003, 2), (0.01, 4))
                ]
            )
    print(
        "Zonal CMB deformation, count and max relative errors at .003 and .01 km",
        len(err),
        np.max(err, axis=0),
    )
    assert np.max(err) < 1e-4
    o = fine.sol[-1]
    assert o.name == "3S26"
    ratio = compute(o, 4) / modes.kernels(o, 4)[1]
    print("30 km mesh, 3S26, s=4, relative error", abs(ratio - 1))
    assert abs(ratio - 1) < 1e-5
