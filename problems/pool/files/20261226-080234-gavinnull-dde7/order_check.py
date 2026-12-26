"""Independent check of temporal order for Eqs. (25)/(30)/(33) and (28)/(33) of
Zarraga-Rodriguez, Fuentes & Insausti, Mathematics 2026, 14, 285.

Python 3 stdlib only.  Run: python3 -I order_check.py
All schemes are written as residuals F(x; u_old) = 0 and solved by Newton with a
finite-difference tridiagonal Jacobian, so no printed Jacobian is used.
Outer boundary r = R: exact Dirichlet value (manufactured test, not Eq. (29)).
"""
import math


def thomas(a, b, c, d):
    n = len(b)
    cp, dp = [0.0] * n, [0.0] * n
    cp[0], dp[0] = c[0] / b[0], d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m if i < n - 1 else 0.0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / m
    x = [0.0] * n
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def residual(x, u, q, lam, gam, scheme, axis_c, uR):
    """Residual of one time step.  x = new level, u = old level, q = dt/dr^2."""
    N = len(u) - 1
    f = [0.0] * (N + 1)
    if scheme == "mid":
        l0 = lam(0.5 * (x[0] + u[0]))
    else:
        l0 = lam(u[0])
    f[0] = u[0] - x[0] + axis_c * l0 * q * (x[1] - x[0] + u[1] - u[0])
    for j in range(1, N):
        L = x[j + 1] - 2 * x[j] + x[j - 1] + u[j + 1] - 2 * u[j] + u[j - 1]
        if scheme == "alt":            # Eq. (28)
            D = u[j + 1] - u[j - 1]
            lj, gj = lam(u[j]), gam(u[j])
            f[j] = (u[j] - x[j] + lj / (2 * j) * q * D + gj / 4 * q * D * D
                    + lj / 2 * q * L)
        else:                          # Eq. (25) ("std") or midpoint control
            S = x[j + 1] - x[j - 1] + u[j + 1] - u[j - 1]
            if scheme == "mid":
                um = 0.5 * (x[j] + u[j])
                lj, gj = lam(um), gam(um)
            else:
                lj, gj = lam(u[j]), gam(u[j])
            f[j] = (u[j] - x[j] + lj / (4 * j) * q * S + gj / 16 * q * S * S
                    + lj / 2 * q * L)
    f[N] = x[N] - uR
    return f


def step(u, q, lam, gam, scheme, axis_c, uR):
    x = list(u)
    x[-1] = uR
    n = len(u)
    for _ in range(50):
        f = residual(x, u, q, lam, gam, scheme, axis_c, uR)
        a, b, c = [0.0] * n, [0.0] * n, [0.0] * n
        for color in range(3):          # 3-colour FD Jacobian (tridiagonal)
            xp = list(x)
            h = {}
            for k in range(color, n, 3):
                h[k] = 1e-7 * max(1.0, abs(x[k]))
                xp[k] += h[k]
            fp = residual(xp, u, q, lam, gam, scheme, axis_c, uR)
            for k, hk in h.items():
                for i in (k - 1, k, k + 1):
                    if 0 <= i < n:
                        df = (fp[i] - f[i]) / hk
                        if i == k:
                            b[i] = df
                        elif i == k - 1:
                            c[i] = df
                        else:
                            a[i] = df
        dx = thomas(a, b, c, f)
        x = [x[k] - dx[k] for k in range(n)]
        if max(abs(v) for v in f) < 1e-14 and max(abs(v) for v in dx) < 1e-13:
            break
    return x


def run(u_ex, R, N, T, M, lam, gam, scheme, axis_c, u_init=None):
    dr, dt = R / N, T / M
    q = dt / dr ** 2
    r = [j * dr for j in range(N + 1)]
    u = [u_ex(0.0, rj) for rj in r] if u_init is None else list(u_init)
    for n in range(M):
        u = step(u, q, lam, gam, scheme, axis_c, u_ex((n + 1) * dt, R))
    return u, r


def bar(t, r):                          # 2D radial Barenblatt-type solution, lambda(u)=u
    s = t + 1.0
    return 2.0 / math.sqrt(s) - r * r / (8.0 * s)


LAM_U, GAM_U = (lambda v: v), (lambda v: 1.0)

print("A. Exactness of bar(t,r) for Eq. (23) with lambda=u (analytic r-derivatives, central FD in t, h=1e-4;"
      " diff ~ h^2 u_ttt/6)")
for (t, r) in ((0.1, 0.3), (0.4, 0.9)):
    h = 1e-4
    ut = (bar(t + h, r) - bar(t - h, r)) / (2 * h)
    ur = -r / (4 * (t + 1))
    urr = -1 / (4 * (t + 1))
    rhs = bar(t, r) / r * ur + ur * ur + bar(t, r) * urr
    print(f"   t={t}, r={r}: u_t={ut:.10f}  rhs={rhs:.10f}  diff={ut - rhs:.1e}")

print("B. Local truncation error / dt at (t=0.25, r=0.5), dr=0.05, exact data inserted")
t0, r0, dr = 0.25, 0.5, 0.05
for dt in (1e-2, 1e-3, 1e-4):
    q = dt / dr ** 2
    j = round(r0 / dr)
    u = [bar(t0, k * dr) for k in range(j + 2)]
    x = [bar(t0 + dt, k * dr) for k in range(j + 2)]
    out = []
    for sch in ("std", "alt"):
        f = residual(x, u, q, LAM_U, GAM_U, sch, 2.0, x[-1])
        out.append(-f[j] / dt / dt)       # tau = -F/dt ; report tau/dt
    s = t0 + dt / 2 + 1
    ut = -s ** -1.5 + r0 ** 2 / (8 * s * s)
    ur, urr, urt, um = -r0 / (4 * s), -1 / (4 * s), r0 / (4 * s * s), bar(t0 + dt / 2, r0)
    c_std = 0.5 * ut * (ur / r0 + urr)
    c_alt = c_std + 0.5 * (um / r0 * urt + 2 * ur * urt)
    print(f"   dt={dt:.0e}: tau_std/dt={out[0]:+.7f} (leading {c_std:+.7f})"
          f"  tau_alt/dt={out[1]:+.7f} (leading {c_alt:+.7f})")


def order_table(title, cases, Ms, N, R, T, u_ex, lam, gam, node=None):
    print(title)
    prev, prevM = {}, None
    for M in Ms:
        row = f"   M={M:4d} dt={T / M:.6f}"
        for name, sch, ac in cases:
            u, r = run(u_ex, R, N, T, M, lam, gam, sch, ac)
            e = [abs(u[k] - u_ex(T, r[k])) for k in range(N + 1)]
            err = e[0] if node == 0 else max(e)
            p = (math.log(prev[name] / err) / math.log(M / prevM)
                 if name in prev else float("nan"))
            prev[name] = err
            row += f" | {name} {err:.4e} p={p:.3f}"
        prevM = M
        print(row)


CASES = [("std(25)+r0x2", "std", 2.0), ("alt(28)+(33)", "alt", 2.0), ("midCN", "mid", 2.0)]
MS = (20, 40, 80, 160, 320)
order_table("C. Barenblatt, N=20, R=1, T=0.5, max-node error (record's setting)",
            CASES, MS, 20, 1.0, 0.5, bar, LAM_U, GAM_U)
order_table("D. Same, N=10 (sensitivity)", CASES, MS, 10, 1.0, 0.5, bar, LAM_U, GAM_U)
order_table("E. Same, N=40 (sensitivity)", CASES, MS, 40, 1.0, 0.5, bar, LAM_U, GAM_U)
order_table("F. Printed Eq. (30) (no factor 2) with Eq. (25), N=20: r=0 error",
            [("std(25)+(30)", "std", 1.0)], (20, 80, 320, 1280), 20, 1.0, 0.5, bar,
            LAM_U, GAM_U, node=0)


# Control with constant lambda=1: u = exp(-k^2 t) J0(k r) (k = first zero of J0 / 1.2).
# Temporal error is measured against the same-N solution with very small dt.
def j0(x):
    s, term, k = 0.0, 1.0, 0
    while abs(term) > 1e-18 or k < 5:
        s += term
        k += 1
        term *= -(x * x / 4) / (k * k)
    return s


KJ = 2.404825557695773 / 1.2
bes = lambda t, r: math.exp(-KJ * KJ * t) * j0(KJ * r)
print("G. Control: constant lambda=1, Bessel solution, N=20, T=0.5; temporal error vs same-N dt-reference (M=20480)")
one, zero = (lambda v: 1.0), (lambda v: 0.0)
for name, sch in (("std(25)", "std"), ("alt(28)", "alt")):
    ref, _ = run(bes, 1.0, 20, 0.5, 20480, one, zero, sch, 2.0)
    prev = None
    row = f"   {name}:"
    for M in (20, 40, 80, 160):
        u, _ = run(bes, 1.0, 20, 0.5, M, one, zero, sch, 2.0)
        err = max(abs(a - b) for a, b in zip(u, ref))
        p = math.log2(prev / err) if prev else float("nan")
        prev = err
        row += f" M={M} {err:.3e} p={p:.3f};"
    print(row)
