"""Rigorous tools: exact-rational Rayleigh / Temple bounds and verified
positive-definiteness (floating Cholesky + backward-error bound, exact input).

verified_pd: the matrix 2^30 (K(p) - 4 mu G + 16 w w^T) is assembled exactly in int64,
converted exactly to binary64 and rescaled by powers of two, so the Cholesky input B
equals D (K - 4 mu G + 16 w w^T) D - s I exactly (D diagonal powers of two, s = 2^-26).
If Cholesky completes, R^T R = B + dB with |dB| <= gamma_{n+1} |R^T||R| (Higham,
Accuracy and Stability, Thm 10.3), so lambda_min(B + sI) >= s - gamma_{n+1} ||R||_F^2 > 0.
Assumes IEEE binary64 round-to-nearest and a standard (possibly blocked / FMA) Cholesky."""
import pickle, math
from fractions import Fraction as Fr
import numpy as np
import scipy.linalg as sla

MATS = pickle.load(open("mats.pkl", "rb"))
KEYS = ("nn", "diag", "xnn", "xdiag")
U = 2.0 ** -53
SCALE = 30          # parameters and mu are dyadic multiples of 2^-SCALE... (checked)
S_SHIFT = 2.0 ** -26


def by_name(name):
    import qsl
    for s in MATS:
        if qsl.sector_name(s) == name:
            return MATS[s]
    raise KeyError(name)


def _int_scaled(x, bits):
    f = Fr(x) * (1 << bits)
    assert f.denominator == 1, ("not dyadic enough", x)
    return int(f)


def Kint(m, p, mu, w=None, M_exp=4, bits=SCALE):
    """Exact integer matrix 2^bits * (K(p) - 4 mu G [+ 2^M_exp w w^T]) - shift, as int64,
    together with the power-of-two row scaling exponents."""
    g, a, c = p
    A = np.zeros_like(m["nn"])
    for k, x in zip(KEYS, (1, g, a, c)):
        xi = _int_scaled(x, bits)
        A = A + xi * m[k]
    G = m["G"]
    A[np.diag_indices_from(A)] -= _int_scaled(4 * Fr(mu), bits) * G
    if w is not None:   # w given as int64 vector meaning w_int * 2^-12
        assert np.abs(w).max() < 2 ** 19
        A = A + (1 << (bits + M_exp - 24)) * np.outer(w, w)
    # power-of-two normalisation: row i scaled by 2^-k_i with 4^k_i ~ G_i
    k = np.round(np.log2(G.astype(float)) / 2).astype(int)
    A[np.diag_indices_from(A)] -= (S_SHIFT * 2.0 ** bits * 4.0 ** k).astype(np.int64)
    assert np.all((S_SHIFT * 2.0 ** bits * 4.0 ** k) % 1 == 0)
    return A, k


def verified_pd(m, p, mu, w=None):
    """True only if K(p) - 4 mu G (+ 16 w w^T) is certified positive definite."""
    A, k = Kint(m, p, mu, w)
    assert np.abs(A).max() < 2 ** 53
    B = A.astype(np.float64)
    assert np.array_equal(B.astype(np.int64), A)          # exact conversion
    sc = 2.0 ** (-k.astype(float))
    B = B * sc[:, None] * sc[None, :] * 2.0 ** -SCALE      # exact power-of-two scaling
    n = B.shape[0]
    try:
        R = np.linalg.cholesky(B)
    except np.linalg.LinAlgError:
        return False, None
    if not np.all(np.isfinite(R)):
        return False, None
    tiny = np.abs(R[R != 0])
    if tiny.size and tiny.min() < 2.0 ** -500:   # keep clear of underflow
        return False, None
    gam = (n + 1) * U / (1 - (n + 1) * U)
    fro2 = float(np.sum(R * R)) * (1 + 1e-6)
    err = gam * fro2
    return bool(err < S_SHIFT), err


def low_eig(m, p, k=1):
    g, a, c = (float(x) for x in p)
    K = m["nn"] + g * m["diag"] + a * m["xnn"] + c * m["xdiag"]
    d = 1.0 / np.sqrt(m["G"].astype(float))
    Hs = K * d[:, None] * d[None, :] / 4.0
    w, V = sla.eigh(Hs, subset_by_index=[0, k - 1])
    return w, V * d[:, None]


def lower_bound(m, p, margin=2.0 ** -20):
    """Certified lower bound for lambda_min of the sector at dyadic p."""
    lam = low_eig(m, p)[0][0]
    mu = Fr(int(np.floor((lam - margin) * 2 ** 26)), 2 ** 26)
    ok, err = verified_pd(m, p, mu)
    return (mu if ok else None), lam


class Ritz:
    """Fixed integer vector y (v = P y); exact pieces of the Rayleigh quotient."""

    def __init__(self, m, y, bits=46):
        s = 2.0 ** bits / np.abs(y).max() / 4
        y64 = np.round(y * s).astype(np.int64)
        self.yi = [int(v) for v in y64]
        yo = np.array(self.yi, dtype=object)
        y0 = y64 % (1 << 24)
        y1 = (y64 - y0) >> 24
        assert np.abs(y1).max() < 2 ** 24
        self.G = [int(x) for x in m["G"]]
        self.gG = sum(Gi * yi * yi for Gi, yi in zip(self.G, self.yi))
        self.Ky = {}
        self.k = {}
        for key in KEYS:
            Kk = m[key]
            assert np.abs(Kk).sum(axis=1).max() < 2 ** 38   # int64 products cannot overflow
            v = (Kk @ y1).astype(object) * (1 << 24) + (Kk @ y0).astype(object)
            self.Ky[key] = v
            self.k[key] = int(sum(v * yo))

    def rho(self, p):
        g, a, c = (Fr(x) for x in p)
        num = self.k["nn"] + g * self.k["diag"] + a * self.k["xnn"] + c * self.k["xdiag"]
        return num / (4 * self.gG)

    def temple(self, p, beta):
        """Exact (rho, lower) with lambda_min in [lower, rho] given lambda_2 >= beta."""
        g, a, c = (Fr(x) for x in p)
        D = 1
        for x in (g, a, c):
            D = D * x.denominator // math.gcd(D, x.denominator)
        coef = [D, int(g * D), int(a * D), int(c * D)]
        v = sum(cf * self.Ky[key] for cf, key in zip(coef, KEYS))   # D * K y (ints)
        # ||4 H v||^2 = (Ky)^T G^{-1} (Ky); ||v||^2 = gG
        num = sum(Fr(int(x) * int(x), Gi) for x, Gi in zip(v, self.G))
        hv2 = num / (16 * D * D * self.gG)       # ||H v||^2 / ||v||^2
        rho = self.rho(p)
        eps2 = hv2 - rho * rho
        assert eps2 >= 0
        beta = Fr(beta)
        assert rho < beta
        return rho, rho - eps2 / (beta - rho)
