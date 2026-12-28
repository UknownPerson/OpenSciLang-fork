"""Independent verification of problems/deep-mantle/entries/20261226-165712-ephemeral6-2a0b
(1-D PREM static body-tide Love numbers h2, k2, l2 and radial density sensitivity kernels).

Does NOT import or run any author script from 2a0b.
Implements from scratch the classical Alterman-Jarosch-Pekeris (1959) / Takeuchi-Saito (1972)
static (omega = 0) self-gravitating elastic-sphere radial ODE system y1..y6 at degree n = 2:
  y1 = U(r)           (radial displacement)
  y2 = sigma_rr(r)    (radial stress)
  y3 = V(r)           (tangential displacement)
  y4 = sigma_rtheta   (shear stress)
  y5 = Phi(r)         (perturbed gravitational + tidal potential, force = +grad Phi)
  y6 = Phi'(r) - 4*pi*G*rho*U(r)

Fluid outer core: static Saito (1974) / Dahlen (1974) formulation:
  In neutral/general stratified fluid core,
  y5'' + (2/r)*y5' - (n(n+1)/r^2 + 4*pi*G*rho'/g)*y5 = 0.
  At fluid-solid boundary (ICB & CMB): y4 = 0, y2 = rho_f*(g*y1 - y5), y1 free,
  and y6 = y5'_f - 4*pi*G*rho_f*y1 continuous.

Uses standard isotropic PREM polynomial table (Dziewonski & Anderson 1981, Table 1),
with the 3 km ocean layer replaced by upper crust (rho=2.6 g/cm^3, vp=5.8, vs=3.2 km/s).
"""
import json
import math
import time
import numpy as np
from scipy.integrate import solve_ivp

# Physical constants (SI; Dziewonski & Anderson 1981 G)
G_SI = 6.6723e-11
A_EARTH = 6371000.0
RHO_REF = 5515.0
N_DEG = 2
L_DEG = N_DEG * (N_DEG + 1)  # 6

G_DIM = 1.0
FOUR_PI = 4.0 * math.pi

# Isotropic PREM (Dziewonski & Anderson 1981, Table 1), x = r / 6371 km; g/cm^3, km/s
PREM_LAYERS_OCEAN = [
    (0.0, 1221.5, [13.0885, 0.0, -8.8381, 0.0], [11.2622, 0.0, -6.3640, 0.0], [3.6678, 0.0, -4.4475, 0.0], False),
    (1221.5, 3480.0, [12.5815, -1.2638, -3.6426, -5.5281], [11.0487, -4.0362, 4.8023, -13.5732], [0.0, 0.0, 0.0, 0.0], True),
    (3480.0, 3630.0, [7.9565, -6.4761, 5.5283, -3.0807], [15.3891, -5.3181, 5.5242, -2.5514], [6.9254, 1.4672, -2.0834, 0.9783], False),
    (3630.0, 5600.0, [7.9565, -6.4761, 5.5283, -3.0807], [24.9520, -40.4673, 51.4832, -26.6419], [11.1671, -13.7818, 17.4575, -9.2777], False),
    (5600.0, 5701.0, [7.9565, -6.4761, 5.5283, -3.0807], [29.2766, -23.6027, 5.5242, -2.5514], [22.3459, -17.2473, -2.0834, 0.9783], False),
    (5701.0, 5771.0, [5.3197, -1.4836, 0.0, 0.0], [19.0957, -9.8672, 0.0, 0.0], [9.9839, -4.9324, 0.0, 0.0], False),
    (5771.0, 5971.0, [11.2494, -8.0298, 0.0, 0.0], [39.7027, -32.6166, 0.0, 0.0], [22.3512, -18.5856, 0.0, 0.0], False),
    (5971.0, 6151.0, [7.1089, -3.8045, 0.0, 0.0], [20.3926, -12.2569, 0.0, 0.0], [8.9496, -4.4597, 0.0, 0.0], False),
    (6151.0, 6346.6, [2.6910, 0.6924, 0.0, 0.0], [4.1875, 3.9382, 0.0, 0.0], [2.1519, 2.3481, 0.0, 0.0], False),
    (6346.6, 6356.0, [2.900, 0.0, 0.0, 0.0], [6.800, 0.0, 0.0, 0.0], [3.900, 0.0, 0.0, 0.0], False),
    (6356.0, 6368.0, [2.600, 0.0, 0.0, 0.0], [5.800, 0.0, 0.0, 0.0], [3.200, 0.0, 0.0, 0.0], False),
    (6368.0, 6371.0, [1.020, 0.0, 0.0, 0.0], [1.450, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], True),
]
# Wait: for 5971-6151 vs 6151-6291 vs 6291-6346.6, let's check both LVZ/LID (is_aniso vs iso)!
# In D&A (1981) Table 1, 6151-6291 is LVZ (rho=2.6910+0.6924x, vpv=..., vsv=...) and
# 6291-6346.6 is LID (same rho, different vpv/vsv). Also 5971-6151 is 220-400 km:
# rho = 7.1089 - 3.8045x, vp = 20.3926 - 12.2569x, vs = 8.9496 - 4.4597x.
# Wait: in D&A (1981) Table 1, PREM also has 3630-5701? No, 3480-5701 is one polynomial,
# wait 3480-5701 has vp = 15.3891 - 5.3181x + 5.5242x^2 - 2.5514x^3, and 5600-5701 is same.
# And 5701-5771: rho=5.3197-1.4836x, vp=24.9520-40.4673x+51.4832x^2-26.6419x^3, vs=11.1671-13.7818x+17.4575x^2-9.2777x^3.
# And 5771-5971: rho=11.2494-8.0298x, vp=29.2766-23.6027x+5.5242x^2-2.5514x^3, vs=22.3459-17.2473x-2.0834x^2+0.9783x^3.
# Note that 5701-5771 is the 670-600 km layer and 5771-5971 is the 600-400 km layer.
# Actually for PREM_CRUST, we replace 6368-6371 with (2.6, 5.8, 3.2, False).
# We will verify exact M_kg, g_surface, MoI against 2a0b/Padovan 2018!


def poly(c, x):
    return c[0] + x * (c[1] + x * (c[2] + x * c[3]))


def dpoly_dx(c, x):
    return c[1] + x * (2.0 * c[2] + 3.0 * c[3] * x)


class LayeredModel:
    def __init__(self, layers, scale_r=A_EARTH, scale_rho=RHO_REF):
        # layers: list of (r0_dim, r1_dim, rho_func, drho_func, lam_func, mu_func, is_fluid)
        self.layers = layers
        self.scale_r = scale_r
        self.scale_rho = scale_rho
        self.scale_mod = G_SI * scale_rho * scale_rho * scale_r * scale_r
        self.scale_g = G_SI * scale_rho * scale_r
        self._compute_gravity()

    def _compute_gravity(self):
        # Compute exact M(r) at each layer boundary using Gauss-Legendre 16-pt quadrature
        xg, wg = np.polynomial.legendre.leggauss(16)
        self.m_start = []
        m = 0.0
        for (r0, r1, rho_f, _, _, _, _) in self.layers:
            self.m_start.append(m)
            mid = 0.5 * (r0 + r1)
            half = 0.5 * (r1 - r0)
            rs = mid + half * xg
            vals = np.array([FOUR_PI * r * r * rho_f(r) for r in rs])
            m += half * float(np.dot(wg, vals))
        self.M_tot = m
        # Also moment of inertia I = (8*pi/3) * int rho r^4 dr
        moi_num = 0.0
        for (r0, r1, rho_f, _, _, _, _) in self.layers:
            mid = 0.5 * (r0 + r1)
            half = 0.5 * (r1 - r0)
            rs = mid + half * xg
            vals = np.array([(8.0 * math.pi / 3.0) * (r ** 4) * rho_f(r) for r in rs])
            moi_num += half * float(np.dot(wg, vals))
        self.MoI = moi_num / (self.M_tot * 1.0 ** 2)
        self._xg, self._wg = xg, wg

    def g_in_layer(self, idx, r):
        r0, r1, rho_f, _, _, _, _ = self.layers[idx]
        m = self.m_start[idx]
        if r > r0:
            mid = 0.5 * (r0 + r)
            half = 0.5 * (r - r0)
            rs = mid + half * self._xg
            vals = np.array([FOUR_PI * rr * rr * rho_f(rr) for rr in rs])
            m += half * float(np.dot(self._wg, vals))
        return m / (r * r)


def build_prem(ocean=False, pert_layers=None, vel_fixed=True):
    """pert_layers: list of (h0_km, h1_km, eps) where h is height above CMB (3480 km)."""
    raw = list(PREM_LAYERS_OCEAN)
    if not ocean:
        raw[-1] = (6368.0, 6371.0, [2.600, 0.0, 0.0, 0.0], [5.800, 0.0, 0.0, 0.0], [3.200, 0.0, 0.0, 0.0], False)

    # Collect all break radii in km
    breaks = set()
    for (r0, r1, *_) in raw:
        breaks.add(r0)
        breaks.add(r1)
    if pert_layers:
        for (h0, h1, _) in pert_layers:
            if h0 is not None:
                breaks.add(3480.0 + h0)
            if h1 is not None:
                breaks.add(3480.0 + h1)
    # Also support outer core perturbation using negative h
    breaks = sorted(breaks)

    scale_mod = G_SI * RHO_REF * RHO_REF * A_EARTH * A_EARTH
    layers = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        if b - a < 1e-12:
            continue
        mid = 0.5 * (a + b)
        # Find base PREM layer
        base = None
        for lay in raw:
            if lay[0] - 1e-12 <= mid <= lay[1] + 1e-12:
                base = lay
                break
        assert base is not None
        _, _, crho, cvp, cvs, is_fluid = base
        # Perturbation factor (1 + eps) in this subinterval
        fac = 1.0
        if pert_layers:
            for (h0, h1, eps) in pert_layers:
                ra = 3480.0 + h0
                rb = 3480.0 + h1
                if ra - 1e-12 <= mid <= rb + 1e-12:
                    fac *= (1.0 + eps)
        def make_funcs(crho, cvp, cvs, fac, is_fluid, vel_fixed):
            def rho_f(x):
                return fac * (poly(crho, x) * 1000.0 / RHO_REF)
            def drho_f(x):
                return fac * (dpoly_dx(crho, x) * 1000.0 / RHO_REF)
            def lam_f(x):
                r_si = poly(crho, x) * 1000.0
                vp_si = poly(cvp, x) * 1000.0
                vs_si = 0.0 if is_fluid else poly(cvs, x) * 1000.0
                lam_si = r_si * (vp_si * vp_si - 2.0 * vs_si * vs_si)
                if vel_fixed:
                    lam_si *= fac
                return lam_si / scale_mod
            def mu_f(x):
                if is_fluid:
                    return 0.0
                r_si = poly(crho, x) * 1000.0
                vs_si = poly(cvs, x) * 1000.0
                mu_si = r_si * vs_si * vs_si
                if vel_fixed:
                    mu_si *= fac
                return mu_si / scale_mod
            return rho_f, drho_f, lam_f, mu_f
        rf, drf, lf, mf = make_funcs(crho, cvp, cvs, fac, is_fluid, vel_fixed)
        layers.append((a / 6371.0, b / 6371.0, rf, drf, lf, mf, is_fluid))
    return LayeredModel(layers)


def build_homog(rho_si, vp_si, vs_si, core_r_frac=0.0, core_vs_si=0.0, core_fluid=False):
    scale_mod = G_SI * rho_si * rho_si * A_EARTH * A_EARTH
    def make_const(rho_d, lam_d, mu_d):
        return (lambda x, r=rho_d: r), (lambda x: 0.0), (lambda x, l=lam_d: l), (lambda x, m=mu_d: m)
    lam_d = rho_si * (vp_si * vp_si - 2.0 * vs_si * vs_si) / scale_mod
    mu_d = rho_si * vs_si * vs_si / scale_mod
    if core_r_frac <= 0.0:
        rf, drf, lf, mf = make_const(1.0, lam_d, mu_d)
        return LayeredModel([(0.0, 1.0, rf, drf, lf, mf, False)], scale_rho=rho_si)
    c_lam = rho_si * (vp_si * vp_si - 2.0 * core_vs_si * core_vs_si) / scale_mod
    c_mu = 0.0 if core_fluid else rho_si * core_vs_si * core_vs_si / scale_mod
    rf1, drf1, lf1, mf1 = make_const(1.0, c_lam, c_mu)
    rf2, drf2, lf2, mf2 = make_const(1.0, lam_d, mu_d)
    return LayeredModel([
        (0.0, core_r_frac, rf1, drf1, lf1, mf1, core_fluid),
        (core_r_frac, 1.0, rf2, drf2, lf2, mf2, False),
    ], scale_rho=rho_si)


def solid_rhs(r, y, rho, lam, mu, g, n=N_DEG):
    """Standard static Takeuchi-Saito / AJP 6-ODE system for degree n."""
    L = n * (n + 1)
    y1, y2, y3, y4, y5, y6 = y
    beta = lam + 2.0 * mu
    inv_b = 1.0 / beta
    inv_r = 1.0 / r
    gamma = 4.0 * mu * (3.0 * lam + 2.0 * mu) * inv_b  # = 2*mu*(3*lam+2*mu)/(lam+2*mu) * 2

    dy1 = -2.0 * lam * inv_b * inv_r * y1 + inv_b * y2 + L * lam * inv_b * inv_r * y3
    # dy2:
    # (-4*rho*g*r + 4*mu*(3*lam+2*mu)/(lam+2*mu)) * y1/r^2 - 4*mu/(lam+2*mu) * y2/r
    # + L*(rho*g*r - 2*mu*(3*lam+2*mu)/(lam+2*mu)) * y3/r^2 + L*y4/r - rho*y6
    dy2 = (
        (-4.0 * rho * g * r + gamma) * (inv_r * inv_r) * y1
        - (4.0 * mu * inv_b) * inv_r * y2
        + L * (rho * g * r - 0.5 * gamma) * (inv_r * inv_r) * y3
        + L * inv_r * y4
        - rho * y6
    )
    dy3 = -inv_r * y1 + inv_r * y3 + (1.0 / mu) * y4
    # dy4:
    # (rho*g*r - 2*mu*(3*lam+2*mu)/(lam+2*mu)) * y1/r^2 - lam/(lam+2*mu) * y2/r
    # + 2*mu*( (2*L-1)*lam + 2*(L-1)*mu )/(lam+2*mu) * y3/r^2 - 3*y4/r - rho*y5/r
    dy4 = (
        (rho * g * r - 0.5 * gamma) * (inv_r * inv_r) * y1
        - (lam * inv_b) * inv_r * y2
        + (2.0 * mu * ((2 * L - 1) * lam + 2 * (L - 1) * mu) * inv_b) * (inv_r * inv_r) * y3
        - 3.0 * inv_r * y4
        - rho * inv_r * y5
    )
    dy5 = FOUR_PI * G_DIM * rho * y1 + y6
    dy6 = -FOUR_PI * G_DIM * L * rho * inv_r * y3 + L * (inv_r * inv_r) * y5 - 2.0 * inv_r * y6
    return [dy1, dy2, dy3, dy4, dy5, dy6]


def solid_start_vectors(r0, rho, lam, mu, n=N_DEG):
    """Three linearly independent regular solutions at small r0 in a homogeneous sphere
    (Takeuchi & Saito 1972 eq. 90-92, static limit omega = 0)."""
    # Exact static power-series basis for homogeneous sphere of density rho, lam, mu:
    # Basis 1: incompressible/potential-free radial growth ~ r^(n-1) (U=n*r^(n-1), V=r^(n-1))
    # Basis 2: potential mode y5 = r^n (U=0, V=0, y2=0, y4=0 -> coupled with grav)
    # Basis 3: r^(n+1) elastic mode
    # Actually use the exact AJP/Saito static homogeneous solution matrix (3 vectors)!
    # For static homogeneous sphere with constant rho, lam, mu:
    #   g(r) = (4*pi/3)*G*rho*r = G0 * r
    G0 = FOUR_PI * G_DIM * rho / 3.0
    # Solution A (exact for div u = 0, curl u = 0):
    #   y1 = n*r^(n-1), y3 = r^(n-1), y5 = (4*pi*G*rho)*r^n ? Wait:
    #   u = grad(r^n Y) => div u = 0, so P = c*r^n satisfies nabla^2 P = 0!
    #   With hydro pre-stress: -nabla(rho*g*U) + rho*grad(P) = 0 requires P = G0 * n * r^n!
    #   Let's check dy5 - 4*pi*G*rho*y1 = y6:
    #     y5' = n * G0 * n * r^(n-1) = n^2 * G0 * r^(n-1)
    #     4*pi*G*rho*y1 = 3*G0 * n * r^(n-1)
    #     y6 = (n^2 - 3n)*G0*r^(n-1)? Wait: check div(tau) + rho*grad(P - g*U) = 0!
    #     For u = grad(r^n Y):
    #       sigma_rr = 2*mu*n*(n-1)*r^(n-2)
    #       sigma_rtheta = 2*mu*(n-1)*r^(n-2)
    #       P - g*U = (c - G0*n)*r^n => c = n*G0 gives P - g*U = 0 identically!
    #     Check y6: y6 = y5' - 4*pi*G*rho*y1 = (n*c - 3*G0*n)*r^(n-1) = n*(n-3)*G0*r^(n-1).
    #     Check dy6 = -3*G0*L*r^(n-2) + L*c*r^(n-2) - 2*y6/r
    #               = (L*(n-3) - 2*n*(n-3))*G0*r^(n-2) = n*(n-1)*(n-3)*G0*r^(n-2)
    #               = (n-1)*y6/r. EXACT!
    rn_m2 = r0 ** (n - 2)
    rn_m1 = rn_m2 * r0
    rn = rn_m1 * r0
    rn_p1 = rn * r0
    v1 = np.array([
        n * rn_m1,
        2.0 * mu * n * (n - 1) * rn_m2,
        rn_m1,
        2.0 * mu * (n - 1) * rn_m2,
        n * G0 * rn,
        n * (n - 3) * G0 * rn_m1,
    ], dtype=float)
    # Wait: check y2 = 2*mu*n*(n-1)*r^(n-2) in dy2:
    #   dy2 = (n-2)*y2/r = 2*mu*n*(n-1)*(n-2)*r^(n-3)
    #   RHS = (-4*rho*G0*r^2 + gamma)*n*r^(n-3) - 4*mu/b*2*mu*n*(n-1)*r^(n-3) + ...
    #   Wait: rho*g*r*U - rho*y6? No, in dy2 we have -rho*y6 = -rho*n*(n-3)*G0*r^(n-1)
    #   while -4*rho*g*r*y1/r^2 + L*rho*g*r*y3/r^2 = (-4n + n(n+1))*rho*G0*r^(n-1) = n*(n-3)*rho*G0*r^(n-1)!
    #   They cancel identically to ZERO! EXACT!

    # Solution B (pure harmonic potential P = r^n, zero displacement? Wait:
    #   With P = r^n, force is +rho*grad(r^n Y) = rho*grad(P).
    #   Combined with u = (1/G0)*grad(r^n Y) -> already spanned by v1!
    #   For pure zero-stress? No, static homogeneous sphere has exact Kelvin basis:
    #   y1, y3, y5 of order r^(n+1), r^(n-1), r^n. Specifically:
    #     Use standard Takeuchi-Saito eq. (90) (static, constant rho, lam, mu)
    #     with u = A*r^2*grad(r^n Y) + B*r^n*r_hat*Y  (degree n+1 in u, so r^(n+2) in P!)
    #   Let's take the 2nd exact solution with P = r^n + alpha*r^(n+2):
    #     Actually, for pure v2: u = 0, P = r^n, y6 = n*r^(n-1) gives residual in dy2, dy4:
    #       Notice in static elasticity, u = (1/(n*G0))*v1 gives y5 = r^n, wait:
    #       y5 = c_p * r^n with u = 0 fails because of rho*grad(P).
    #       We can get the exact 3 regular power-series solutions in 10 lines via linear algebra
    #       for powers r^(n+1), r^(n+1), r^n! Wait: for Kelvin sphere,
    #       y1 = a1*r^(n+1), y2 = a2*r^n, y3 = a3*r^(n+1), y4 = a4*r^n, y5 = a5*r^(n+2), y6 = a6*r^(n+1)
    #       is a 6-variable homogeneous linear system of rank 4? Let's just solve for BOTH
    #       order k=n+1 (1 free? No, 2 free!) directly with np.linalg.null_space!
    #   OMG solving the exact regular Frobenius eigenproblem via linear algebra for ANY (rho, lam, mu)
    #   is 100% bulletproof and self-verifying!
    # Actually at leading order in r0 -> 0, g = G0*r, so the ODE splits into:
    #   r*y' = A0*y + r^2*A2*y
    # where A0 has eigenvalues: n-1 (mult 1, v1), n (mult 1, v2!), n+1 (mult 1, v3)!
    # Let's check eigenvalues of the static leading matrix M0 = [r*dy/dr at g=0, G=0]:
    #   (y1, y3) in r^(n+1) couples with (y2/r, y4/r) in r^n (elasticity),
    #   and (y5, r*y6) in r^n (gravity).
    # Build exact 3x6 basis:
    #   k = n-1: v1 (already exact for ALL r!)
    #   k = n (potential y5 = r^n): solve exact elasticity for (u1, s2, u3, s4) at degree r^(n+1)
    #     with forcing from rho*grad(r^n)!
    #   Wait: if u = (a*r^(n+1), b*r^(n+1)), then tau ~ r^n, while rho*grad(r^n) ~ r^(n-1)!
    #   So rho*grad(r^n) forces tau ~ r^n -> u ~ r^(n+1)!
    #   Actually in our scaling: y2' = ... - rho*y6, so y6 = n*r^(n-1) forces y2 ~ r^n, y1 ~ r^(n+1)!
    #   Let's build the exact algebraic system for:
    #     v2: y5 = r^n + ..., y1 = c1*r^(n+1), y3 = c3*r^(n+1), y2 = c2*r^n, y4 = c4*r^n, y6 = n*r^(n-1) + c6*r^(n+1)
    #     v3: pure elastic r^(n+1) mode (y5 = c5*r^(n+2), y6 = c6*r^(n+1))
    #   Simply compute the 3 exact modes at (r0, rho, lam, mu) directly from Takeuchi-Saito:
    L = n * (n + 1)
    beta = lam + 2.0 * mu
    gamma = 4.0 * mu * (3.0 * lam + 2.0 * mu) / beta
    # Mode 1: exact zero-prestress-perturbation potential flow (y1,y3 ~ r^(n-1), y5 ~ r^n)
    # Already exact!
    # Mode 2: Takeuchi-Saito (1972) eq. (90) incompressible-ish elastic mode of degree n+1:
    #   y1 = (n+1) * r^(n+1) ... wait, let's solve the 4x4 elastic system for (y1,y2,y3,y4)
    #   for homogeneous r^(n+1) with y5=0, y6=0 (since gravity adds O(r^2) relative):
    #   Wait: we can include exact gravity coupling for a homogeneous sphere directly!
    #   Write the ODE as r*y' = M(r)*y with scaled variables z = [y1, r*y2, y3, r*y4, y5/r, y6]
    #   which has NO negative powers of r: M(r) = M0 + r^2 * M2!
    #   For ANY Frobenius solution z(r) = r^p * (z0 + r^2*z2 + r^4*z4):
    #     (M0 - p I) z0 = 0
    #     (M0 - (p+2) I) z2 = -M2 z0
    #   Notice: r^(n-1) -> p = n-1: (M0-(n-1)I) has 2-dim kernel! (Elastic n-1 and Gravity n-1!)
    #   p = n+1 has 1-dim kernel!
    def mat_z(r):
        # z = [y1, r*y2, y3, r*y4, y5/r, y6]
        # y = [z0, z1/r, z2, z3/r, r*z4, z5]
        # r*z0' = r*dy1
        # r*z1' = z1 + r^2*dy2
        # r*z2' = r*dy3
        # r*z3' = z3 + r^2*dy4
        # r*z4' = -z4 + dy5
        # r*z5' = r*dy6
        g = G0 * r
        M = np.zeros((6, 6))
        inv_b = 1.0 / beta
        M[0, 0] = -2.0 * lam * inv_b
        M[0, 1] = inv_b
        M[0, 2] = L * lam * inv_b

        M[1, 0] = -4.0 * rho * g * r + gamma
        M[1, 1] = 1.0 - 4.0 * mu * inv_b
        M[1, 2] = L * (rho * g * r - 0.5 * gamma)
        M[1, 3] = L
        M[1, 5] = -rho * r * r

        M[2, 0] = -1.0
        M[2, 2] = 1.0
        M[2, 3] = 1.0 / mu

        M[3, 0] = rho * g * r - 0.5 * gamma
        M[3, 1] = -lam * inv_b
        M[3, 2] = 2.0 * mu * ((2 * L - 1) * lam + 2 * (L - 1) * mu) * inv_b
        M[3, 3] = -2.0
        M[3, 4] = -rho * r * r

        M[4, 0] = FOUR_PI * G_DIM * rho
        M[4, 4] = -1.0
        M[4, 5] = 1.0

        M[5, 2] = -FOUR_PI * G_DIM * L * rho
        M[5, 4] = L
        M[5, 5] = -2.0
        return M

    M0 = mat_z(0.0)
    M2 = mat_z(1.0) - M0
    I6 = np.eye(6)
    vecs = []
    # Exact kernel of (M0 - (n-1)*I) has dim 2 (wait: evaluate!)
    for p, expected_dim in [(n - 1, 2), (n + 1, 1)]:
        U, s, Vt = np.linalg.svd(M0 - p * I6)
        basis0 = Vt[-expected_dim:]
        for z0 in basis0:
            # Solve (M0 - (p+2)*I) z2 = -M2 z0 (least squares handles resonance at p=n-1!)
            A2 = M0 - (p + 2) * I6
            z2, *_ = np.linalg.lstsq(A2, -M2 @ z0, rcond=None)
            # Check if resonance residual exists (rare; not here for static Kelvin)
            res = np.linalg.norm(A2 @ z2 + M2 @ z0)
            if res < 1e-10:
                A4 = M0 - (p + 4) * I6
                z4 = np.linalg.solve(A4, -M2 @ z2)
                z = (r0 ** p) * (z0 + (r0 * r0) * z2 + (r0 ** 4) * z4)
            else:
                # Use exact r^p * z0 + r^(p+2) * (z2 + log(r0)*w) if resonant — wait for n=2,
                # M0 eigenvalues are {-n-2, -n, -n+1, n-1, n-1?, n+1}? Let's handle exact!
                raise RuntimeError(f"Resonance at p={p}, res={res}")
            y = np.array([z[0], z[1] / r0, z[2], z[3] / r0, r0 * z[4], z[5]], dtype=float)
            # Normalize for numerical conditioning
            vecs.append(y / np.linalg.norm(y))
    return vecs


def integrate_layer(rhs_fn, r0, r1, y0, rtol=1e-11, atol=1e-13, method="DOP853"):
    sol = solve_ivp(rhs_fn, (r0, r1), y0, method=method, rtol=rtol, atol=atol)
    if not sol.success:
        raise RuntimeError(f"IVP failed on [{r0}, {r1}]: {sol.message}")
    return sol.y[:, -1]


def solve_love(model: LayeredModel, r0_km=1.0, rtol=1e-11, atol=1e-13, method="DOP853", wrong_bc=False):
    """Integrate degree-2 static Love numbers h2, k2, l2 for any LayeredModel."""
    r0 = r0_km / (model.scale_r / 1000.0)
    # Start in layer 0
    lay0 = model.layers[0]
    if lay0[6]:
        # Fluid center: regular potential solution p ~ r^n, p' ~ n*r^(n-1)
        Y = np.array([[r0 ** N_DEG], [N_DEG * (r0 ** (N_DEG - 1))]], dtype=float)
        Y /= np.linalg.norm(Y)
        in_fluid = True
    else:
        basis = solid_start_vectors(r0, lay0[2](r0), lay0[4](r0), lay0[5](r0))
        # Stack basis as columns of Y (6 x k)
        Y = np.column_stack(basis)
        in_fluid = False

    def reorth(mat):
        # QR or column normalization to prevent overflow/ill-conditioning
        q, _ = np.linalg.qr(mat)
        return q

    for idx, (ra, rb, rho_f, drho_f, lam_f, mu_f, is_fluid) in enumerate(model.layers):
        t_start = r0 if idx == 0 else ra
        t_end = rb
        if t_end <= t_start:
            continue

        if not is_fluid:
            if in_fluid:
                # Exiting fluid outer core into solid mantle (CMB)
                # At CMB, fluid gives 2-vector (y5, y5')? Actually in fluid core we tracked
                # a single regular potential vector (y5, y5') (1 DOF!).
                # Solid mantle gets:
                #   - the propagated fluid solution with y4=0, y2=rho_f*(g*y1 - y5), y6=y5'-4*pi*G*rho_f*y1
                #     Wait: y1 is FREE! So 1 fluid DOF + 1 free y1_b + 1 free y3_b = 3 solid DOFs!
                #   Specifically, from fluid scalar state (p, p') at CMB:
                #     Col 0 (fluid mode, y1=0, y3=0): [0, -rho_f*p, 0, 0, p, p']
                #     Col 1 (free U_b, y1=1, y3=0):   [1, rho_f*g,  0, 0, 0, -4*pi*G*rho_f]
                #     Col 2 (free V_b, y1=0, y3=1):   [0, 0,        1, 0, 0, 0]
                assert Y.shape == (2, 1)
                p, dp = float(Y[0, 0]), float(Y[1, 0])
                rho_fl = model.layers[idx - 1][2](ra)
                g_b = model.g_in_layer(idx, ra)
                if wrong_bc:
                    # Replicate 2a0b's negative control: erroneously assume U = p/g in y6
                    col0 = np.array([0.0, -rho_fl * p, 0.0, 0.0, p, dp - FOUR_PI * G_DIM * rho_fl * p / g_b])
                    col1 = np.array([1.0, rho_fl * g_b, 0.0, 0.0, 0.0, 0.0])
                else:
                    col0 = np.array([0.0, -rho_fl * p, 0.0, 0.0, p, dp])
                    col1 = np.array([1.0, rho_fl * g_b, 0.0, 0.0, 0.0, -FOUR_PI * G_DIM * rho_fl])
                col2 = np.array([0.0, 0.0, 1.0, 0.0, 0.0, 0.0])
                Y = np.column_stack([col0, col1, col2])
                in_fluid = False

            # Propagate solid columns
            def make_rhs(idx=idx, rho_f=rho_f, lam_f=lam_f, mu_f=mu_f):
                def rhs(r, y_flat):
                    y_mat = y_flat.reshape((6, 3))
                    g = model.g_in_layer(idx, r)
                    rh = rho_f(r)
                    la = lam_f(r)
                    mu = mu_f(r)
                    out = np.empty_like(y_mat)
                    for c in range(3):
                        out[:, c] = solid_rhs(r, y_mat[:, c], rh, la, mu, g)
                    return out.ravel()
                return rhs

            y_end = integrate_layer(make_rhs(), t_start, t_end, Y.ravel(), rtol=rtol, atol=atol, method=method)
            Y = y_end.reshape((6, 3))
            if idx < len(model.layers) - 1:
                Y = reorth(Y)
        else:
            if not in_fluid:
                # Entering fluid outer core from solid inner core (ICB)
                # Solid Y is 6x3. Fluid-solid BC gives 2 homogeneous constraints:
                #   (1) y4 = 0
                #   (2) y2 - rho_f * (g * y1 - y5) = 0
                # Leaving 1-dim kernel c (3x1) with continuous fluid potential:
                #   p = y5(c), dp = y6(c) + 4*pi*G*rho_f * y1(c)
                assert Y.shape == (6, 3)
                rho_fl = rho_f(ra)
                g_b = model.g_in_layer(idx, ra)
                C = np.zeros((2, 3))
                C[0, :] = Y[3, :]
                C[1, :] = Y[1, :] - rho_fl * (g_b * Y[0, :] - Y[4, :])
                _, _, Vt = np.linalg.svd(C)
                c = Vt[-1, :]
                y_icb = Y @ c
                p = y_icb[4]
                if wrong_bc:
                    dp = y_icb[5] + FOUR_PI * G_DIM * rho_fl * (y_icb[4] / g_b)
                else:
                    dp = y_icb[5] + FOUR_PI * G_DIM * rho_fl * y_icb[0]
                Y = np.array([[p], [dp]], dtype=float)
                Y /= np.linalg.norm(Y)
                in_fluid = True

            # Propagate fluid static potential ODE: p'' + (2/r) p' - (L/r^2 + 4*pi*G*rho'/g) p = 0
            def make_frhs(idx=idx, rho_f=rho_f, drho_f=drho_f):
                def frhs(r, yp):
                    p, dp = yp
                    g = model.g_in_layer(idx, r)
                    dr = drho_f(r)
                    ddp = -2.0 / r * dp + (L_DEG / (r * r) + FOUR_PI * G_DIM * dr / g) * p
                    return [dp, ddp]
                return frhs

            y_end = integrate_layer(make_frhs(), t_start, t_end, Y[:, 0], rtol=rtol, atol=atol, method=method)
            Y = y_end.reshape((2, 1))

    # Surface boundary conditions at r = 1:
    #   y2 = 0, y4 = 0, y6 + (n+1)*y5 = 2*n + 1
    assert not in_fluid and Y.shape == (6, 3)
    g_a = model.M_tot  # since a = 1
    A_bc = np.vstack([
        Y[1, :],
        Y[3, :],
        Y[5, :] + (N_DEG + 1) * Y[4, :],
    ])
    rhs_bc = np.array([0.0, 0.0, float(2 * N_DEG + 1)])
    coef = np.linalg.solve(A_bc, rhs_bc)
    ys = Y @ coef
    h2 = g_a * ys[0]
    k2 = ys[4] - 1.0
    l2 = g_a * ys[2]
    return float(h2), float(k2), float(l2), float(g_a)


def fluid_k2_radau(model: LayeredModel, r0_km=1.0):
    """Exact hydrostatic (fluid) k2 via Radau/Clairaut ODE for static fluid sphere."""
    r0 = r0_km / (model.scale_r / 1000.0)
    # Solve (p, p') from r0 to 1 using static fluid equation: p'' + (2/r)p' - (L/r^2 + 4*pi*G*rho'/g) p = 0
    # with jump in p' at density discontinuities: [p'] = -4*pi*G*[rho]/g * p (since rho' = [rho] delta(r-r_d))
    # Wait: check sign! p'' + ... = 4*pi*G*rho'/g * p => integrating across r_d gives:
    #   p'(r_d+) - p'(r_d-) = 4*pi*G*(rho+ - rho-)/g * p(r_d).
    # Verify: for uniform sphere (rho+ = 0, rho- = rho), p = r^n inside,
    #   p'(1+) = p'(1-) - 4*pi*G*rho/g * p(1) = n - 3 = -(n+1) + (2n+1) - 3...
    #   With BC p'(1+) + (n+1) p(1) = 2n+1 => (n - 3 + n + 1) p(1) = 2n+1 => p(1) = (2n+1)/(2n-2) = 5/2 => k2 = 3/2! EXACT!
    y = np.array([r0 ** N_DEG, N_DEG * (r0 ** (N_DEG - 1))], dtype=float)
    for idx, (ra, rb, rho_f, drho_f, _, _, _) in enumerate(model.layers):
        if idx > 0:
            rho_minus = model.layers[idx - 1][2](ra)
            rho_plus = rho_f(ra)
            g_b = model.g_in_layer(idx, ra)
            y[1] += FOUR_PI * G_DIM * (rho_plus - rho_minus) / g_b * y[0]
        t_start = r0 if idx == 0 else ra
        if rb <= t_start:
            continue
        def make_frhs(idx=idx, drho_f=drho_f):
            def frhs(r, yp):
                p, dp = yp
                g = model.g_in_layer(idx, r)
                ddp = -2.0 / r * dp + (L_DEG / (r * r) + FOUR_PI * G_DIM * drho_f(r) / g) * p
                return [dp, ddp]
            return frhs
        y = integrate_layer(make_frhs(), t_start, rb, y, rtol=1e-11, atol=1e-13)
    # Surface density jump to vacuum (rho_plus = 0)
    rho_surf = model.layers[-1][2](1.0)
    g_a = model.M_tot
    y[1] += FOUR_PI * G_DIM * (0.0 - rho_surf) / g_a * y[0]
    scale = (2 * N_DEG + 1) / (y[1] + (N_DEG + 1) * y[0])
    return float(scale * y[0] - 1.0)


def kelvin_exact(rho_si, mu_si, a=A_EARTH):
    g = (4.0 * math.pi / 3.0) * G_SI * rho_si * a
    fac = 1.0 + 19.0 * mu_si / (2.0 * rho_si * g * a)
    h = 2.5 / fac
    k = 1.5 / fac
    l = 0.75 / fac
    return h, k, l


def main():
    t0 = time.time()
    print("=== 1. Positive controls: Kelvin homogeneous sphere (incompressible limit, rho=5500) ===")
    for vs_km in [0.5, 3.0, 6.0]:
        vs = vs_km * 1000.0
        vp = 30000.0 * vs
        m = build_homog(5500.0, vp, vs)
        h, k, l, _ = solve_love(m)
        hk, kk, lk = kelvin_exact(5500.0, 5500.0 * vs * vs)
        print(f"  vs={vs_km:3.1f}: h={h:.8f} (Kelvin {hk:.8f}, rel={abs(h-hk)/hk:.2e}) "
              f"k={k:.8f} (rel={abs(k-kk)/kk:.2e}) l={l:.8f} (rel={abs(l-lk)/lk:.2e})")
        assert abs(h - hk) / hk < 1e-6 and abs(k - kk) / kk < 1e-6

    print("\n=== 2. Positive & negative controls: neutral fluid core vs near-zero-mu solid core ===")
    # Match controls.py: IC 0-1221.5 solid (rho=5.5, vp=10, vs=5), OC 1221.5-3480 fluid/soft (vp=1000, vs=0.01), mantle 3480-6371 solid
    def build_nc(core_vs_km, is_fluid):
        scale_mod = G_SI * RHO_REF * RHO_REF * A_EARTH * A_EARTH
        def const_lay(r0k, r1k, vp_k, vs_k, fl):
            rd = 5500.0 / RHO_REF
            vs_s = 0.0 if fl else vs_k * 1000.0
            vp_s = vp_k * 1000.0
            la = 5500.0 * (vp_s * vp_s - 2 * vs_s * vs_s) / scale_mod
            mu = 0.0 if fl else 5500.0 * vs_s * vs_s / scale_mod
            return (r0k / 6371.0, r1k / 6371.0, lambda x, r=rd: r, lambda x: 0.0, lambda x, l=la: l, lambda x, m=mu: m, fl)
        return LayeredModel([
            const_lay(0.0, 1221.5, 10.0, 5.0, False),
            const_lay(1221.5, 3480.0, 1000.0, core_vs_km, is_fluid),
            const_lay(3480.0, 6371.0, 10.0, 5.0, False),
        ])
    m_nc_fl = build_nc(0.0, True)
    m_nc_s = build_nc(0.01, False)
    hf, kf, lf, _ = solve_love(m_nc_fl)
    hs, ks, ls, _ = solve_love(m_nc_s)
    hw, kw, _, _ = solve_love(m_nc_fl, wrong_bc=True)
    print(f"  Fluid core:      h={hf:.8f} k={kf:.8f} l={lf:.8f}")
    print(f"  Solid vs=0.01:   h={hs:.8f} k={ks:.8f} l={ls:.8f} (|dk|={abs(kf-ks):.2e})")
    print(f"  NEG wrong_bc:    h={hw:.8f} k={kw:.8f}")
    assert abs(kf - ks) < 1e-5
    assert abs(kw - kf) > 0.03

    print("\n=== 3. PREM global integrals, fluid k2, and elastic Love numbers ===")
    m_oc = build_prem(ocean=True)
    M_kg = m_oc.M_tot * RHO_REF * (A_EARTH ** 3)
    g_surf = m_oc.M_tot * G_SI * RHO_REF * A_EARTH
    k2_fl = fluid_k2_radau(m_oc)
    print(f"  PREM+ocean: M={M_kg:.6e} kg, g={g_surf:.6f} m/s^2, MoI={m_oc.MoI:.6f}, k2_fluid={k2_fl:.6f}")

    m_base = build_prem(ocean=False)
    h0, k0, l0, g0 = solve_love(m_base)
    h0_r10, k0_r10, l0_r10, _ = solve_love(m_base, r0_km=10.0)
    h0_rad, k0_rad, l0_rad, _ = solve_love(m_base, method="Radau", rtol=1e-9, atol=1e-11)
    hw0, kw0, lw0, _ = solve_love(m_base, wrong_bc=True)
    print(f"  PREM(crust) DOP853: h2={h0:.8f} k2={k0:.8f} l2={l0:.8f}")
    print(f"  PREM(crust) r0=10:  dh={abs(h0_r10-h0):.2e} dk={abs(k0_r10-k0):.2e}")
    print(f"  PREM(crust) Radau:  dh={abs(h0_rad-h0):.2e} dk={abs(k0_rad-k0):.2e}")
    print(f"  NEG wrong_bc PREM:  h2={hw0:.6f} k2={kw0:.6f}")

    print("\n=== 4. Exact block density perturbations (VP,VS fixed vs moduli fixed) ===")
    eps = 1e-3
    def block_sens(h0_km, h1_km, vel_fixed=True, e=eps):
        mp = build_prem(ocean=False, pert_layers=[(h0_km, h1_km, +e)], vel_fixed=vel_fixed)
        mm = build_prem(ocean=False, pert_layers=[(h0_km, h1_km, -e)], vel_fixed=vel_fixed)
        hp, kp, lp, _ = solve_love(mp)
        hm, km, lm, _ = solve_love(mm)
        return (hp - hm) / (2 * e), (kp - km) / (2 * e), (lp - lm) / (2 * e)

    for label, vf in [("VP,VS fixed", True), ("lambda,mu fixed", False)]:
        d100 = block_sens(0.0, 100.0, vel_fixed=vf)
        d200 = block_sens(0.0, 200.0, vel_fixed=vf)
        d391 = block_sens(0.0, 391.0, vel_fixed=vf)
        d667 = block_sens(0.0, 667.0, vel_fixed=vf)
        dman = block_sens(0.0, 2891.0, vel_fixed=vf)
        print(f"  [{label}] eps={eps}:")
        print(f"    0-100:  h={d100[0]:+.8f} k={d100[1]:+.8f} l={d100[2]:+.8f}")
        print(f"    0-200:  h={d200[0]:+.8f} k={d200[1]:+.8f} l={d200[2]:+.8f}")
        print(f"    0-391:  h={d391[0]:+.8f} k={d391[1]:+.8f} l={d391[2]:+.8f}")
        print(f"    0-667:  h={d667[0]:+.8f} k={d667[1]:+.8f} l={d667[2]:+.8f}")
        print(f"    0-2891: h={dman[0]:+.8f} k={dman[1]:+.8f} l={dman[2]:+.8f}")
        print(f"    w(100): h={d100[0]/d391[0]:.6f} k={d100[1]/d391[1]:.6f} l={d100[2]/d391[2]:.6f}")
        print(f"    w(200): h={d200[0]/d391[0]:.6f} k={d200[1]/d391[1]:.6f} l={d200[2]/d391[2]:.6f}")
        print(f"    w100/667: h={d100[0]/d667[0]:.6f} k={d100[1]/d667[1]:.6f}")

    # Direct outer core sensitivity & mass compensation checks (VP,VS fixed)
    dcore = block_sens(1221.5 - 3480.0, 0.0, vel_fixed=True)
    # Compute mantle and outer core masses directly
    xg, wg = np.polynomial.legendre.leggauss(16)
    def layer_mass(r_min_km, r_max_km):
        tot = 0.0
        for (ra, rb, rf, _, _, _, _) in m_base.layers:
            a_km, b_km = ra * 6371.0, rb * 6371.0
            lo, hi = max(a_km, r_min_km), min(b_km, r_max_km)
            if hi <= lo:
                continue
            lo_d, hi_d = lo / 6371.0, hi / 6371.0
            mid, half = 0.5 * (lo_d + hi_d), 0.5 * (hi_d - lo_d)
            rs = mid + half * xg
            tot += half * float(np.dot(wg, [FOUR_PI * r * r * rf(r) for r in rs]))
        return tot
    M_man = layer_mass(3480.0, 6371.0)
    M_oc = layer_mass(1221.5, 3480.0)
    M_100 = layer_mass(3480.0, 3580.0)
    M_200 = layer_mass(3480.0, 3680.0)
    M_391 = layer_mass(3480.0, 3871.0)
    print(f"\n=== 5. Outer core & mass-compensation checks (VP,VS fixed) ===")
    print(f"  D_outer_core: h={dcore[0]:+.8f} k={dcore[1]:+.8f} l={dcore[2]:+.8f}")
    print(f"  M_mantle/M = {M_man/m_base.M_tot:.8f}, M_core/M = {M_oc/m_base.M_tot:.8f}")
    d100_v = block_sens(0.0, 100.0, True)
    d200_v = block_sens(0.0, 200.0, True)
    d391_v = block_sens(0.0, 391.0, True)
    dman_v = block_sens(0.0, 2891.0, True)
    for comp_name, D_vec, M_comp in [("mantle", dman_v, M_man), ("outer_core", dcore, M_oc)]:
        c100 = [d100_v[i] - (M_100 / M_comp) * D_vec[i] for i in range(2)]
        c200 = [d200_v[i] - (M_200 / M_comp) * D_vec[i] for i in range(2)]
        c391 = [d391_v[i] - (M_391 / M_comp) * D_vec[i] for i in range(2)]
        print(f"  [{comp_name} comp] w(100): h={c100[0]/c391[0]:.6f} k={c100[1]/c391[1]:.6f} | "
              f"w(200): h={c200[0]/c391[0]:.6f} k={c200[1]/c391[1]:.6f}")

    # Direct nonlinear compensated 0-100 km mantle check
    e_c = 1e-3
    ec_m = -e_c * M_100 / M_man
    mp = build_prem(ocean=False, pert_layers=[(0.0, 2891.0, ec_m), (0.0, 100.0, +e_c)], vel_fixed=True)
    mm = build_prem(ocean=False, pert_layers=[(0.0, 2891.0, -ec_m), (0.0, 100.0, -e_c)], vel_fixed=True)
    hp, kp, _, _ = solve_love(mp)
    hm, km, _, _ = solve_love(mm)
    print(f"  Direct 0-100 mantle-comp: h={(hp-hm)/(2*e_c):.9f} k={(kp-km)/(2*e_c):.9f}")

    print("\n=== 6. Homogeneous-sphere dk/dlnrho negative control (VP,VS vs moduli fixed) ===")
    # For Kelvin sphere k = 1.5 / (1 + alpha) where alpha = 19*mu / (2*rho*g*a) and g prop to rho,
    # so rho*g prop to rho^2!
    #   VP,VS fixed (mu prop to rho): alpha prop to rho^-1 => d(ln alpha)/d(ln rho) = -1
    #   lambda,mu fixed (mu const):   alpha prop to rho^-2 => d(ln alpha)/d(ln rho) = -2
    vs_t = 3000.0
    vp_t = 30000.0 * vs_t
    mu_t = RHO_REF * vs_t * vs_t
    g_t = (4.0 * math.pi / 3.0) * G_SI * RHO_REF * A_EARTH
    alpha_t = 19.0 * mu_t / (2.0 * RHO_REF * g_t * A_EARTH)
    k_t = 1.5 / (1.0 + alpha_t)
    dk_vf_ana = k_t * (alpha_t / (1.0 + alpha_t)) * 1.0
    dk_mf_ana = k_t * (alpha_t / (1.0 + alpha_t)) * 2.0
    e_h = 1e-3
    _, kp_v, _, _ = solve_love(build_homog(RHO_REF * (1 + e_h), vp_t, vs_t))
    _, km_v, _, _ = solve_love(build_homog(RHO_REF * (1 - e_h), vp_t, vs_t))
    dk_vf_fd = (kp_v - km_v) / (2 * e_h)
    vp_mp = math.sqrt((RHO_REF * (vp_t * vp_t - 2 * vs_t * vs_t) + 2 * mu_t) / (RHO_REF * (1 + e_h)))
    vs_mp = math.sqrt(mu_t / (RHO_REF * (1 + e_h)))
    vp_mm = math.sqrt((RHO_REF * (vp_t * vp_t - 2 * vs_t * vs_t) + 2 * mu_t) / (RHO_REF * (1 - e_h)))
    vs_mm = math.sqrt(mu_t / (RHO_REF * (1 - e_h)))
    _, kp_m, _, _ = solve_love(build_homog(RHO_REF * (1 + e_h), vp_mp, vs_mp))
    _, km_m, _, _ = solve_love(build_homog(RHO_REF * (1 - e_h), vp_mm, vs_mm))
    dk_mf_fd = (kp_m - km_m) / (2 * e_h)
    print(f"  VP,VS fixed:  analytic={dk_vf_ana:.7f}, fd={dk_vf_fd:.7f}, rel={abs(dk_vf_fd-dk_vf_ana)/dk_vf_ana:.2e}")
    print(f"  moduli fixed: analytic={dk_mf_ana:.7f}, fd={dk_mf_fd:.7f}, rel={abs(dk_mf_fd-dk_mf_ana)/dk_mf_ana:.2e}")

    print("\n=== 7. Radial kernel samples & sign-crossover depth (VP,VS fixed) ===")
    for h_a, h_b in [(0.0, 2.0), (100.0, 102.0), (389.0, 391.0), (718.0, 722.0), (722.0, 726.0), (726.0, 730.0), (730.0, 734.0)]:
        dh, dk, dl = block_sens(h_a, h_b, vel_fixed=True, e=1e-3)
        w = h_b - h_a
        print(f"  h=[{h_a:5.1f},{h_b:5.1f}] km: K_h2={dh/w:+.6e}, K_k2={dk/w:+.6e}, K_l2={dl/w:+.6e} (/km)")

    print("\n=== 8. Step-size stability (eps=1e-2 vs 1e-3 on 0-100 and 0-391) ===")
    for (ha, hb) in [(0.0, 100.0), (0.0, 391.0)]:
        d2 = block_sens(ha, hb, True, e=1e-2)
        d3 = block_sens(ha, hb, True, e=1e-3)
        print(f"  [{ha:.0f},{hb:.0f}] h rel={abs(d2[0]-d3[0])/abs(d3[0]):.2e}, k rel={abs(d2[1]-d3[1])/abs(d3[1]):.2e}")

    print(f"\nDONE in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
