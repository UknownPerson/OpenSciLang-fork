"""Independent re-check of selected claims about BLDFM (Schlutow et al., GMD 19, 6259-6272, 2026).

Written from the paper's Eqs. (8), (19)-(22), (30)-(32), (A1)-(A6) and the parameters of
runs/manuscript/low_level/comparison_analytic.py and comparison_footprint_unstable.py.
No BLDFM code is imported or executed. Requires numpy. Runtime < 1 min.
"""
from fractions import Fraction as F
import numpy as np

# ---------------------------------------------------------------- A. Taylor coefficients
print("A. 3rd-order Taylor of (A3)-(A4), K=1, eta=-1, dz=1/2 (exact rationals)")
K, eta, dz = F(1), F(-1), F(1, 2)
lam2 = eta / K                               # lambda^2 = eta/Kz, Eq. (A2)
b_paper = -(dz - lam2 * dz**3 / 6) / K       # -(1/(lam K)) sin(lam dz), sin x ~ x - x^3/6
b_code = -dz / K - F(1, 6) * eta * dz**3 / K**2   # solver.py:362 form
c_paper = eta * (dz - lam2 * dz**3 / 6)
print("  b from (A3)+(A6) =", b_paper, " b in code =", b_code, " diff =", b_code - b_paper)
print("  exact b = -sinh(1/2) = %.7f ; c from (A4)+(A6) = %s" % (-np.sinh(0.5), c_paper))


def step_coeffs(T, Kz, d, method):
    """Propagator of d(phi)/dz=-q/Kz, dq/dz=T*phi over one step d (T = eta)."""
    if method == "EI":
        lam = np.sqrt(T / Kz + 0j)
        cs, sn = np.cos(lam * d), np.sin(lam * d)
        with np.errstate(all="ignore"):
            b = np.where(np.abs(lam) > 0, -sn / (lam * Kz), -d / Kz)
            c = np.where(np.abs(lam) > 0, T / lam * sn, 0)
        return cs, b, c, cs
    a = 1.0 - 0.5 * T * d**2 / Kz
    s = -1.0 if method == "TSEI3_code" else 1.0
    b = -d / Kz + s / 6.0 * T * d**3 / Kz**2
    c = T * d - T**2 * d**3 / (6.0 * Kz)
    return a, b, c, a


def shoot(T, Kz, z, ilev, sig_top, q0, method):
    """Linear shooting, Eqs. (21)-(22); constant Kz, T; returns (phi, q) at z[ilev]."""
    y1 = [np.ones_like(T), np.zeros_like(T)]
    y2 = [np.zeros_like(T), q0 * np.ones_like(T)]
    at = None
    for i in range(len(z) - 1):
        if i == ilev:
            at = (y1[0], y1[1], y2[0], y2[1])
        a, b, c, d = step_coeffs(T, Kz, z[i + 1] - z[i], method)
        y1 = [a * y1[0] + b * y1[1], c * y1[0] + d * y1[1]]
        y2 = [a * y2[0] + b * y2[1], c * y2[0] + d * y2[1]]
    if ilev == len(z) - 1:
        at = (y1[0], y1[1], y2[0], y2[1])
    alpha = (Kz * sig_top * y2[0] - y2[1]) / (y1[1] - Kz * sig_top * y1[0])
    return alpha * at[0] + at[2], alpha * at[1] + at[3]


# ---------------------------------------------------------------- B. single-mode order
print("\nB. constant profile, u=(4,1), K=1.6, mu=(0.3,0.1); z0=0, zM=10, zT=20 uniform")
u, v, Kc = 4.0, 1.0, 1.6
mx, my = 0.3, 0.1
T = -(Kc * (mx**2 + my**2)) - 1j * (u * mx + v * my)
sig = np.sqrt(-T / Kc)
q_ex = np.exp(-sig * 10.0)
errs = {m: [] for m in ("TSEI3_code", "TSEI3_paper", "EI")}
Ns = [32, 64, 128, 256, 512]
for N in Ns:
    z = np.linspace(0.0, 20.0, N + 1)
    for m in errs:
        _, q = shoot(np.array([T]), Kc, z, N // 2, sig, 1.0, m)
        errs[m].append(abs(q[0] - q_ex) / abs(q_ex))
for m, e in errs.items():
    p = [np.log2(e[i] / e[i + 1]) for i in range(len(e) - 1)]
    print("  %-11s err(N=32..512 per 20 m) =" % m, " ".join("%.3e" % x for x in e),
          "| p =", " ".join("%.2f" % x for x in p))
print("  ratio code/paper at N=512: %.1f" % (errs["TSEI3_code"][-1] / errs["TSEI3_paper"][-1]))

# ---------------------------------------------------------------- C. Fig. 3 reconstruction
print("\nC. Fig. 3 set-up (comparison_analytic.py): nxy=(512,256), modes=(512,512), nz=256,")
print("   domain=(200,100) m, src=(10,10) m, halo=1000 m, zM=10 m, wind=(4,1), ustar=0.4")
nx, ny, nlx, nly, nlev = 512, 256, 512, 512, 256
xmx, ymx, halo, zm, kap, ustar = 200.0, 100.0, 1000.0, 10.0, 0.4, 0.4
um, vm = 4.0, 1.0
absum = np.hypot(um, vm)
z0 = zm * np.exp(-kap * absum / ustar + 5.0 * zm / 1e9)   # CONSTANT closure, mol=1e9
Km = kap * ustar * zm
hh = 2.0 * zm
bb = zm / (np.exp(-z0 / hh) - np.exp(-zm / hh))
aa = bb * np.exp(-z0 / hh)
zetamx = aa - bb * np.exp(-2.0 * zm / hh)
dzeta = zm / nlev
zeta = np.arange(0.0, zetamx + dzeta, dzeta)
zg = -hh * np.log(-(zeta - aa) / bb)                         # Appendix B grid
print("   Km=%.3f m2/s, z0=%.4f m, levels=%d, z[256]=%.6f m, z_top=%.4f m"
      % (Km, z0, len(zg), zg[nlev], zg[-1]))
dx, dy = xmx / nx, ymx / ny
px, py = int(halo / dx), int(halo / dy)
nxe, nye = nx + 2 * px, ny + 2 * py
X, Y = np.meshgrid(np.linspace(0, xmx, nx), np.linspace(0, ymx, ny))
sg = 4.0 * dx
q0 = np.exp(-((X - 10.0) ** 2 + (Y - 10.0) ** 2) / 2 / sg**2) / sg / np.sqrt(2 * np.pi)
print("   source integral sum(q0)*dx*dy = %.4f (sqrt(2pi)*sigma = %.4f)"
      % (q0.sum() * dx * dy, np.sqrt(2 * np.pi) * sg))
n = np.fft.fftfreq(nlx, d=1.0 / nlx)
mm = np.fft.fftfreq(nly, d=1.0 / nly)
Ex = np.exp(-2j * np.pi * np.outer(n, px + np.arange(nx)) / nxe)
Ey = np.exp(-2j * np.pi * np.outer(mm, py + np.arange(ny)) / nye)
tq0 = Ey @ q0 @ Ex.T / (nxe * nye)          # truncated DFT coefficients, Eq. (8)
Lx, Ly = np.meshgrid(2 * np.pi / dx / nxe * n, 2 * np.pi / dy / nye * mm)
msk = np.ones((nly, nlx), bool)
msk[0, 0] = False
Tm = -(Km * (Lx[msk] ** 2 + Ly[msk] ** 2)) - 1j * (um * Lx[msk] + vm * Ly[msk])
sgm = np.sqrt(-Tm / Km)
hlev = zg[nlev] - zg[0]


def to_grid(c):
    return (np.conj(Ey).T @ c @ np.conj(Ex)).real   # inverse sum on the core grid


def fields(method):
    P = np.zeros((nly, nlx), complex)
    Q = np.zeros((nly, nlx), complex)
    if method == "analytic":
        Q[msk] = tq0[msk] * np.exp(-sgm * hlev)
        P[msk] = Q[msk] / (Km * sgm)
    else:
        P[msk], Q[msk] = shoot(Tm, Km, zg, nlev, sgm, tq0[msk], method)
    Q[0, 0] = tq0[0, 0]
    P[0, 0] = -tq0[0, 0] * hlev / Km
    return P, Q


Pa, Qa = fields("analytic")
pa, qa = to_grid(Pa), to_grid(Qa)
print("   analytic max conc = %.4e, max flux = %.4e" % (pa.max(), qa.max()))
for m in ("TSEI3_code", "TSEI3_paper", "EI"):
    P, Q = fields(m)
    for prec in (("double",) if m != "TSEI3_code" else ("double", "single")):
        if prec == "single":
            P, Q = P.astype(np.complex64).astype(complex), Q.astype(np.complex64).astype(complex)
        dp = (to_grid(P) - pa) / pa.max()
        dq = (to_grid(Q) - qa) / qa.max()
        print("   %-11s %-6s dPhi in [%+.3e, %+.3e]  dQ in [%+.3e, %+.3e]"
              % (m, prec, dp.min(), dp.max(), dq.min(), dq.max()))

# ---------------------------------------------------------------- D. shooting cancellation
print("\nD. single shooting with exact EI, float64: K=1.6, v=-5, z0=0.5, zM=10, zT=19.5, 128 steps")
zz = np.linspace(0.5, 19.5, 129)
for kx in (1.0, 1.5, 2.0, 3.0, 4.0):
    Tk = -(1.6 * kx**2) + 0j          # wind v=-5 is along y; mode (kx, 0)
    sk = np.sqrt(-Tk / 1.6)
    _, q = shoot(np.array([Tk]), 1.6, zz, 64, sk, 1.0, "EI")
    qe = np.exp(-sk * 9.5)
    print("   kx=%.1f Re(sig)(zM-z0)=%.2f |q_exact|=%.3e |q_shoot|=%.3e rel.err=%.2e"
          % (kx, sk.real * 9.5, abs(qe), abs(q[0]), abs(q[0] - qe) / abs(qe)))

# ---------------------------------------------------------------- E. psi_m(z0/L) in Eq. (30)
print("\nE. Eq. (30) as printed vs with -psi_m(z0/L); Fig. 7/8 set-up z0=0.5, zM=10, |u_M|=5")


def psim(x):           # Eq. (32)
    if x > 0:
        return 5.0 * x
    ze = (1 - 16 * x) ** 0.25
    return -2 * np.log((1 + ze) / 2) - np.log((1 + ze**2) / 2) + 2 * np.arctan(ze) - np.pi / 2


for L in (-10.0, 10.0):
    us_p = 5.0 * kap / (np.log(10 / 0.5) + psim(10 / L))
    us_c = 5.0 * kap / (np.log(10 / 0.5) + psim(10 / L) - psim(0.5 / L))
    uz0 = us_p / kap * psim(0.5 / L)
    print("   L=%+.0f m: psi_m(z0/L)=%+.5f  u*_printed=%.5f u*_corrected=%.5f (%+.2f%%)  "
          "u_h(z0)_printed=%+.5f m/s (sign relative to u_h(zM))"
          % (L, psim(0.5 / L), us_p, us_c, 100 * (us_p / us_c - 1), uz0))
zs = np.linspace(0.5, 1.0, 50001)
neg = zs[[np.log(z / 0.5) + psim(z / -10.0) < 0 for z in zs]]
print("   L=-10: printed u_h opposite to u_h(zM) for z in [%.4f, %.4f] m" % (neg.min(), neg.max()))

# ---------------------------------------------------------------- F. variable profile order
print("\nF. neutral MOST profile (z0=0.1, wind (4,2) at zM=10), mode (0.1,0.05), uniform z0..zT=20")
z0f, mxf, myf = 0.1, 0.1, 0.05
usf = kap * np.hypot(4, 2) / np.log(10 / z0f)


def prof(z):
    sp = usf / kap * np.log(z / z0f)
    Kz_ = kap * usf * z
    return -(Kz_ * (mxf**2 + myf**2)) - 1j * (4 * sp * mxf + 2 * sp * myf) / np.hypot(4, 2), Kz_


def shoot_var(N, where, method):
    z = np.linspace(z0f, 20.0, N + 1)
    iM = int(round((10.0 - z0f) / (19.9 / N)))
    y1, y2 = [1.0 + 0j, 0j], [0j, 1.0 + 0j]
    for i in range(N):
        zc = z[i] if where == "left" else 0.5 * (z[i] + z[i + 1])
        Tz, Kz_ = prof(zc)
        a, b, c, d = step_coeffs(Tz, Kz_, z[i + 1] - z[i], method)
        if i == iM:
            at = (y1[0], y1[1], y2[0], y2[1])
        y1 = [a * y1[0] + b * y1[1], c * y1[0] + d * y1[1]]
        y2 = [a * y2[0] + b * y2[1], c * y2[0] + d * y2[1]]
    Tt, Kt = prof(z[-1])
    st = np.sqrt(-Tt / Kt)
    al = (Kt * st * y2[0] - y2[1]) / (y1[1] - Kt * st * y1[0])
    return al * at[1] + at[3]


Nf = [199, 398, 796, 1592]            # z = 10 m lies on the grid for these N
qref = shoot_var(25472, "mid", "EI")
for where, m in (("left", "TSEI3_code"), ("left", "EI"), ("mid", "EI")):
    e = [abs(shoot_var(N, where, m) - qref) / abs(qref) for N in Nf]
    p = [np.log2(e[i] / e[i + 1]) for i in range(len(e) - 1)]
    print("   %-4s %-10s err =" % (where, m), " ".join("%.3e" % x for x in e),
          "| p =", " ".join("%.2f" % x for x in p))
