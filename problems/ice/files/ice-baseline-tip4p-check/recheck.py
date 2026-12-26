"""Independent recheck of TIP4P-family energies and ice cores (written from the model papers,
not from water.py).  Usage:
  python recheck.py ccd DIR        # compare TIP4P energies with CCD files TIP4P-N.xyz in DIR
  python recheck.py baseline DIR   # recompute energies, residual forces and ice cores of DIR/*.xyz
  python recheck.py cross DIR N1,N2,... [OUTDIR]   # relax each structure in the other two models
  python recheck.py relax IN.xyz MODEL OUT.xyz
Rigid four-site models; the M site lies on the H-O-H bisector of the given geometry.
"""
import glob, os, sys
import numpy as np
from scipy.special import sph_harm_y

R = 8.314462618e-3            # kJ/(mol K)
KCAL = 4.184                  # kJ per kcal
KE = 1389.35457               # e^2/(4 pi eps0) N_A in kJ/mol*A (CODATA)

def lj_from_sigma(sig, eps_over_k):
    eps = eps_over_k * R
    return 4 * eps * sig**12, 4 * eps * sig**6

# (q_H, d_OM [A], A, C)  with  E_LJ = A/r^12 - C/r^6  in kJ/mol
MODELS = {
    # Jorgensen et al., J. Chem. Phys. 79, 926 (1983), Table I: A = 600e3 kcal A^12/mol, C = 610 kcal A^6/mol
    "tip4p": (0.52, 0.15, 600e3 * KCAL, 610.0 * KCAL),
    # Abascal & Vega, J. Chem. Phys. 123, 234505 (2005): sigma 3.1589 A, eps/k 93.2 K
    "tip4p-2005": (0.5564, 0.1546) + lj_from_sigma(3.1589, 93.2),
    # Abascal et al., J. Chem. Phys. 122, 234511 (2005): sigma 3.1668 A, eps/k 106.1 K
    "tip4p-ice": (0.5897, 0.1577) + lj_from_sigma(3.1668, 106.1),
}

def read_xyz(path):
    with open(path) as f:
        lines = f.read().split("\n")
    n = int(lines[0].split()[0])
    xyz = np.array([[float(v) for v in l.split()[1:4]] for l in lines[2:2 + n]])
    el = [l.split()[0] for l in lines[2:2 + n]]
    assert el[0::3] == ["O"] * (n // 3) and el[1::3] == el[2::3] == ["H"] * (n // 3), path
    return lines[1], xyz.reshape(-1, 3, 3)   # (molecule, O/H1/H2, xyz)

def sites(mol, model, ke=KE):
    qh, dom, _, _ = MODELS[model]
    o, h1, h2 = mol[:, 0], mol[:, 1], mol[:, 2]
    b = (h1 - o) + (h2 - o)
    m = o + dom * b / np.linalg.norm(b, axis=1)[:, None]
    pos = np.stack([h1, h2, m], 1)                       # charged sites
    q = np.array([qh, qh, -2 * qh])
    return pos, q

def energy_forces(mol, model, ke=KE, full=False):
    """Total energy (kJ/mol) and, per molecule, max |net force| and |net torque about O|."""
    _, _, A, C = MODELS[model]
    nm = len(mol)
    pos, q = sites(mol, model)
    o = mol[:, 0]
    iu, ju = np.triu_indices(nm, 1)
    # LJ between O atoms
    d = o[iu] - o[ju]
    r2 = (d * d).sum(1)
    ir6 = 1 / r2**3
    e = (A * ir6 * ir6 - C * ir6).sum()
    fo = ((12 * A * ir6 * ir6 - 6 * C * ir6) / r2)[:, None] * d
    F_o = np.zeros_like(o)
    np.add.at(F_o, iu, fo); np.add.at(F_o, ju, -fo)
    # Coulomb between charged sites of different molecules
    F_s = np.zeros_like(pos)
    for a in range(3):
        for b in range(3):
            d = pos[iu, a] - pos[ju, b]
            r = np.sqrt((d * d).sum(1))
            qq = ke * q[a] * q[b]
            e += (qq / r).sum()
            f = (qq / r**3)[:, None] * d
            np.add.at(F_s[:, a], iu, f); np.add.at(F_s[:, b], ju, -f)
    # M-site force is redistributed implicitly: net force and torque of the rigid molecule
    # do not depend on how a massless site is attached.
    net = F_o + F_s.sum(1)
    tor = np.cross(pos - o[:, None], F_s).sum(1)
    if full:
        return e, net, tor
    return e, np.abs(np.linalg.norm(net, axis=1)).max(), np.linalg.norm(tor, axis=1).max()

def rotate(v, w):
    """Rotate vectors v (N,k,3) by rotation vectors w (N,3) (Rodrigues)."""
    th = np.linalg.norm(w, axis=1)[:, None, None]
    n = w[:, None, :] / np.maximum(th, 1e-300)
    c, s = np.cos(th), np.sin(th)
    return v * c + np.cross(n, v) * s + n * (n * v).sum(2, keepdims=True) * (1 - c)

def relax(mol, model, gtol=1e-3):
    """Rigid-body local minimisation (L-BFGS); returns relaxed molecules, energy, largest |force|."""
    from scipy.optimize import minimize
    o0, rel0, nm = mol[:, 0].copy(), mol - mol[:, :1], len(mol)
    def build(x):
        x = x.reshape(nm, 6)
        return rotate(rel0, x[:, 3:]) + (o0 + x[:, :3])[:, None]
    def fun(x):
        x6 = x.reshape(nm, 6)
        e, f, t = energy_forces(build(x), model, full=True)
        w = x6[:, 3:]; th = np.linalg.norm(w, axis=1)
        # gradient wrt rotation vector = -J_l(w)^T torque
        g_rot = np.empty_like(w)
        for i in range(nm):
            W = np.array([[0, -w[i, 2], w[i, 1]], [w[i, 2], 0, -w[i, 0]], [-w[i, 1], w[i, 0], 0]])
            a = th[i]
            if a < 1e-8:
                J = np.eye(3) + 0.5 * W
            else:
                J = np.eye(3) + (1 - np.cos(a)) / a**2 * W + (a - np.sin(a)) / a**3 * W @ W
            g_rot[i] = -J.T @ t[i]
        return e, np.concatenate([-f, g_rot], 1).ravel()
    res = minimize(fun, np.zeros(6 * nm), jac=True, method="L-BFGS-B",
                   options={"maxiter": 20000, "maxcor": 30, "gtol": gtol, "ftol": 1e-15})
    m = build(res.x)
    e, f, t = energy_forces(m, model, full=True)
    return m, e, max(np.abs(f).max(), np.abs(t).max())

def chillplus(mol, rc=3.5, nearest4=False):
    """CHILL+ (Nguyen & Molinero 2015) on O atoms; returns per-molecule labels and symmetric adjacency.
    Default: all O within rc are neighbours and only 4-coordinated molecules are classified.
    nearest4=True: keep at most the 4 nearest O within rc (convention of the topic's water.py)."""
    o = mol[:, 0]
    n = len(o)
    D = np.linalg.norm(o[:, None] - o[None], axis=2)
    np.fill_diagonal(D, np.inf)
    nb = [np.where(D[i] < rc)[0] for i in range(n)]
    if nearest4:
        nb = [j[np.argsort(D[i, j])][:4] for i, j in enumerate(nb)]
    q = np.zeros((n, 7), complex)
    for i in range(n):
        if len(nb[i]) == 0:
            continue
        v = o[nb[i]] - o[i]
        r = np.linalg.norm(v, axis=1)
        th = np.arccos(np.clip(v[:, 2] / r, -1, 1)); ph = np.arctan2(v[:, 1], v[:, 0])
        q[i] = [sph_harm_y(3, m, th, ph).sum() for m in range(-3, 4)]
    qn = q / np.maximum(np.linalg.norm(q, axis=1), 1e-30)[:, None]
    lab = []
    for i in range(n):
        c = np.array([np.real(np.vdot(qn[j], qn[i])) for j in nb[i]])
        st = int((c <= -0.8).sum()); ec = int(((c >= -0.35) & (c <= 0.25)).sum())
        L = "other"
        if len(nb[i]) == 4:
            if ec == 4: L = "hydrate"
            elif ec == 3: L = "int-hydrate"
            elif st == 4: L = "cubic"
            elif st == 3 and ec == 1: L = "hexagonal"
            # simplified: the neighbour conditions of Nguyen & Molinero (2015), Table 1, are not
            # applied, so "int-ice" here over-counts; the record does not use these columns
            elif st == 3 and ec == 0: L = "int-ice"
            elif st == 2: L = "int-ice"
        lab.append(L)
    adj = [set(x) for x in nb]
    for i in range(n):
        for j in nb[i]:
            adj[j].add(i)
    return lab, adj

def largest_cluster(flag, nb):
    seen, best = set(), 0
    for s in range(len(flag)):
        if not flag[s] or s in seen:
            continue
        stack, size = [s], 0
        seen.add(s)
        while stack:
            i = stack.pop(); size += 1
            for j in nb[i]:
                if flag[j] and j not in seen:
                    seen.add(j); stack.append(j)
        best = max(best, size)
    return best

def ice_core(mol, rc=3.5, classes=("cubic", "hexagonal", "int-ice"), nearest4=False):
    lab, nb = chillplus(mol, rc, nearest4)
    return largest_cluster([l in classes for l in lab], nb)

ICE, CRYST = ("cubic", "hexagonal", "int-ice"), ("cubic", "hexagonal")
CORE_COLS = "Ic+Ih+int@3.3/3.5/3.7, Ic+Ih@3.5, Ic+Ih@3.5-nearest4"

def cores(mol):
    return [ice_core(mol, rc, ICE) for rc in (3.3, 3.5, 3.7)] + [ice_core(mol, 3.5, CRYST), ice_core(mol, 3.5, CRYST, True)]

def model_of(head):
    """Model named in the XYZ comment line, e.g. 'model=tip4p n=6 E=...'."""
    for w in head.split():
        if w.startswith("model="):
            return w[6:]

def write_xyz(path, mr, model, e, src):
    with open(path, "w", newline="\n") as f:
        f.write("%d\nmodel=%s n=%d E=%.6f kJ/mol relaxed from %s\n" % (3 * len(mr), model, len(mr), e, src))
        for m in mr:
            for el, p in zip("OHH", m):
                f.write("%s %.10f %.10f %.10f\n" % (el, *p))

if __name__ == "__main__":
    task, folder = sys.argv[1], sys.argv[2]
    if task == "ccd":
        for nw in range(2, 22):
            head, mol = read_xyz(os.path.join(folder, "TIP4P-%d.xyz" % nw))
            ref = float(head.split("=")[1].split()[0])
            row = [energy_forces(mol, "tip4p", ke)[0] - ref for ke in (KE, 1389.352, 332.17752 * KCAL)]
            print("N=%2d  E_ccd=%14.6f  dE(KE=1389.35457)=%+.5f  dE(KE=1389.352)=%+.5f  dE(332.17752 kcal)=%+.5f"
                  % (nw, ref, *row))
    elif task == "baseline":
        print("ice-core columns:", CORE_COLS)
        for p in sorted(glob.glob(os.path.join(folder, "*.xyz"))):
            name = os.path.basename(p)[:-4]
            head, mol = read_xyz(p)
            m = model_of(head)
            line = "%-20s core=%s" % (name, cores(mol))
            if m in MODELS:
                e, f, t = energy_forces(mol, m)
                hdr = float(head.split("E=")[1].split()[0])
                line += "  E(%s)=%.4f  E-header=%+.4f  max|F|=%.1e max|T|=%.1e" % (m, e, e - hdr, f, t)
            print(line)
    elif task == "relax":     # recheck.py relax IN.xyz MODEL OUT.xyz
        _, mol = read_xyz(folder)
        mr, e, g = relax(mol, sys.argv[3])
        write_xyz(sys.argv[4], mr, sys.argv[3], e, os.path.basename(folder))
        print("%s -> %s: E=%.4f max|grad|=%.1e core=%s" % (os.path.basename(folder), sys.argv[3], e, g, cores(mr)))
    elif task == "cross":
        # relax each TIP4P-family structure in the two other TIP4P-family models; an endpoint is
        # "same" as another structure if the energies agree within 0.01 kJ/mol and the sorted O-O
        # distances within 0.01 A.  Endpoints that differ from the baseline structure of the target
        # model are written to OUTDIR (optional 4th argument), one file per distinct endpoint.
        fam = ("tip4p", "tip4p-2005", "tip4p-ice")
        outdir = sys.argv[4] if len(sys.argv) > 4 else None
        def desc(m):
            o = m[:, 0]
            return np.sort(np.linalg.norm(o[:, None] - o[None], axis=2)[np.triu_indices(len(o), 1)])
        def same(a, b):
            return abs(a[0] - b[0]) < 0.01 and np.abs(a[1] - b[1]).max() < 0.01
        for nw in (int(x) for x in sys.argv[3].split(",")):
            for kind in ("", "-ice"):
                base = {}
                for m in fam:
                    _, bm = read_xyz(os.path.join(folder, "%s-n%d%s.xyz" % (m, nw, kind)))
                    base[m] = (energy_forces(bm, m)[0], desc(bm))
                found = {m: [] for m in fam}     # distinct new endpoints per target model
                for src in fam:
                    _, mol = read_xyz(os.path.join(folder, "%s-n%d%s.xyz" % (src, nw, kind)))
                    for tgt in fam:
                        if tgt == src:
                            continue
                        mr, e, g = relax(mol, tgt)
                        d = (e, desc(mr))
                        if same(d, base[tgt]):
                            where = "same as baseline %s-n%d%s" % (tgt, nw, kind)
                        else:
                            prev = [nm for nm, dd in found[tgt] if same(d, dd)]
                            if prev:
                                where = "same as %s" % prev[0]
                            else:
                                nm = "%s-n%d%s-from-%s.xyz" % (tgt, nw, kind, src)
                                found[tgt].append((nm, d))
                                where = "new: %s" % nm
                                if outdir:
                                    write_xyz(os.path.join(outdir, nm), mr, tgt, e, "%s-n%d%s.xyz" % (src, nw, kind))
                        print("n=%3d %-4s %-10s -> %-10s E_relaxed=%.4f  max|grad|=%.1e  core=%s  %s"
                              % (nw, kind or "-", src, tgt, e, g, cores(mr), where), flush=True)
