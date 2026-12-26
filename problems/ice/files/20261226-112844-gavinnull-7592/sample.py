"""Nearby minima of one structure: random rigid-body kicks, relaxation, harmonic free energy.

  python sample.py IN.xyz OUT.xyz K SIGMA_T SIGMA_R SEED

Each of the K samples moves every molecule by a normal random displacement (SIGMA_T angstrom per
coordinate) and rotation (SIGMA_R radian per component), relaxes it with harmonic.relax and
computes E, ZPE and F(T) as harmonic.py does.  The minima are appended to OUT.xyz
(model=... E=... in the comment) so that water.py check can find their ice cores.
"""
import sys
import numpy as np
from harmonic import read_xyz, relax, hessian, modes, f_vib, f_rot, rotate, masses, TEMPS

def main():
    inp, out, k, st, sr, seed = sys.argv[1:7]
    k, st, sr, seed = int(k), float(st), float(sr), int(seed)
    model, mol0 = read_xyz(inp)
    m = masses()
    rng = np.random.default_rng(seed)
    print("sample E ZPE " + " ".join(f"F{T:.0f}" for T in TEMPS) + " n_imag nu_min")
    for s in range(k):
        com = (mol0 * m[None, :, None]).sum(1) / m.sum()
        mol = rotate(mol0 - com[:, None], rng.normal(0, sr, (len(mol0), 3))) \
            + (com + rng.normal(0, st, com.shape))[:, None]
        mol, e, res = relax(mol, model, gtol=1e-6)
        H, c = hessian(mol, model)
        nu, _ = modes(mol, model, H, c)
        fs = [f_vib(nu, T) + f_rot(mol, T) for T in TEMPS]
        print(f"{s} {e:.4f} {f_vib(nu, 0):.3f} " + " ".join(f"{x:.3f}" for x in fs)
              + f" {(nu < 0).sum()} {nu.min():.2f}", flush=True)
        with open(out, "a") as f:
            f.write(f"{3 * len(mol)}\nmodel={model} n={len(mol)} E={e:.6f} kJ/mol sample={s} seed={seed} "
                    f"sigma_t={st} sigma_r={sr} from={inp.replace(chr(92), '/').split('/')[-1]}\n")
            for w in mol:
                for el, x in zip("OHH", w):
                    f.write(f"{el} {x[0]:.10f} {x[1]:.10f} {x[2]:.10f}\n")

if __name__ == "__main__":
    main()
