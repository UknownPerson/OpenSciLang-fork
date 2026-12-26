"""Harmonic (rigid-molecule) vibrational free energy of TIP4P-family water clusters.

Usage:
  python harmonic.py FILE.xyz ...            one line per structure (energy, ZPE, F_vib(T), F_rot(T))
  python harmonic.py --control                small checks of units and of the Hessian

Each structure is first relaxed tightly as rigid molecules in the model named in its comment
(model=tip4p | tip4p-2005 | tip4p-ice).  The Hessian in the 6N coordinates (centre of mass,
small rotation about the centre of mass) is obtained by central differences of the analytic
forces and torques; the mass matrix is block diagonal (total mass, inertia tensor).  The six
smallest |eigenvalues| (overall translation and rotation) are removed.
Free energies are quantum harmonic oscillators:  sum_k [e_k/2 + RT ln(1 - exp(-e_k/RT))],
plus the classical rigid-rotor term of the whole cluster, -RT ln[sqrt(pi IA IB IC) (8 pi^2 kT/h^2)^1.5].
Masses: O 15.9994, H 1.00794, D 2.01410 u.  Only numpy and scipy are needed.
"""
import sys
import numpy as np
from scipy.optimize import minimize

R = 8.314462618e-3            # kJ/(mol K)
KE = 1389.3526                # value used by the topic's water.py (fits the CCD energies)
CM = 0.01196265654            # kJ/mol per cm^-1  (h c N_A)
TEMPS = (50.0, 100.0, 150.0)

def lj(sig, eps_k):
    e = eps_k * R
    return 4 * e * sig**12, 4 * e * sig**6

MODELS = {   # q_H, d_OM, A, C
    "tip4p": (0.52, 0.15, 600e3 * 4.184, 610.0 * 4.184),
    "tip4p-2005": (0.5564, 0.1546) + lj(3.1589, 93.2),
    "tip4p-ice": (0.5897, 0.1577) + lj(3.1668, 106.1),
}

def read_xyz(path):
    with open(path) as f:
        lines = f.read().split("\n")
    n = int(lines[0].split()[0])
    rows = [l.split() for l in lines[2:2 + n]]
    assert [r[0] for r in rows] == ["O", "H", "H"] * (n // 3), path
    xyz = np.array([[float(v) for v in r[1:4]] for r in rows]).reshape(-1, 3, 3)
    model = "tip4p"
    for tok in lines[1].split():
        if tok.startswith("model="):
            model = tok[6:]
    return model, xyz

def masses(heavy=False):
    return np.array([15.9994, 2.01410 if heavy else 1.00794, 2.01410 if heavy else 1.00794])

def efg(mol, model, m=masses()):
    """Energy, net force on each molecule, torque about each molecule's centre of mass."""
    qh, dom, A, C = MODELS[model]
    o, h1, h2 = mol[:, 0], mol[:, 1], mol[:, 2]
    b = (h1 - o) + (h2 - o)
    msite = o + dom * b / np.linalg.norm(b, axis=1)[:, None]
    pos = np.stack([h1, h2, msite], 1)
    q = np.array([qh, qh, -2 * qh])
    nm = len(mol)
    iu, ju = np.triu_indices(nm, 1)
    d = o[iu] - o[ju]
    r2 = (d * d).sum(1)
    ir6 = 1 / r2**3
    e = (A * ir6 * ir6 - C * ir6).sum()
    f = ((12 * A * ir6 * ir6 - 6 * C * ir6) / r2)[:, None] * d
    Fo = np.zeros_like(o)
    np.add.at(Fo, iu, f); np.add.at(Fo, ju, -f)
    Fs = np.zeros_like(pos)
    for a in range(3):
        for c in range(3):
            d = pos[iu, a] - pos[ju, c]
            r = np.sqrt((d * d).sum(1))
            qq = KE * q[a] * q[c]
            e += (qq / r).sum()
            f = (qq / r**3)[:, None] * d
            np.add.at(Fs[:, a], iu, f); np.add.at(Fs[:, c], ju, -f)
    com = (mol * m[None, :, None]).sum(1) / m.sum()
    net = Fo + Fs.sum(1)
    tor = np.cross(o - com, Fo) + np.cross(pos - com[:, None], Fs).sum(1)
    return e, net, tor, com

def rotate(v, w):
    th = np.linalg.norm(w, axis=-1)[..., None, None]
    n = w[..., None, :] / np.maximum(th, 1e-300)
    c, s = np.cos(th), np.sin(th)
    return v * c + np.cross(n, v) * s + n * (n * v).sum(-1, keepdims=True) * (1 - c)

def relax(mol, model, gtol=1e-7):
    m = masses()
    com0 = (mol * m[None, :, None]).sum(1) / m.sum()
    rel0, nm = mol - com0[:, None], len(mol)
    def build(x):
        x = x.reshape(nm, 6)
        return rotate(rel0, x[:, 3:]) + (com0 + x[:, :3])[:, None]
    def fun(x):
        w = x.reshape(nm, 6)[:, 3:]
        e, f, t, _ = efg(build(x), model)
        g = np.empty_like(w)
        for i in range(nm):
            W = np.array([[0, -w[i, 2], w[i, 1]], [w[i, 2], 0, -w[i, 0]], [-w[i, 1], w[i, 0], 0]])
            a = np.linalg.norm(w[i])
            J = np.eye(3) + 0.5 * W if a < 1e-8 else \
                np.eye(3) + (1 - np.cos(a)) / a**2 * W + (a - np.sin(a)) / a**3 * W @ W
            g[i] = -J.T @ t[i]
        return e, np.concatenate([-f, g], 1).ravel()
    res = minimize(fun, np.zeros(6 * nm), jac=True, method="L-BFGS-B",
                   options={"maxiter": 50000, "maxcor": 50, "gtol": gtol, "ftol": 1e-16})
    out = build(res.x)
    e, f, t, _ = efg(out, model)
    return out, e, max(np.abs(f).max(), np.abs(t).max())

def hessian(mol, model, h=1e-4):
    m = masses()
    nm = len(mol)
    _, _, _, com = efg(mol, model)
    H = np.zeros((6 * nm, 6 * nm))
    for i in range(nm):
        for k in range(6):
            g = []
            for s in (1, -1):
                x = mol.copy()
                if k < 3:
                    x[i, :, k] += s * h
                else:
                    w = np.zeros(3); w[k - 3] = s * h
                    x[i] = rotate((mol[i] - com[i])[None], w[None])[0] + com[i]
                _, f, t, _ = efg(x, model)
                g.append(np.concatenate([-f, -t], 1).ravel())
            H[:, 6 * i + k] = (g[0] - g[1]) / (2 * h)
    return 0.5 * (H + H.T), com

def modes(mol, model, H, com, heavy=False):
    """Wavenumbers (cm^-1, negative = imaginary) of the internal modes, and the six removed ones."""
    m = masses(heavy)
    nm = len(mol)
    Mh = np.zeros_like(H)               # inverse square root of the mass matrix
    for i in range(nm):
        # centre of mass shifts slightly with D; the rotation pivot of the Hessian stays at the
        # H2O centre of mass.  Use the exact kinetic-energy matrix about that pivot.
        r = mol[i] - com[i]
        M = m.sum()
        S = (m[:, None] * r).sum(0)                       # first moment about the pivot
        I = (m[:, None, None] * ((r * r).sum(1)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])).sum(0)
        Sx = np.array([[0, -S[2], S[1]], [S[2], 0, -S[0]], [-S[1], S[0], 0]])
        K = np.block([[M * np.eye(3), -Sx], [Sx, I]])   # T = 1/2 [v w] K [v w]^T
        wv, U = np.linalg.eigh(K)
        Mh[6 * i:6 * i + 6, 6 * i:6 * i + 6] = U @ np.diag(wv**-0.5) @ U.T
    lam = np.linalg.eigvalsh(Mh @ H @ Mh)               # kJ/mol/(u A^2)
    nu = np.sign(lam) * np.sqrt(np.abs(lam)) * 1e13 / (2 * np.pi * 2.99792458e10)
    order = np.argsort(np.abs(nu))
    return nu[np.sort(order[6:])], nu[order[:6]]

def f_vib(nu, T):
    e = nu * CM
    if T == 0:
        return 0.5 * e.sum()
    return (0.5 * e + R * T * np.log1p(-np.exp(-e / (R * T)))).sum()

def f_rot(mol, T, heavy=False):
    m = np.tile(masses(heavy), len(mol))
    x = mol.reshape(-1, 3)
    c = (x * m[:, None]).sum(0) / m.sum()
    r = x - c
    I = (m[:, None, None] * ((r * r).sum(1)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])).sum(0)
    # 8 pi^2 I k T / h^2 with I in u A^2:  = I * T * 0.0241798... (dimensionless per u A^2 K)
    k = 8 * np.pi**2 * 1.66053906660e-47 * 1.380649e-23 / 6.62607015e-34**2
    return -R * T * np.log(np.sqrt(np.pi * np.prod(np.linalg.eigvalsh(I) * k * T)))

def analyse(path):
    model, mol = read_xyz(path)
    e0, _, _, _ = efg(mol, model)
    mol, e, res = relax(mol, model)
    H, com = hessian(mol, model)
    nu, zero = modes(mol, model, H, com)
    nud, _ = modes(mol, model, H, com, heavy=True)
    out = {"file": path.replace("\\", "/").split("/")[-1], "model": model, "n": len(mol),
           "E_file": e0, "E": e, "resid": res, "n_imag": int((nu < 0).sum()), "nu_min": nu.min(),
           "nu_max": nu.max(), "zero_max": np.abs(zero).max(), "zpe": f_vib(nu, 0), "zpe_D": f_vib(nud, 0)}
    for T in TEMPS:
        out[f"F{T:.0f}"] = f_vib(nu, T) + f_rot(mol, T)
        out[f"FD{T:.0f}"] = f_vib(nud, T) + f_rot(mol, T, True)
    return out

def control():
    # 1) water monomer rotational constants for the rigid geometry (O-H 0.9572 A, 104.52 deg)
    a = np.radians(104.52) / 2
    mol = np.array([[[0, 0, 0], [0.9572 * np.sin(a), 0, 0.9572 * np.cos(a)],
                     [-0.9572 * np.sin(a), 0, 0.9572 * np.cos(a)]]])
    m = masses(); x = mol[0]; c = (x * m[:, None]).sum(0) / m.sum(); r = x - c
    I = (m[:, None, None] * ((r * r).sum(1)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])).sum(0)
    B = 6.62607015e-34 / (8 * np.pi**2 * 2.99792458e10 * np.linalg.eigvalsh(I) * 1.66053906660e-47)
    print("monomer rotational constants (cm^-1):", np.round(B, 3))
    # 2) TIP4P hexamer-size check: Hessian with two step sizes, and comparison with FD of energies
    rng = np.random.default_rng(1)
    for path in sys.argv[2:]:
        model, mol = read_xyz(path)
        mol, e, res = relax(mol, model)
        H1, com = hessian(mol, model, 1e-4)
        H2, _ = hessian(mol, model, 1e-3)
        nu1, z1 = modes(mol, model, H1, com); nu2, _ = modes(mol, model, H2, com)
        # energy second differences along random directions in the same coordinates
        errs = []
        for _ in range(3):
            v = rng.normal(size=H1.shape[0]); v /= np.linalg.norm(v)
            def E(s):
                x = mol.copy(); y = v.reshape(-1, 6) * s
                x = rotate(x - com[:, None], y[:, 3:]) + (com + y[:, :3])[:, None]
                return efg(x, model)[0]
            hs = 2e-3
            d2 = (E(hs) - 2 * E(0) + E(-hs)) / hs**2
            errs.append((d2, v @ H1 @ v))
        print(f"{path}: E={e:.4f} resid={res:.1e} removed |nu|max={np.abs(z1).max():.2f} "
              f"max|dnu| h=1e-4 vs 1e-3: {np.abs(nu1 - nu2).max():.3f} cm-1; "
              "v.H.v FD-energy vs Hessian: " + ", ".join(f"{a:.3f}/{b:.3f}" for a, b in errs))
        print("  lowest/highest internal wavenumbers:", np.round(nu1[:3], 2), np.round(nu1[-3:], 1))

if __name__ == "__main__":
    if sys.argv[1] == "--control":
        control()
        sys.exit()
    keys = ["E", "zpe", "F50", "F100", "F150", "zpe_D", "FD150"]
    print("file model n E_file E_relaxed resid n_imag nu_min nu_max removed_max " + " ".join(keys[1:]))
    for p in sys.argv[1:]:
        o = analyse(p)
        print(f"{o['file']} {o['model']} {o['n']} {o['E_file']:.4f} {o['E']:.4f} {o['resid']:.1e} "
              f"{o['n_imag']} {o['nu_min']:.2f} {o['nu_max']:.1f} {o['zero_max']:.2f} "
              + " ".join(f"{o[k]:.3f}" for k in keys[1:]), flush=True)
