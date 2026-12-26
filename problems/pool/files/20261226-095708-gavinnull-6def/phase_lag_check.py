# Independent check: phase lag of the central-difference scheme for the first sine mode
# (Pesic et al., Mathematics 2026, 14, 3124, Eqs. (24), (29), (33)), N = 20, k = pi/L, L = 10 m,
# c = 5000 m/s, T = 8e-4 s, at Courant numbers r = 1, 0.5, 0.25, 0.125 and r -> 0.
# Python 3 standard library only. Run: python -I phase_lag_check.py
import math

L, c, T, N = 10.0, 5000.0, 8e-4, 20
dx = L / N
w1 = math.pi * c / L
phi_an = w1 * T  # 0.4*pi


def simulate(r):
    """March Eq. (24) with the start-up Eq. (29), u0_i = sin(pi*i/N); return n and u at mid-node, t = T."""
    dt = r * dx / c
    n = round(T / dt)
    assert abs(n * dt - T) < 1e-15
    u_prev = [math.sin(math.pi * i / N) for i in range(N + 1)]
    u_curr = [0.0] + [u_prev[i] + 0.5 * r * r * (u_prev[i + 1] - 2 * u_prev[i] + u_prev[i - 1])
                      for i in range(1, N)] + [0.0]
    for _ in range(n - 1):
        u_next = [0.0] + [2 * (1 - r * r) * u_curr[i] + r * r * (u_curr[i + 1] + u_curr[i - 1]) - u_prev[i]
                          for i in range(1, N)] + [0.0]
        u_prev, u_curr = u_curr, u_next
    return n, u_curr[N // 2]


def closed_form_phase(r):
    """n*theta_N with theta_N from Eq. (33), cos(theta) = 1 - 2 r^2 sin^2(pi/(2N))."""
    n = round(T / (r * dx / c))
    return n * math.acos(1 - 2 * r * r * math.sin(math.pi / (2 * N)) ** 2)


print(f"analytic phase w1*T = {phi_an:.12f} rad; Table 1 check at r=0.5 below")
res = {}
for r in (1.0, 0.5, 0.25, 0.125):
    n, umid = simulate(r)
    phi_sim = math.acos(umid)          # 0 < n*theta < pi here, so acos is unique
    phi_cf = closed_form_phase(r)
    dphi = phi_sim - phi_an            # negative = numerical phase lags the exact one
    E = abs(umid - math.cos(phi_an))   # Benchmark-1 middle-node error E_N
    dphi_step = math.pi * r / N - phi_cf / n   # lag per time step, theta_an - theta_N
    res[r] = (dphi, E, dphi_step)
    print(f"r={r:<5} n={n:3d} u_mid={umid:.8f} phase(sim)={phi_sim:.12f} phase(Eq.33)={phi_cf:.12f} "
          f"dphi={dphi:+.6e} rad  E_20={E:.5e}  lag/step={dphi_step:.4e}")

# semi-discrete limit r -> 0 (Eq. (62)): Omega_N = 2c/dx sin(pi/(2N))
dphi0 = (2 * c / dx * math.sin(math.pi / (2 * N)) - w1) * T
print(f"r->0  dphi={dphi0:+.6e} rad")

d05, d025 = abs(res[0.5][0]), abs(res[0.25][0])
print(f"accumulated phase lag at t=T: r=0.25 vs 0.5: {100 * (d025 / d05 - 1):+.4f} %")
print(f"accumulated phase lag at t=T: r->0  vs 0.5: {100 * (abs(dphi0) / d05 - 1):+.4f} %")
print(f"middle-node error E_20:       r=0.25 vs 0.5: {100 * (res[0.25][1] / res[0.5][1] - 1):+.4f} %")
print(f"lag per time step:            r=0.25 vs 0.5: {100 * (res[0.25][2] / res[0.5][2] - 1):+.4f} %")
print(f"leading-order (1-r^2) ratio:  r=0.25 vs 0.5: {100 * ((1 - 0.25**2) / (1 - 0.5**2) - 1):+.4f} %; "
      f"r->0: {100 * (1 / (1 - 0.5**2) - 1):+.4f} %")
# T-independence: dphi = T*(omega_N - omega_1), so the relative change does not depend on T
for TT in (4e-4, 8e-4, 4e-3):
    lag = {}
    for r in (0.5, 0.25):
        n = round(TT / (r * dx / c))
        lag[r] = w1 * TT - n * math.acos(1 - 2 * r * r * math.sin(math.pi / (2 * N)) ** 2)
    print(f"T={TT:.0e}: relative change {100 * (lag[0.25] / lag[0.5] - 1):+.4f} %")
# fixed-N behaviour over a range of r (monotonic check)
rs = [i / 100 for i in range(1, 101)]
lags = [w1 - math.acos(1 - 2 * r * r * math.sin(math.pi / (2 * N)) ** 2) / (r * dx / c) for r in rs]
print("frequency lag strictly decreasing in r on (0,1]:", all(a > b for a, b in zip(lags, lags[1:])),
      f"; lag at r=1: {lags[-1]:.3e} rad/s")
