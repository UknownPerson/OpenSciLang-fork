#!/usr/bin/env python3
"""Two-point linear programming lower bound for V(r) = r^-12 - 2 r^-6 (floating point, numerical only).

Family (crystal.py convention, generalised by the power a of k at k = 0):
    W(k) = exp(-k) k^a p(k),  H(r) = (1/r) * integral_0^inf k sin(rk) W(k) dk,
    (A) p(k) >= 0 for k >= 0,   (B) H(r) <= V(s r) for r > 0,   bound = -H(0)/2.
a = 2 is the family checked by crystal.py (only a = 2 was used for the record).  p is written in Laguerre
polynomials L_n^{(0)}; the transform uses the closed form for L_n^{(j)}, j = a + 1,
    integral k^j exp(-k) L_n^{(j)}(k) exp(irk) dk = j! C(n+j, j) z^n / (1 - ir)^(j+1),  z = -ir/(1 - ir),
and L_n^{(0)} = sum_m C(j, n-m) (-1)^(n-m) L_m^{(j)}.  (A) and (B) are imposed on grids and refined by an
exchange step; each LP is solved by HiGHS after row normalisation and QR, followed by iterative refinement.
Example: python lp2.py --d 10 14 18 22 26 --s 1.0 1.25 1.5 1.75 2.0 2.5
"""
import argparse, json, math, sys
import numpy as np
from scipy.optimize import linprog
from scipy.special import gammaln


ALPHA = 0  # Laguerre parameter of the basis used for p (0: orthonormal functions in L^2(dk))


def norm(d, al):
    n = np.arange(d + 1)
    return np.exp(0.5 * (gammaln(n + 1) - gammaln(n + al + 1)))


def conv(d, j, al):
    """Matrix M with L_n^{(al)} = sum_m M[n, m] L_m^{(j)}, from L_n^{(al)} = sum_m C(al-j+n-m-1, n-m) L_m^{(j)}."""
    def binom(x, k):
        out = 1.0
        for i in range(k):
            out *= (x - i) / (i + 1)
        return out
    M = np.zeros((d + 1, d + 1))
    for n in range(d + 1):
        for m in range(n + 1):
            M[n, m] = binom(al - j + n - m - 1, n - m) if n > m else 1.0
    return M


def h_raw(r, d, j):
    """H_n(r) for unnormalised L_n^{(j)}, shape (len(r), d+1)."""
    r = np.asarray(r, float)
    w = 1 - 1j * r
    z = -1j * r / w
    n = np.arange(d + 1)
    logc = gammaln(n + j + 1) - gammaln(n + 1)  # log( j! C(n+j,j) )
    out = np.empty((len(r), d + 1))
    zn = np.ones_like(z)
    base = w ** (-(j + 1))
    for k in range(d + 1):
        out[:, k] = np.imag(base * zn) * np.exp(logc[k]) / r
        zn = zn * z
    return out


def h_matrix(r, d, j, al=None):
    al = ALPHA if al is None else al
    return (h_raw(r, d, j) @ conv(d, j, al).T) * norm(d, al)


def h0(d, j, al=None):
    al = ALPHA if al is None else al
    v = np.zeros(d + 1)
    v[0] = math.factorial(j) * (j + 1)
    if d >= 1:
        v[1] = -math.factorial(j) * (j + 1)
    return (conv(d, j, al) @ v) * norm(d, al)


def p_matrix(k, d, j, al=None):
    """exp(-k/2) * normalised L_n^{(al)}(k), via the three-term recurrence."""
    al = ALPHA if al is None else al
    j = al
    k = np.asarray(k, float)
    nm = norm(d, j)
    out = np.empty((len(k), d + 1))
    l0 = np.exp(-k / 2)
    out[:, 0] = l0 * nm[0]
    if d >= 1:
        l1 = l0 * (1 + j - k)
        out[:, 1] = l1 * nm[1]
    for n in range(1, d):
        l2 = ((2 * n + 1 + j - k) * l1 - (n + j) * l0) / (n + 1)
        out[:, n + 1] = l2 * nm[n + 1]
        l0, l1 = l1, l2
    return out


def V(r):
    return r ** -12 - 2 * r ** -6


def local_max_idx(f):
    i = np.where((f[1:-1] >= f[:-2]) & (f[1:-1] >= f[2:]))[0] + 1
    return i


def solve(a, d, s, margin=0.0, tol=1e-6, marginA=None, refine=0, rhi=60.0, verbose=False, cap=40.0, iters=12):
    """Minimise H(0) subject to (A) and (B) on grids, refined by exchange.
    (B) is imposed only where V(s r) <= cap; with the extra constraint H(0) <= cap and |H(r)| <= H(0)
    (H is positive definite) this implies (B) for smaller r.  Rows of (B) are scaled by
    w(r) = max(1, (s r)^6 / 2) (tolerance relative to V at large r); (A) uses exp(-k/2) p(k) in the
    orthonormal Laguerre functions.  margin > 0 asks for H <= V - margin / w and exp(-k/2) p >= margin.
    Every row is normalised and the columns are orthogonalised by QR before calling HiGHS (tolerance tol)."""
    j = a + 1
    rlo = (1 + math.sqrt(1 + cap)) ** (-1 / 6) / s
    kmax = 1.5 * (4 * d + 60)
    kg = np.unique(np.concatenate([np.linspace(0, 2, 101), np.linspace(2, kmax, 4000)]))
    rg = np.unique(np.concatenate([np.linspace(rlo, 3, 500), np.geomspace(3, rhi, 250)]))
    kf = np.linspace(0, kmax * 1.3, 60001)
    rf = np.unique(np.concatenate([np.linspace(rlo, 4, 60000), np.geomspace(4, 2000, 20000)]))
    wt = lambda r: np.maximum(1.0, (s * r) ** 6 / 2)
    Hf, Pf = h_matrix(rf, d, j) * wt(rf)[:, None], p_matrix(kf, d, j)
    Vf = V(s * rf) * wt(rf)
    c0 = h0(d, j)
    lead = np.zeros(d + 1)
    lead[d] = -(-1) ** d * norm(d, ALPHA)[d]  # the k^d coefficient of p must be >= 0 (> margin, after normalisation)
    hist = []
    for it in range(iters):
        Hg, Pg = h_matrix(rg, d, j) * wt(rg)[:, None], p_matrix(kg, d, j)
        A = np.vstack([Hg, -Pg, lead, c0])
        b = np.concatenate([V(s * rg) * wt(rg) - margin, np.zeros(len(kg)), [0, cap]])
        sc = np.abs(A).max(1)
        A, b = A / sc[:, None], b / sc
        b[len(rg):len(rg) + len(kg) + 1] = -(margin if marginA is None else marginA)  # (A) with margin relative to the largest basis function at k
        Q, R = np.linalg.qr(A)
        res = linprog(np.linalg.solve(R.T, c0), A_ub=Q, b_ub=b, bounds=[(None, None)] * (d + 1), method="highs",
                      options={"primal_feasibility_tolerance": tol, "dual_feasibility_tolerance": tol})
        if res.status != 0:
            if verbose:
                print("  LP status", res.status, res.message, file=sys.stderr)
            break
        c = np.linalg.solve(R, res.x)
        for _ in range(refine):  # iterative refinement: solve for a correction against the scaled residual
            resid = b - A @ c
            sig = 1.0 / max(1e-15, np.abs(resid[resid < 0]).max() if (resid < 0).any() else np.abs(resid).min() + 1e-12)
            sig = min(sig, 1e8)
            r2 = linprog(np.linalg.solve(R.T, c0), A_ub=Q, b_ub=sig * resid, bounds=[(None, None)] * (d + 1), method="highs",
                         options={"primal_feasibility_tolerance": tol, "dual_feasibility_tolerance": tol})
            if r2.status != 0:
                break
            c = c + np.linalg.solve(R, r2.x) / sig
        gB = Hf @ c - Vf
        gA = -(Pf @ c)
        vB, vA = gB.max(), gA.max()
        hist.append((float(-(c0 @ c) / 2), float(vB), float(vA)))
        if verbose:
            print(f"  it {it}: bound={-(c0 @ c) / 2:.9f} viol B {vB:.2e} A {vA:.2e}", file=sys.stderr)
        if vB <= 1e-9 and vA <= 1e-12:
            break
        iB, iA = local_max_idx(gB), local_max_idx(gA)
        add_r, add_k = rf[iB][gB[iB] > -margin / 2], kf[iA][gA[iA] > 0]
        if gA[0] > 0:
            add_k = np.append(add_k, 0.0)
        if gB[0] > 0:
            add_r = np.append(add_r, rlo)
        rg = np.unique(np.concatenate([rg, add_r]))
        kg = np.unique(np.concatenate([kg, add_k]))
    if not hist:
        return None
    H0 = c0 @ c
    im = local_max_idx(gB)
    touch = rf[im][gB[im] > -1e-5 - margin]
    touch = [float(x) for i, x in enumerate(touch) if i == 0 or x - touch[i - 1] > 1e-3]
    km = local_max_idx(gA)
    zeros = kf[km][gA[km] > -1e-5 - margin]
    zeros = [float(x) for i, x in enumerate(zeros) if i == 0 or x - zeros[i - 1] > 1e-2]
    return dict(a=a, d=d, s=s, alpha=ALPHA, margin=margin, tol=tol, bound=-H0 / 2, H0=H0, violB=float(vB), violA=float(vA),
                iters=len(hist), history=hist, touch_r=touch, zero_k=zeros, coef=c.tolist())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=int, default=2)
    ap.add_argument("--d", type=int, nargs="+", default=[22])
    ap.add_argument("--s", type=float, nargs="+", default=[1.1])
    ap.add_argument("--margin", type=float, default=0.0)
    ap.add_argument("--tol", type=float, default=1e-6)
    ap.add_argument("--refine", type=int, default=2)
    ap.add_argument("--json")
    ap.add_argument("-v", action="store_true")
    args = ap.parse_args()
    out = []
    for d in args.d:
        for s in args.s:
            r = solve(args.a, d, s, margin=args.margin, tol=args.tol, verbose=args.v, refine=args.refine)
            if r is None:
                print(f"a={args.a} d={d} s={s}: LP failed")
                continue
            print(f"a={args.a} d={d:3d} s={s:.3f} bound={r['bound']:.6f} violB={r['violB']:.1e} violA={r['violA']:.1e} it={r['iters']} "
                  f"touch s*r={['%.3f' % (s * x) for x in r['touch_r'] if s * x < 30]}")
            sys.stdout.flush()
            out.append(r)
    if args.json:
        json.dump(out, open(args.json, "w"), indent=1)
