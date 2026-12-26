"""Independent numerical checks on the PREM derivatives. dainuofei, CC BY 4.0."""

from copy import copy

import numpy as np
import response
import shape
from modes import CMB, G4, R, kernels, mesh, mode
from numpy.polynomial.legendre import Legendre, leggauss


def angular_integral(o, degree):
    """Direct trial-energy derivative, zonal harmonics, 191-km shell.

    No reduced angular products or adjoint gravity integration from kernels().
    Legendre amplitudes need not be normalized because we divide by the Gaunt integral.
    """
    x, w = leggauss(64)
    sine = np.sqrt(1 - x * x)
    cot = x / sine

    def polar(ell):
        poly = Legendre.basis(ell)
        return (
            poly(x),
            -sine * poly.deriv()(x),
            (1 - x * x) * poly.deriv(2)(x) - x * poly.deriv()(x),
        )

    Y, Yt, Ytt = polar(int(o.name.split("S")[1]))
    Z, Zt, Ztt = polar(degree)
    gaunt = w @ (Y * Y * Z)
    assert abs(gaunt) > 1e-6
    m = o.mesh
    h = m.r * R - CMB
    shell = (h > 0) & (h < 191)
    s = degree
    # Forward static potential of the prescribed density, before taking its
    # radial and angular derivatives. Regular at zero and decaying at infinity.
    src = -G4 / (2 * s + 1) * m.rho * shell
    inner = m.prim(src * m.r ** (s + 2)) / m.r ** (s + 1)
    outer = m.prim(src * m.r ** (1 - s), True) * m.r**s
    pot = inner + outer
    dp = (-(s + 1) * inner + s * outer) / m.r
    ddp = G4 * m.rho * shell - 2 * dp / m.r + s * (s + 1) * pot / m.r**2
    r, rho, g, pot, dp, ddp = [v[:, None] for v in (m.r, m.rho, m.g, pot, dp, ddp)]
    U, du, V, dv, P, dP = [v[:, None] for v in (o.U, o.dU, o.V, o.dV, o.P, o.dP)]
    A, C, F, L, N = [v[:, None] for v in (o.A, o.C, o.F, o.L, o.N)]
    ur, ut = U * Y, V * Yt
    rr = du * Y
    tt = (ur + V * Ytt) / r
    pp = (ur + cot * ut) / r
    gamma = dv * Yt + (U - V) * Yt / r
    eta = F / (A - 2 * L)
    ep = C * rr**2 + 2 * eta * A * rr * (tt + pp) + A * (tt + pp) ** 2
    es = -4 * eta * L * rr * (tt + pp) + N * ((tt - pp) ** 2 - (tt + pp) ** 2) + L * gamma**2
    div = rr + tt + pp
    ar = ur * rr + ut * (U * Yt - ut) / r - ur * div
    at = ur * dv * Yt + ut * tt - ut * div
    local = (
        ep
        + es
        + rho
        * (
            (G4 * rho - 2 * g / r) * ur**2
            + g / r * ut**2
            + ar * g
            + 2 * (ur * dP * Y + ut * P * Yt / r)
            - o.e * (ur**2 + ut**2)
        )
    )
    grav = rho * (
        ur**2 * ddp * Z
        + 2 * ur * ut * (dp - pot / r) * Zt / r
        + ut**2 * (dp * Z + pot * Ztt / r) / r
        + ar * dp * Z
        + at * pot * Zt / r
    )
    fields = [f * Z * shell[:, None] for f in (2 * ep, 2 * es, local)]
    fields[2] += grav
    scale = o.f / (2 * o.e * o.norm)
    integrated = np.array([(m.w * m.r**2) @ (field @ w) for field in fields])
    return integrated * scale / gaunt


def finite_difference(q, root, eps=1e-4, move=0.01):
    """Re-solve the uniform (s=0) problem with fixed dispersion, including gravity."""
    db, m = q.db, q.m
    shell = (q.h > 0) & (q.h < 391)
    sides = []
    for sign in (-1, 1):
        changed = copy(m)
        changed.rho = m.rho * (1 + sign * eps * shell)
        changed.g = G4 * m.prim(changed.rho * m.r**2) / m.r**2
        shifted = mesh(root, 60, move=sign * move, extra=R - np.r_[db.edges, 400, 670, 1000, 2000])
        u = sign * eps * shell
        sides.append(
            np.array(
                [
                    [
                        mode(m, o.name, o.f, (u, 0)).f,
                        mode(m, o.name, o.f, (0, u)).f,
                        mode(changed, o.name, o.f).f,
                        mode(shifted, o.name, o.f).f,
                    ]
                    for o in q.sol
                ]
            )
        )
    fd = (sides[1] - sides[0]) / (2 * np.array([eps, eps, eps, move]))
    target = []
    for o in q.sol:
        k, H = kernels(o, 0)
        target.append(np.r_[k @ (shell * m.w * R), H])
    rel = np.max(abs(fd / target - 1), axis=0)
    print("s=0 central difference, max relative errors VP VS rho CMB", rel)
    return rel


def audit(q, root, obs):
    shell = (q.h > 0) & (q.h < 191)
    rel = []
    for o in q.sol:
        for s in obs[o.name]:
            calc = kernels(o, s)[0] @ (shell * q.m.w * R)
            direct = angular_integral(o, s)
            rel.append(abs(direct / calc - 1))
    rel = np.max(rel, axis=0)
    print("Zonal integration, max relative errors VP VS rho", rel)
    fd = finite_difference(q, root)
    fine = response.assemble(root, q.db, obs, width=30)
    shape.verify(q, fine, obs)
    mask = response.regions(q.db)["union"]
    a, b = (response.signals(g, mask) for g in (q, fine))
    err = np.array(
        [
            max(abs(i.f - j.f) for i, j in zip(q.sol, fine.sol, strict=True)),
            max(abs(q.H - fine.H)),
            max(np.max(abs(a[d] - b[d]) / q.err) for d in a),
        ]
    )
    print("60 to 30 km mesh: max |df| µHz, |dH| µHz/km, |db|/error", err)
    assert np.max(rel) < 1e-5 and np.max(fd) < 1e-4 and np.max(err) < 1e-4
