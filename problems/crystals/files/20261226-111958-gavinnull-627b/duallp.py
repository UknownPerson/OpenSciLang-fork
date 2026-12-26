"""Floating-point search for a capped dual measure (not part of the proof; certify.py checks the output).

Shells on radii 0.80, 0.80+dr, ..., R; uniform density tau/(4 pi) beyond R. Minimise sum w V(r) + tau * int_R^inf V r^2 dr
subject to F(k) >= eta on a k grid refined by cutting planes, and (optional) mass(|x| <= rhi) <= K.
Usage: python duallp.py K|none rhi dr R   ->  writes cap_K<K>_r<rhi>.json
"""
import sys, numpy as np
from scipy.optimize import linprog

def V(r): return r**-12 - 2*r**-6

def solve(K=None, rhi=1.2, R=5.0, dr=0.005, rlo=0.80, kmax=300.0, rounds=60, eta=3e-4, verbose=True):
    r = np.arange(rlo, R + 1e-9, dr)
    n = len(r)
    tail = R**-9/9 - 2*R**-3/3
    c = np.concatenate([V(r), [tail]])
    def rows(k):
        k = np.asarray(k, float)
        A = np.sinc(np.outer(k, r)/np.pi)
        kk = np.where(k == 0, 1, k)
        ball = np.where(k == 0, R**3/3, (np.sin(kk*R) - kk*R*np.cos(kk*R))/kk**3)
        return np.hstack([A, -ball[:, None]])
    ks = np.concatenate([[0.0], np.arange(0.2, 120, 0.2)])
    kfine = np.arange(0.001, kmax + 50, 0.004)
    for it in range(rounds):
        A = rows(ks)
        Aub = -A; bub = np.ones(len(ks)) - eta
        if K is not None:
            cap = np.concatenate([(r <= rhi + 1e-12).astype(float), [0.0]])
            Aub = np.vstack([Aub, cap]); bub = np.append(bub, K)
        res = linprog(c, A_ub=Aub, b_ub=bub, bounds=(0, None), method='highs-ds')
        if res.status != 0:
            print('LP status', res.status, res.message); break
        x = res.x; val = res.fun/2
        F = 1 + np.concatenate([rows(kfine[j:j+5000]) @ x for j in range(0, len(kfine), 5000)])
        viol = F.min()
        if verbose:
            print(f"round {it} value {res.fun/2:.6f} minF {viol:.2e} nk {len(ks)}", flush=True)
        if viol > 0: break
        # add local minima that are negative
        idx = np.where((F[1:-1] < F[:-2]) & (F[1:-1] <= F[2:]) & (F[1:-1] < 1e-6))[0] + 1
        ks = np.unique(np.concatenate([ks, kfine[idx]]))
    return val, r, x

if __name__ == '__main__':
    K = None if sys.argv[1] == 'none' else float(sys.argv[1])
    rhi = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
    dr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01
    R = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0
    val, r, x = solve(K, rhi, R=R, dr=dr)
    w = x[:-1]
    print("tau", x[-1])
    big = np.where(w > 1e-4)[0]
    for i in big: print(f"  r={r[i]:.4f} w={w[i]:.4f}")
    print("mass r<=rhi", w[r <= rhi + 1e-12].sum())
    import json
    from fractions import Fraction as Fr
    D = 2**40
    sh = [[str(Fr(round(r[i]*1000), 1000)), str(Fr(int(np.floor(w[i]*D)), D))] for i in range(len(w)) if w[i] > 0]
    tau = Fr(int(np.floor(x[-1]*D)), D)
    out = {"R": str(Fr(R).limit_denominator(1000)), "tau": str(tau), "shells": sh, "lam": "1",
           "cap_radius": str(Fr(rhi).limit_denominator(1000)), "K": str(Fr(K).limit_denominator(1000)) if K else "1000"}
    json.dump(out, open(f"cap_K{sys.argv[1]}_r{rhi}.json", "w"), indent=0)
