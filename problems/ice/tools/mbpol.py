#!/usr/bin/env python3
"""Relax water clusters in the MB-pol model, which includes many-body forces and flexible molecules.
用 MB-pol 模型重新优化水团簇。该模型考虑多个分子之间的共同作用，分子可以变形。

  mbpol.py check FILE...           energy with the positions as they are
  mbpol.py relax FILE... -d DIR    move to the nearest minimum; writes DIR/NAME.xyz
  mbpol.py vibrations FILE...      zero-point energy and harmonic free energy of relaxed structures (needs numpy)

This needs the program MBX, which is free for education, research and non-profit use under its own license:
  git clone https://github.com/paesanilab/MBX && cd MBX
  autoreconf -fi && ./configure --enable-shared --prefix=PREFIX && make -j4 install
  export MBX_LIB=PREFIX/lib/libmbx.so
It needs g++, autoconf, automake, libtool and FFTW, and compiles for up to an hour. OMP_NUM_THREADS sets the number
of threads. The energy is given in kJ/mol relative to separate molecules at rest, without vibrations.
"""
import argparse, ctypes, json, math, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import water

KCAL = 4.184
SETTINGS = {"MBX": {"box": [], "twobody_cutoff": 100.0, "threebody_cutoff": 7.0, "dipole_tolerance": 1e-10, "dipole_method": "cg", "dipole_max_it": 200,
                    "alpha_ewald_elec": 0.0, "grid_density_elec": 2.5, "spline_order_elec": 6, "alpha_ewald_disp": 0.0, "grid_density_disp": 2.5, "spline_order_disp": 6,
                    "ttm_pairs": [], "ignore_2b_poly": [], "ignore_3b_poly": []}}


class System:
    def __init__(self, mols):
        self.lib, self.atoms = ctypes.CDLL(os.environ["MBX_LIB"]), 3 * len(mols)
        n = len(mols)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "mbx.json"
            path.write_text(json.dumps(SETTINGS))
            names = lambda x: (ctypes.c_char_p * len(x))(*x)
            self.lib.initialize_system_py_((ctypes.c_double * (9 * n))(*flat(mols)), (ctypes.c_int * n)(*[3] * n), names([b"O", b"H", b"H"] * n), names([b"h2o"] * n),
                                           ctypes.byref(ctypes.c_int(n)), ctypes.c_char_p(str(path).encode()))

    def gradient(self, x):
        e, g = ctypes.c_double(), (ctypes.c_double * len(x))()
        self.lib.get_energy_g_((ctypes.c_double * len(x))(*x), ctypes.byref(ctypes.c_int(self.atoms)), ctypes.byref(e), g)
        return e.value * KCAL, [y * KCAL for y in g]

    def close(self):
        self.lib.finalize_system_()


def flat(mols):
    return [c for m in mols for p in m for c in p]


def vibrations(system, x, step=0.005):
    """Wavenumbers in 1/cm of all vibrations in the harmonic approximation, without shifts and rotations of the cluster."""
    import numpy as np
    rows = []
    for i in range(len(x)):
        g = [system.gradient(x[:i] + [x[i] + s] + x[i + 1:])[1] for s in (step, -step)]
        rows.append((np.array(g[0]) - np.array(g[1])) / (2 * step))
    mass = np.tile(np.repeat([15.9949146, 1.00782503, 1.00782503], 3), len(x) // 9) ** 0.5
    h = np.array(rows) / np.outer(mass, mass)
    h = (h + h.T) / 2
    place = np.array(x).reshape(-1, 3)
    weight = mass[::3]
    place = place - (place * weight[:, None] ** 2).sum(0) / (weight ** 2).sum()
    fixed = [np.outer(weight, axis).ravel() for axis in np.eye(3)] + [(np.cross(axis, place) * weight[:, None]).ravel() for axis in np.eye(3)]
    q = np.linalg.qr(np.array(fixed).T)[0]
    keep = np.eye(len(x)) - q @ q.T
    values = np.linalg.eigvalsh(keep @ h @ keep)
    values = np.delete(values, np.argsort(abs(values))[:6])
    # kJ/mol / (angstrom^2 u) = 1e26 / s^2
    return (np.sign(values) * np.sqrt(abs(values)) * 1e13 / (2 * math.pi * 2.99792458e10)).tolist()


def free_energy(waves, kelvin):
    """Harmonic vibrational free energy in kJ/mol. At 0 K this is the zero-point energy."""
    total = 0.0
    for w in waves:
        e = 0.01196265 * w
        total += e / 2 + (0.00831446262 * kelvin * math.log(-math.expm1(-e / (0.00831446262 * kelvin))) if kelvin else 0)
    return total


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=["check", "relax", "vibrations"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("-d", "--directory", default=".")
    a = ap.parse_args()
    if not os.environ.get("MBX_LIB"):
        sys.exit("set MBX_LIB to the path of libmbx.so; see mbpol.py --help")
    for file in a.files:
        _, mols = next(water.read(file))
        system, x = System(mols), flat(mols)
        if a.do == "relax":
            x, e, force = water.descend(x, system.gradient, lambda p, s: [u + v for u, v in zip(p, s)], 0.05)
        else:
            e, g = system.gradient(x)
            force = max(map(abs, g))
        waves = vibrations(system, x) if a.do == "vibrations" else []
        system.close()
        mols = [[x[9 * i + 3 * k:9 * i + 3 * k + 3] for k in range(3)] for i in range(len(mols))]
        kind, core = water.ice(mols)
        if a.do == "relax":
            water.write(Path(a.directory) / Path(file).name, mols, f"model=mb-pol n={len(mols)} E={e:.4f} kJ/mol")
        print(f"{file}: mb-pol  n = {len(mols)}  E = {e:.4f} kJ/mol  per molecule {e / len(mols):.4f}  Ih {kind.count('Ih')}  Ic {kind.count('Ic')}  largest group {len(core)}  "
              f"ice core: {'yes' if len(core) >= water.CORE else 'no'}  largest force {force:.3g}", flush=True)
        if waves:
            real = [w for w in waves if w > 0]
            print(f"  {len(waves)} vibrations, {len(waves) - len(real)} imaginary, highest {max(real):.0f} 1/cm. Energy with vibrations: "
                  + ", ".join(f"{t} K {e + free_energy(real, t):.2f}" for t in (0, 50, 100, 150)), flush=True)


if __name__ == "__main__":
    main()
