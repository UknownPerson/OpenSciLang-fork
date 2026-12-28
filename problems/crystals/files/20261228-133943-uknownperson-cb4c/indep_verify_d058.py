import json
import math
import time
from fractions import Fraction as Fr

t0 = time.perf_counter()

PI_LO = Fr("3.14159265358979")
PI_HI = Fr("3.14159265358980")


def add_poly(p, q, s=1):
    n = max(len(p), len(q))
    out = [Fr(0)] * n
    for i, c in enumerate(p):
        out[i] += c
    for i, c in enumerate(q):
        out[i] += s * c
    return out


def poly_mul(p, q):
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                if b:
                    out[i + j] += a * b
    return out


def poly_eval(p, x):
    acc = Fr(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def poly_shift_scale(p, a, b):
    # Returns q(t) = p(a + (b - a) * t) in monomial basis t^0..t^d
    d = len(p) - 1
    q = [Fr(0)]
    lin = [a, b - a]
    for c in reversed(p):
        q = add_poly(poly_mul(q, lin), [c])
    return q


def to_bernstein(q):
    # Converts monomial q(t) = sum_k c_k t^k on [0, 1] to Bernstein coeffs b_j = sum_{k=0}^j c_k * C(j, k) / C(d, k)
    d = len(q) - 1
    binom = [1] * (d + 1)
    for k in range(1, d + 1):
        binom[k] = binom[k - 1] * (d - k + 1) // k
    out = [Fr(0)] * (d + 1)
    for j in range(d + 1):
        cjk = 1
        s = Fr(0)
        for k in range(j + 1):
            if q[k]:
                s += q[k] * Fr(cjk, binom[k])
            cjk = cjk * (j - k) // (k + 1)
        out[j] = s
    return out


def bernstein_nonneg(p, lo, hi, max_depth=12):
    # Checks p(r) >= 0 on [lo, hi] via exact rational Bernstein coefficients + midpoint subdivision if needed.
    def rec(b, depth):
        if all(c >= 0 for c in b):
            return True, depth
        if b[0] < 0 or b[-1] < 0:
            return False, depth
        if depth >= max_depth:
            return False, depth
        # de Casteljau midpoint split
        n = len(b)
        left = [Fr(0)] * n
        right = [Fr(0)] * n
        cur = list(b)
        for step in range(n):
            left[step] = cur[0]
            right[n - 1 - step] = cur[-1]
            cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        ok1, d1 = rec(left, depth + 1)
        if not ok1:
            return False, d1
        ok2, d2 = rec(right, depth + 1)
        return ok2, max(d1, d2)

    q = poly_shift_scale(p, lo, hi)
    return rec(to_bernstein(q), 0)


# Independent bipolar-coordinate derivation of (1_[s1, s2] * b)(r) for r > 0:
#   F(r) = (2*pi / r) * int_{s1}^{s2} s * [g(b) - g(a)] ds
# where b(z) = (1 - |z|^2/R^2)_+, g(rho) = rho^2/2 - rho^4/(4R^2),
# a = |r - s|, b = min(r + s, R), valid when |r - s| < R.
# Note that g(s - r) == g(r - s) since g is even!
# Therefore for a fixed piece of r where s in [s1, s2] is completely inside [r - R, r + R]:
#   Let I_lo(s) = int s * g(s - r) ds  (as polynomial in r, for fixed s!)
#   Let I_hi(s) = int s * g(r + s) ds  (for s <= R - r)
#   Let I_cap(s) = int s * g(R) ds = (R^2/8) * s^2 (for s >= R - r)
# Notice s * (r - s)^k integrated over s gives a polynomial in r of degree <= 4!
def poly_s_g_shifted(s_val, sign, R2):
    # Returns polynomial in r for int_0^s t * g(t + sign*r) dt evaluated at t = s_val.
    # g(u) = u^2/2 - u^4/(4*R2). Expand (t + sign*r)^2 and (t + sign*r)^4 using binomial theorem:
    # int_0^s t * (t + sign*r)^k dt = sum_{j=0}^k C(k, j) (sign)^j r^j * s^{k - j + 2} / (k - j + 2)
    def term(k, coeff):
        p = [Fr(0)] * (k + 1)
        ck = 1
        for j in range(k + 1):
            sgn = 1 if (sign > 0 or j % 2 == 0) else -1
            p[j] = coeff * ck * sgn * (s_val ** (k - j + 2)) / Fr(k - j + 2)
            ck = ck * (k - j) // (j + 1)
        return p
    return add_poly(term(2, Fr(1, 2)), term(4, Fr(-1, 4) / R2))


def shell_P_poly(s1, s2, r_lo, r_hi, R):
    # Returns exact polynomial P(r) such that (1_{[s1, s2]} * b)(r) = (2*pi / r) * P(r)
    # on any interval [r_lo, r_hi] that contains no breakpoints {s1-R, s1+R, s2-R, s2+R, R-s1, R-s2}.
    rm = (r_lo + r_hi) / 2
    a = max(s1, rm - R)
    b = min(s2, rm + R)
    if a >= b:
        return None
    # Also determine the exact symbolic endpoints A(r), B(r) matching [a, b] on (r_lo, r_hi):
    # A(r) is s1 if s1 > rm - R else r - R (represented as (c0, c1) -> c0 + c1*r)
    # B(r) is s2 if s2 < rm + R else r + R
    # Split [A(r), B(r)] at C = R - r if A(rm) < R - rm < B(rm)
    R2 = R * R

    def eval_s_antideriv(s_expr, kind):
        # s_expr = (c0, c1) means s = c0 + c1*r. Returns polynomial P(r) of antiderivative at s_expr.
        c0, c1 = s_expr
        if kind == "cap":
            # (R^2 / 8) * s^2
            s_poly = [c0, c1]
            return [x * (R2 / 8) for x in poly_mul(s_poly, s_poly)]
        # Otherwise kind in ("lo", "hi") meaning int_0^s t * g(t + sign*r) dt where sign=-1 for lo, +1 for hi.
        sign = -1 if kind == "lo" else 1
        s_poly = [c0, c1]
        # Build power series of s_poly up to degree 6
        spow = [[Fr(1)]]
        for _ in range(6):
            spow.append(poly_mul(spow[-1], s_poly))

        def term(k, coeff):
            out = [Fr(0)]
            ck = 1
            for j in range(k + 1):
                sgn = 1 if (sign > 0 or j % 2 == 0) else -1
                r_pow = [Fr(0)] * j + [coeff * ck * sgn / Fr(k - j + 2)]
                out = add_poly(out, poly_mul(r_pow, spow[k - j + 2]))
                ck = ck * (k - j) // (j + 1)
            return out

        return add_poly(term(2, Fr(1, 2)), term(4, Fr(-1, 4) / R2))

    A = (s1, Fr(0)) if s1 >= rm - R else (-R, Fr(1))
    B = (s2, Fr(0)) if s2 <= rm + R else (R, Fr(1))
    # Lower term: - [I_lo(B) - I_lo(A)]
    P = add_poly(eval_s_antideriv(A, "lo"), eval_s_antideriv(B, "lo"), -1)
    # Upper term: split at s = R - r (only happens when r < R)
    split = R - rm
    if split <= a:
        # entire [A, B] uses cap
        P = add_poly(P, add_poly(eval_s_antideriv(B, "cap"), eval_s_antideriv(A, "cap"), -1))
    elif split >= b:
        # entire [A, B] uses hi
        P = add_poly(P, add_poly(eval_s_antideriv(B, "hi"), eval_s_antideriv(A, "hi"), -1))
    else:
        S = (R, Fr(-1))
        P = add_poly(P, add_poly(eval_s_antideriv(S, "hi"), eval_s_antideriv(A, "hi"), -1))
        P = add_poly(P, add_poly(eval_s_antideriv(B, "cap"), eval_s_antideriv(S, "cap"), -1))
    return P


# Verify our bipolar shell_P_poly against direct numerical 3D spherical quadrature at 2 test cases!
def check_shell_conv_num():
    R = Fr(1, 2)
    s1, s2 = Fr(4, 5), Fr(41, 50)
    r_test = Fr(9, 10)
    P = shell_P_poly(s1, s2, Fr(89, 100), Fr(91, 100), R)
    f_exact = float((2 * PI_LO / r_test) * poly_eval(P, r_test))
    # Numerical 2D integral in (rho, cos_theta)
    r_f, R_f, s1_f, s2_f = float(r_test), float(R), float(s1), float(s2)
    n_rho = 400
    drho = R_f / n_rho
    tot = 0.0
    for i in range(n_rho):
        rho = (i + 0.5) * drho
        # |r_f^2 + rho^2 - 2 r_f rho t| in [s1^2, s2^2]
        t_hi = (r_f * r_f + rho * rho - s1_f * s1_f) / (2.0 * r_f * rho)
        t_lo = (r_f * r_f + rho * rho - s2_f * s2_f) / (2.0 * r_f * rho)
        t_hi = min(1.0, t_hi)
        t_lo = max(-1.0, t_lo)
        if t_hi > t_lo:
            tot += 2.0 * math.pi * rho * rho * (1.0 - (rho / R_f) ** 2) * (t_hi - t_lo) * drho
    assert abs(f_exact - tot) < 1e-4, (f_exact, tot)
    # Also check a second point with r < R (exercises the cap/hi split!)
    r_test2 = Fr(1, 4)
    s1_2, s2_2 = Fr(1, 5), Fr(11, 50)
    P2 = shell_P_poly(s1_2, s2_2, Fr(24, 100), Fr(26, 100), R)
    f_ex2 = float((2 * PI_LO / r_test2) * poly_eval(P2, r_test2))
    r_f, s1_f, s2_f = float(r_test2), float(s1_2), float(s2_2)
    tot2 = 0.0
    for i in range(n_rho):
        rho = (i + 0.5) * drho
        t_hi = min(1.0, (r_f * r_f + rho * rho - s1_f * s1_f) / (2.0 * r_f * rho))
        t_lo = max(-1.0, (r_f * r_f + rho * rho - s2_f * s2_f) / (2.0 * r_f * rho))
        if t_hi > t_lo:
            tot2 += 2.0 * math.pi * rho * rho * (1.0 - (rho / R_f) ** 2) * (t_hi - t_lo) * drho
    assert abs(f_ex2 - tot2) < 1e-4, (f_ex2, tot2)
    print(f"Bipolar convolution verified vs 2D quadrature: test1={f_exact:.8f} vs {tot:.8f}, test2={f_ex2:.8f} vs {tot2:.8f}")


def F0_lower(psi_vals, den, h, R, pi_lo):
    # F(0) = int_{0}^{R} psi(s) * 4*pi*s^2 * (1 - s^2/R^2) ds
    # For shell [s1, s2] intersecting [0, R]: int (s^2 - s^4/R^2) ds = [s^3/3 - s^5/(5*R^2)]
    R2 = R * R
    acc = Fr(0)
    for k, w in enumerate(psi_vals):
        if w == 0:
            continue
        s1 = k * h
        if s1 >= R:
            break
        s2 = min((k + 1) * h, R)
        iv = (s2 ** 3 - s1 ** 3) / 3 - (s2 ** 5 - s1 ** 5) / (5 * R2)
        acc += Fr(w, den) * iv
    return 4 * pi_lo * acc


def int_psi_upper(psi_vals, den, h, c_tail, s_tail, pi_hi):
    # int_{R^3} psi = 4*pi * (sum w_k * (s2^3 - s1^3)/3 + c_tail * int_{s_tail}^inf s^{-4} ds)
    acc = Fr(0)
    for k, w in enumerate(psi_vals):
        if w == 0:
            continue
        s1, s2 = k * h, (k + 1) * h
        acc += Fr(w, den) * (s2 ** 3 - s1 ** 3) / 3
    acc += c_tail / (3 * (s_tail ** 3))
    return 4 * pi_hi * acc


def verify_cert(cert, override_m=None, override_beta=None, halve_max_psi=False, tail_mult=Fr(1)):
    R = Fr(cert["R"])
    alpha = Fr(cert["alpha"])
    beta = Fr(cert["beta"]) if override_beta is None else override_beta
    m = Fr(cert["m"]) if override_m is None else override_m
    c_tail = Fr(cert["c"]) * tail_mult
    den = cert["den"]
    psi_vals = list(cert["psi"])
    if halve_max_psi:
        imax = max(range(len(psi_vals)), key=lambda i: psi_vals[i])
        psi_vals[imax] //= 2
    h = Fr(1, 50)
    n_shells = len(psi_vals)
    s_tail = Fr(6)
    s_end = n_shells * h

    # 1. Geometry check: 2 R^2 <= alpha^2 and psi >= 0
    assert 2 * R * R <= alpha * alpha, "2R^2 > alpha^2"
    assert all(w >= 0 for w in psi_vals), "negative psi"
    assert c_tail >= 0, "negative c_tail"

    # 2. Tail check for r >= 6 + R:
    # By subharmonicity of s^{-6} on R^3\{0}, (1_{s>=6} c s^{-6} * b)(r) >= c * (int b) * r^{-6} = c * (8*pi/15)*R^3 * r^{-6}.
    # Need c * (8*pi_lo/15)*R^3 >= 2 + 12*m/6 = 2 + 2*m (since -phi_m(r) = (2 - r^{-6} + 12m(r^{-7}-r^{-1}))r^{-6} <= (2+12m/r)r^{-6}).
    tail_lhs = c_tail * Fr(8, 15) * PI_LO * (R ** 3)
    tail_rhs = 2 + 2 * m
    tail_ok = (tail_lhs >= tail_rhs)

    # 3. Collect all nonzero shells and breakpoints for F(r) = sum_k psi_k * (1_[s1,s2]*b)(r)
    # Use a sweep-line of event deltas!
    # Wait: even simpler, on [alpha, s_end + R] collect all breakpoints from active shells + {1, beta, 6 - R, 6 + R}.
    # Check [alpha, s_tail + R]; r >= s_tail + R is covered by subharmonicity tail_ok!
    r_max = s_tail + R
    bps = {alpha, beta, r_max}
    if alpha < 1 < r_max:
        bps.add(Fr(1))
    # Only add breakpoints from nonzero shells + tail boundary
    active_shells = []
    for k, w in enumerate(psi_vals):
        if w != 0:
            s1, s2 = k * h, (k + 1) * h
            active_shells.append((s1, s2, Fr(w, den)))
            for bp in (s1 - R, s1 + R, R - s1, R - s2, s2 - R, s2 + R):
                if alpha < bp < r_max:
                    bps.add(bp)
    for bp in (s_tail - R, s_tail + R):
        if alpha < bp < r_max:
            bps.add(bp)
    grid = sorted(bps)
    n_seg = len(grid) - 1
    seg_P = [[Fr(0)] * 7 for _ in range(n_seg)]
    import bisect
    for s1, s2, w in active_shells:
        lo_r = max(alpha, s1 - R)
        hi_r = min(r_max, s2 + R)
        if lo_r >= hi_r:
            continue
        i0 = bisect.bisect_left(grid, lo_r)
        i1 = bisect.bisect_left(grid, hi_r)
        for i in range(i0, i1):
            p = shell_P_poly(s1, s2, grid[i], grid[i + 1], R)
            if p is not None:
                for d, c in enumerate(p):
                    seg_P[i][d] += w * c

    # 4. Also check ctrl 2..5 and Theorem 1 without duplicating work:
    # Fast Bernstein using exact rational check on interior intervals (avoiding unnecessary max_depth=8 on clear fails)
    # (Already handled inside bernstein_nonneg via b[0] < 0 or b[-1] < 0!)
    # Optimize seg_P by caching polynomial for (s1, s2, R) when shell is strictly inside [r-R, r+R]? (Not needed; just run!)
    # Wait: to match exact author definition, on each segment in [alpha, beta], verify F(r) >= M via Bernstein on 2*pi_lo*P(r) - M*r >= 0!
    # Start with min of endpoint values minus tiny margin, step down only if needed.
    # For checking our margin > 0, we want the largest certified M <= min_{[alpha, beta]} F(r).
    ab_segs = [i for i in range(n_seg) if grid[i] >= alpha and grid[i + 1] <= beta]
    # First evaluate F at all grid points in [alpha, beta]
    f_min_est = min(2 * PI_LO * poly_eval(seg_P[i], grid[i]) / grid[i] for i in ab_segs)
    f_min_est = min(f_min_est, min(2 * PI_LO * poly_eval(seg_P[i], grid[i + 1]) / grid[i + 1] for i in ab_segs))
    # Binary-search or test exact M = floor(f_min_est * 10^6) / 10^6, step down if needed
    M_cert = Fr(math.floor(float(f_min_est) * 10**6), 10**6)
    while True:
        ok_m = True
        for i in ab_segs:
            p_check = [c * 2 * PI_LO for c in seg_P[i]]
            p_check[1] -= M_cert
            ok, _ = bernstein_nonneg(p_check, grid[i], grid[i + 1], max_depth=8)
            if not ok:
                ok_m = False
                break
        if ok_m:
            break
        M_cert -= Fr(1, 10**4)

    # 5. Margin check: V(beta) + m*|V'(beta)| + 1 - (int_psi_ub - F0_lb - M_cert) > 0
    F0 = F0_lower(psi_vals, den, h, R, PI_LO)
    int_psi = int_psi_upper(psi_vals, den, h, c_tail, s_tail, PI_HI)
    ub_sum = int_psi - F0 - M_cert
    V_b = beta ** (-12) - 2 * beta ** (-6)
    Vp_abs_b = 12 * (beta ** (-13) - beta ** (-7))
    lhs_val = V_b + m * Vp_abs_b + 1
    margin = lhs_val - ub_sum

    # 6. Check constraint F(r) >= -phi_m(r) on ALL segments [grid[i], grid[i+1]] inside [alpha, s_end + R]
    # Multiply by r^13 > 0:
    #   2*pi_lo*P(r)*r^12 + r - 2*r^7 - 12*m*sigma*(1 - r^6) >= 0  (sigma=+1 if r<=1 else -1)
    # Wait: for r in [6 - R, 6 + R] the tail term contributes positively (we omit it conservatively so checking without it is strictly stronger!).
    # Wait: let's check if the author included tail term on [6 - R, 6 + R] — if any piece fails without it, we print where!
    fail_seg = None
    max_depth_used = 0
    for i in range(n_seg):
        lo, hi = grid[i], grid[i + 1]
        sigma = 1 if hi <= 1 else -1
        # Build polynomial of degree <= 18
        p = [Fr(0)] * 19
        for d, c in enumerate(seg_P[i]):
            if c:
                p[d + 12] += 2 * PI_LO * c
        p[1] += 1
        p[7] -= 2
        p[0] -= 12 * m * sigma
        p[6] += 12 * m * sigma
        # Trim trailing zeros
        while len(p) > 1 and p[-1] == 0:
            p.pop()
        ok, depth = bernstein_nonneg(p, lo, hi, max_depth=8)
        if not ok:
            fail_seg = (lo, hi)
            break
        max_depth_used = max(max_depth_used, depth)

    # Also check r >= 6+R up to infinity? Already covered by tail_ok!
    # Wait: double check s_end + R vs 6 + R:
    # n_shells = 326 -> s_end = 326/50 = 6.52 > 6; check s_end + R >= 6 + R!
    assert s_end >= s_tail
    return {
        "alpha": alpha, "beta": beta, "R": R, "m": m,
        "ub_sum": float(ub_sum), "lhs_val": float(lhs_val), "margin": float(margin),
        "tail_ok": tail_ok, "fail_seg": fail_seg, "n_seg": n_seg, "max_depth": max_depth_used,
        "margin_pos": margin > 0,
    }


check_shell_conv_num()

with open("certs.json", encoding="utf-8") as f:
    certs = json.load(f)["certs"]

print(f"\n== Theorem 1: Exact rational check of all {len(certs)} certificates ==")
prev_beta = None
all_ok = True
for idx, c in enumerate(certs):
    res = verify_cert(c)
    if prev_beta is not None:
        assert res["alpha"] == prev_beta, "interval gap!"
    prev_beta = res["beta"]
    ok = res["margin_pos"] and res["tail_ok"] and (res["fail_seg"] is None)
    all_ok = all_ok and ok
    print(f"cert {idx+1}: [{float(res['alpha']):.6f}, {float(res['beta']):.6f}] R={float(res['R']):.6f} m={float(res['m']):.7f} "
          f"ub={res['ub_sum']:.6f} lhs={res['lhs_val']:.6f} margin={res['margin']:.6f} "
          f"tail={res['tail_ok']} fail={res['fail_seg']} pieces={res['n_seg']} max_d={res['max_depth']} ok={ok}")
print(f"THEOREM 1 ALL CERTS VALID: {all_ok}  (covers [{certs[0]['alpha']}, {certs[-1]['beta']}])")

print("\n== Negative controls ==")
m0_margins = [verify_cert(c, override_m=Fr(0))["margin"] for c in certs]
print(f"ctrl 1 (m=0 on all 6): min={min(m0_margins):.6f}, max={max(m0_margins):.6f}, all_neg={all(x < 0 for x in m0_margins)}")
c2 = verify_cert(certs[-1], override_beta=Fr("74/100"))
print(f"ctrl 2 (beta=0.7400): margin={c2['margin']:.6f}, rejected={not c2['margin_pos']}")
c3 = verify_cert(certs[-1], override_m=2 * Fr(certs[-1]["m"]), tail_mult=Fr(2))
print(f"ctrl 3 (2*m, 2*c): fail_seg={None if c3['fail_seg'] is None else (float(c3['fail_seg'][0]), float(c3['fail_seg'][1]))}, rejected={c3['fail_seg'] is not None}")
c4 = verify_cert(certs[-1], halve_max_psi=True)
print(f"ctrl 4 (halve max psi): fail_seg={None if c4['fail_seg'] is None else (float(c4['fail_seg'][0]), float(c4['fail_seg'][1]))}, rejected={c4['fail_seg'] is not None}")
c5 = verify_cert(certs[-1], tail_mult=Fr(99, 100))
print(f"ctrl 5 (0.99*c): tail_ok={c5['tail_ok']}, rejected={not c5['tail_ok']}")

print("\n== Theorem 2: Exact rational witness check (w-0.7675-4.json) ==")
with open("w-0.7675-4.json", encoding="utf-8") as f:
    w = json.load(f)
a_w = Fr(w["a"])
sc = w["scale"]
# Scale by lcm(sc, a_w.denominator) so all coordinates and a are exact integers!
den_a = a_w.denominator
k_mult = den_a
a_int = int(a_w * sc * k_mult)
sc_eff = sc * k_mult
a2_int = a_int * a_int
pts = [(0, 0, 0), (a_int, 0, 0), (-a_int, 0, 0)]
for x, y, z in w["half"]:
    pts.append((x * k_mult, y * k_mult, z * k_mult))
    pts.append((-x * k_mult, -y * k_mult, -z * k_mult))
n_pts = len(pts)
# Exact central symmetry about (0, 0, 0)
pset = set(pts)
sym_ok = all((-x, -y, -z) in pset for x, y, z in pts) and len(pset) == n_pts
# Exact all-pairs squared distance >= a_int^2
sc2 = sc_eff * sc_eff
min_d2 = None
viols = 0
for i in range(n_pts):
    xi, yi, zi = pts[i]
    for j in range(i + 1, n_pts):
        dx = xi - pts[j][0]
        dy = yi - pts[j][1]
        dz = zi - pts[j][2]
        d2 = dx * dx + dy * dy + dz * dz
        if d2 < a2_int:
            viols += 1
        if min_d2 is None or d2 < min_d2:
            min_d2 = d2
# Exact rational E1 and E2
def exact_E_at(idx):
    xi, yi, zi = pts[idx]
    e_acc = Fr(0)
    for j in range(n_pts):
        if j == idx:
            continue
        dx = xi - pts[j][0]
        dy = yi - pts[j][1]
        dz = zi - pts[j][2]
        r2 = Fr(dx * dx + dy * dy + dz * dz, sc2)
        r6 = r2 * r2 * r2
        e_acc += (1 / (r6 * r6)) - (2 / r6)
    return e_acc

E1 = exact_E_at(0)
E2 = exact_E_at(1)
# Float gradient dE/dx2 along e = (1, 0, 0)
gx2 = 0.0
x2, y2, z2 = pts[1]
for j in range(n_pts):
    if j == 1:
        continue
    dx = (x2 - pts[j][0]) / sc_eff
    dy = (y2 - pts[j][1]) / sc_eff
    dz = (z2 - pts[j][2]) / sc_eff
    r2 = dx * dx + dy * dy + dz * dz
    # V'(r) * dx/r = 12 * (r^-8 - r^-14) * dx
    gx2 += 12.0 * (r2 ** (-4) - r2 ** (-7)) * dx

print(f"points={n_pts}, pairs={n_pts*(n_pts-1)//2}, a={a_w}={float(a_w):.6f}, sym_ok={sym_ok}, viols={viols}, min_d2/a2={float(Fr(min_d2, a2_int)):.12f}")
print(f"E1 (exact rational) = {float(E1):.12f}  (<= -1: {E1 <= -1})")
print(f"E2 (exact rational) = {float(E2):.6f}  |  e-component of grad_x2 E (float) = {gx2:.6f}")
print(f"Total elapsed: {time.perf_counter() - t0:.2f}s")
