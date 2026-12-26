"""PREM free oscillations and self-coupling. dainuofei, CC BY 4.0.
Radial equations use r/R, velocities in 10 km/s and density in g/cm³.
Mode displacements are U Y_lm e_r + V grad_1(Y_lm), potential P Y_lm.
"""

from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from numpy import pi, sqrt
from numpy.polynomial import legendre
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

R = 6371.0
CMB = 3480.0
TIME = R / 10.0
G4 = 4 * pi * 6.6723e-8 * TIME**2
OMEGA = 2 * pi * TIME * 1e-6
# Shift-invert search centres only (microhertz). Not data for the fit.
SEEDS = dict(
    zip(
        ("1S11", "1S12", "1S13", "1S14", "2S15", "2S16", "2S17", "2S25", "3S26"),
        (2350, 2560, 2770, 2980, 3240, 3440, 3660, 5400, 5620),
        strict=True,
    )
)
CUTS = [0, 50, 91, 100, 150, 191, 200, 291, 391, 491, 582, 591, 891]


def interp(x, y):
    v = legendre.legvander(x, len(x) - 1)
    return legendre.legvander(y, len(x) - 1) @ np.linalg.inv(v)


def mesh(root, width=100, p=5, nq=9, move=0.0, extra=()):
    """Discontinuous materials, continuous U and potential, slip at liquid edges."""
    table = np.loadtxt(Path(root, "PREM_1s.csv"), delimiter=",")[::-1]
    edges = np.flatnonzero(np.diff(table[:, 0]) == 0) + 1
    layers = np.split(table, edges)
    xx, wt = legendre.leggauss(nq)
    j = np.arange(p + 1)
    xn = -np.cos(pi * j / p)
    fn = interp(xn, xx)
    df = legendre.legvander(xx, p - 1) @ legendre.legder(
        np.linalg.inv(legendre.legvander(xn, p)), axis=0
    )
    bounds = CMB + np.array(CUTS, dtype=float)
    bounds[0] += move
    bounds = np.unique(np.r_[bounds, list(extra)])
    points = []
    prop = []
    v_index = []
    v_end = -1
    was_solid = False
    for tab in layers:
        a, b = tab[[0, -1], 0]
        if a == CMB:
            a += move
        if b == CMB:
            b += move
        knots = np.r_[a, bounds[(bounds > a) & (bounds < b)], b]
        divisions = [
            np.linspace(c, d, int(np.ceil((d - c) / width)) + 1)[:-1] for c, d in pairwise(knots)
        ]
        grid = np.concatenate(divisions + [np.array([b])]) / R
        half = np.diff(grid)[:, None] / 2
        r = grid[:-1, None] + (1 + xx) * half
        points.append((r, half))
        prop.append(CubicSpline(tab[:, 0], tab[:, 2:])(r * R))
        solid = tab[0, 5] > 0
        for _ in range(len(half)):
            start = v_end + int(not (solid and was_solid))
            v_index.append(start + j)
            v_end = start + p
            was_solid = solid
    r, half = [np.vstack(seq) for seq in zip(*points, strict=True)]
    h = np.vstack(prop).reshape(-1, 8).T
    rho, _, _, _, _, eta, qmu, qk = h
    w = wt * half
    # Integrate d(r^2 g)/dr = G4 r^2 rho by a per-element indefinite integral
    c = legendre.legint(np.linalg.inv(legendre.legvander(xx, nq - 1)), lbnd=-1, axis=0)
    Q = legendre.legvander(xx, nq) @ c

    def primitive(y, reverse=False):
        z = y.reshape(r.shape)
        if reverse:
            # Integrate from the surface without subtracting two large values.
            return primitive_with_weights(z[::-1, ::-1], half[::-1])[::-1]
        return primitive_with_weights(z, half)

    def primitive_with_weights(z, delta):
        total = np.sum(z * wt * delta, axis=1)
        left = np.r_[0, np.cumsum(total)[:-1]]
        return (left[:, None] + (z @ Q.T) * delta).ravel()

    x = r.ravel()
    g = G4 * primitive(rho * x * x) / (x * x)
    u_index = j + p * np.arange(len(r))[:, None]
    vu = u_index.max() + 1
    idx = np.hstack([u_index, vu + np.array(v_index), vu + v_end + 1 + u_index])
    # Set U, V and potential to zero at the centre (l >= 2).
    omit = idx[0, :: p + 1]
    active = np.setdiff1d(np.arange(idx.max() + 1), omit)
    mat = np.zeros((len(r), nq, 3 * (p + 1)))

    def basis(k, deriv=False):
        z = mat.copy()
        z[:, :, k * (p + 1) : (k + 1) * (p + 1)] = df / half[:, :, None] if deriv else fn
        return z.reshape(x.size, -1)

    B = [basis(k, d) for k in range(3) for d in (False, True)]
    return SimpleNamespace(
        r=x,
        w=w.ravel(),
        rho=rho,
        g=g,
        prim=primitive,
        speed=h[1:5] / 10,
        eta=eta,
        qm=1 / np.where(qmu > 0, qmu, np.inf),
        qk=1 / qk,
        idx=idx,
        active=active,
        B=B,
        ne=len(r),
        nq=nq,
        xx=xx,
    )


def moduli(m, f):
    apv, aph, bsv, bsh = m.speed
    rho = m.rho
    a, c, love_l, n = [rho * v * v for v in (aph, apv, bsv, bsh)]
    F = m.eta * (a - 2 * love_l)
    fac = 2 * np.log(f * 1e-6) / pi
    shear = fac * m.qm
    bulk = fac * m.qk
    ratio = 4 / 3 * (2 * love_l + n) / (2 * a + c)
    P = bulk + ratio * (shear - bulk)
    FF = (P - 1.5 * ratio * shear) / (1 - 1.5 * ratio)
    return a * (1 + P), c * (1 + P), F * (1 + FF), love_l * (1 + shear), n * (1 + shear)


def mode(m, name, f=None, vel=(0, 0)):
    ell = int(name.split("S")[1])
    b = ell * (ell + 1)
    if f is None:
        f = SEEDS[name]
    a, c, F, L, N = moduli(m, f)
    eta = F / (a - 2 * L)
    a, c, L, N = [
        q * (1 + u) ** 2
        for q, u in zip((a, c, L, N), (vel[0], vel[0], vel[1], vel[1]), strict=True)
    ]
    F = eta * (a - 2 * L)
    r, w, rho, g = m.r, m.w, m.rho, m.g
    wr = w * r * r
    u, du, v, dv, phi, dp = m.B
    v, dv = v / sqrt(b), dv / sqrt(b)
    y = (2 * u - b * v) / r[:, None]
    z = dv + (u - v) / r[:, None]

    def matrix(terms):
        temp = np.zeros((m.ne, m.idx.shape[1], m.idx.shape[1]))
        for k, left, right in terms:
            ar = (left * (k * wr)[:, None]).reshape(m.ne, m.nq, -1)
            term = ar.transpose(0, 2, 1) @ right.reshape(ar.shape)
            temp += term
            if left is not right:
                temp += term.transpose(0, 2, 1)
        i, j = np.broadcast_arrays(m.idx[:, :, None], m.idx[:, None, :])
        full = coo_matrix((temp.ravel(), (i.ravel(), j.ravel()))).tocsc()
        return full[m.active, :][:, m.active]

    M = matrix([(rho, u, u), (rho * b, v, v)])
    K = matrix(
        [
            (c, du, du),
            (F, du, y),
            (a - N, y, y),
            (L * b, z, z),
            (N * b * (b - 2) / r**2, v, v),
            (rho * (G4 * rho - 4 * g / r), u, u),
            (rho * g * b / r, u, v),
            (rho, u, dp),
            (rho * b / r, v, phi),
            (1 / G4, dp, dp),
            (b / (G4 * r**2), phi, phi),
        ]
    )
    K[-1, -1] += (ell + 1) / G4
    shift = (f * OMEGA) ** 2
    E, V = eigsh(
        K,
        k=3,
        M=M,
        sigma=shift,
        which="LM",
        tol=1e-12,
        v0=np.sin(0.71 * np.arange(K.shape[0]) + 0.13),
    )
    i = np.argmin(abs(E - shift))
    sol = V[:, i]
    e = E[i]
    res = np.linalg.norm(K @ sol - e * (M @ sol)) / np.linalg.norm(K @ sol)
    coeff = np.zeros(m.idx.max() + 1)
    coeff[m.active] = sol
    coeff = coeff[m.idx]

    def eval_fn(A):
        return np.einsum("eqj,ej->eq", A.reshape(m.ne, m.nq, -1), coeff).ravel()

    U, dU, V, dV, P, dP = map(eval_fn, (u, du, v, dv, phi, dp))
    norm = np.sum(wr * rho * (U**2 + b * V**2))
    return SimpleNamespace(
        name=name,
        b=b,
        f=sqrt(e) / OMEGA,
        e=e,
        res=res,
        U=U,
        dU=dU,
        V=V,
        dV=dV,
        P=P,
        dP=dP,
        A=a,
        C=c,
        F=F,
        L=L,
        N=N,
        mesh=m,
        norm=norm,
        gap=np.sort(abs(sqrt(E) / OMEGA - sqrt(e) / OMEGA))[1],
    )


def kernels(o, s=2, hr=CMB):
    """VP, VS, density per fraction per km and interface response per km, in µHz.
    The volume measure r² and the cyclic frequency conversion are included.
    See README for the functional and the angular and gravitational reductions.
    """
    m = o.mesh
    a, c, F, L, N = o.A, o.C, o.F, o.L, o.N
    U, dU, V, dV, P, dP = o.U, o.dU, o.V, o.dV, o.P, o.dP
    b, e = o.b, o.e
    t = s * (s + 1)
    j = b - t / 2
    r, rho, g = m.r, m.rho, m.g
    Y = (2 * U - b * V) / r
    X = dV + (U - V) / r
    # Vp and Vs scaled keeping eta fixed at dispersed value.
    eta = F / (a - 2 * L)
    ep = c * dU**2 + 2 * eta * a * dU * Y + a * Y**2
    es = L * j * X**2 + N * ((2 * j * (j - 1) - b * b) * (V / r) ** 2 - Y**2) - 4 * eta * L * dU * Y
    dyn = 2 * (U * dP + j * V * P / r) - e * (U**2 + j * V**2)
    stat = G4 * rho * U**2 + g * ((j + b) * U * V - 4 * U**2) / r
    # equilibrium gravity Green function after Poisson elimination of p''
    A = rho * ((2 * b + t / 2) * U * V - 4 * U**2) / r
    D = t * rho * (U**2 - 1.5 * U * V + b * V**2 + 0.5 * r * (U * dV - V * dU)) / r**2
    lo = (s * A / r + D) * r ** (s + 2)
    hi = (-(s + 1) * A / r + D) * r ** (1 - s)
    grav = -G4 / (2 * s + 1) * (m.prim(lo) / r ** (s + 1) + r**s * (m.prim(hi, True)))
    dens = ep + es + rho * (dyn + stat + G4 * rho * U**2 + grav)
    scale = o.f / (2 * e * o.norm)
    # Moving interface, plus for an outward displacement.
    tr = c * dU + F * Y
    slip = hr in (CMB, 6368.0, 1221.5)
    shear = 0.0 if slip else L * X * j * dV
    tilt = t / 2 * V / r if slip else 0.0
    # Cancel continuous square of total potential traction.
    E = dens
    jumpterm = E - 2 * (tr * (dU - tilt) + shear)
    i = np.count_nonzero(r < hr / R)
    ends = interp(m.xx, [-1, 1])

    def jump(v):
        lower = ends[1] @ v[i - m.nq : i]
        upper = 0.0 if hr == R else ends[0] @ v[i : i + m.nq]
        return lower - upper

    H = scale * (hr / R) ** 2 * jump(jumpterm) / R
    return np.stack([2 * ep, 2 * es, dens]) * scale * r * r / R, H


def solve(m, name):
    f = SEEDS[name]
    for _ in range(5):
        o = mode(m, name, f)
        if abs(o.f - f) < 1e-6:
            if abs(o.f - SEEDS[name]) > 12 or o.gap < 20 or o.res > 2e-7 or abs(o.norm - 1) > 1e-7:
                raise ArithmeticError(f"Check branch and convergence for {name}")
            return o
        f = o.f
    raise ArithmeticError("Dispersion iteration did not converge")
