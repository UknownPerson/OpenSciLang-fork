"""Generate the chosen numerical controls for ice-charge-window (CC BY 4.0).
Run from repo root. All generated files go into .cache/charge.
"""
import ctypes as ct
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

from bank import BASE, HERE, OUT, fixed_cases, probes, require, snapshot, sources, water


def compile_kernel():
    # Build only this attachment, without fast-math or parallel reductions.
    with TemporaryDirectory(dir=OUT) as tmp:
        lib = Path(tmp) / "forces.so"
        subprocess.run(["cc", "-O3", "-std=c99", "-ffp-contract=off", "-shared", "-fPIC",
                        str(HERE / "forces.c"), "-o", str(lib), "-lm"],
                       check=True, env={**os.environ, "TMPDIR": tmp})
        func = ct.CDLL(str(lib)).calc
        array = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
        func.argtypes = [ct.c_int, array, ct.c_double, ct.c_double, ct.c_double, array, array]
        func.restype = None
        return func


def body(mols, model):
    """Cartesian site offsets from O in the starting orientation."""
    q, d, a, c = water.MODELS[model]
    oh = mols[:, 1:] - mols[:, :1]
    z = oh.mean(axis=1)
    z /= np.linalg.norm(z, axis=1)[:, None]
    offsets = np.concatenate((np.zeros_like(mols[:, :1]), oh, d*z[:, None]), axis=1)
    return mols[:, 0], offsets, a, c, water.COULOMB*q*q


def evaluate(x, params):
    """Translations and exponential rotations in the lab frame, about O."""
    origin, base, a, c, k = params
    x = x.reshape(-1, 6)
    v = x[:, 3:]
    rot = Rotation.from_rotvec(v).as_matrix()
    b = base @ rot.swapaxes(1, 2)
    y = np.ascontiguousarray(b + (origin + x[:, :3])[:, None])
    grad, e = np.zeros_like(y), np.zeros(3)
    calc(len(y), y, a, c, k, e, grad)
    torque = np.cross(b, grad).sum(axis=1)
    # Transpose of the SO(3) left Jacobian, including small rotations.
    theta = np.linalg.norm(v, axis=1)[:, None]
    a1 = 0.5*np.sinc(theta/(2*np.pi))**2
    a2 = np.where(theta < 1e-4, 1/6 - theta**2/120,
                  (1-np.sinc(theta/np.pi))/np.maximum(theta**2, 1e-12))
    cross = np.cross(v, torque)
    dtheta = torque - a1*cross + a2*np.cross(v, cross)
    return y[:, :3], e, np.hstack((grad.sum(axis=1), dtheta))


def projected(raw):
    return np.array([water.rigid(m)[0] for m in raw])


def solve(start, model, mode):
    """S... is a prescribed dilation of the O skeleton, not an optimization."""
    if mode.startswith("S"):
        o = start[:, 0]
        factor = int(mode[1:])/1000
        return start + factor*(o-o.mean(axis=0))[:, None], 0
    params = body(start, model)
    x = np.zeros((len(start), 6))
    block = {"full": slice(None), "R": slice(3, 6), "T": slice(0, 3)}[mode]

    def objective(z):
        x[:, block] = z.reshape(len(x), -1)
        _, e, g = evaluate(x, params)
        return e.sum(), g[:, block].ravel()

    result = minimize(objective, x[:, block].ravel().copy(), method="L-BFGS-B", jac=True,
                      options=dict(gtol=3e-5, ftol=2e-15, maxiter=3000, maxcor=16, maxls=50))
    require(result.success, str(result.message))
    x[:, block] = result.x.reshape(len(x), -1)
    return evaluate(x, params)[0], result.nit


def validate():
    # Public benchmark energy. Coordinates are the community's own n20.xyz.
    m = projected(next(water.read(BASE / "n20.xyz"))[1])
    z = np.zeros((20, 6))
    p = body(m, "tip4p")
    e = evaluate(z, p)[1].sum()
    require(abs(e + 872.98875) < 0.0001, "CCD test")
    # Move away from the stationary point and compare to a separate gradient.
    rng = np.random.default_rng(217)
    x = rng.normal(size=z.shape)*0.035
    y, _, _ = evaluate(x, p)
    p2 = body(y, "I518")
    _, vals, g = evaluate(z, p2)
    ref, grad = water.gradient(y.tolist(), "I518")
    diff = max(abs(g.ravel() - grad))
    require(abs(ref-vals.sum()) < 1e-7 and diff < 1e-7, "Gradient check")
    # Nonzero rotation coordinates: check chain rule by directional differences.
    errors = []
    _, _, gx = evaluate(x, p)
    for _ in range(5):
        t = rng.normal(size=z.shape)
        t /= np.linalg.norm(t)
        a = evaluate(x+1e-5*t, p)[1].sum()
        b = evaluate(x-1e-5*t, p)[1].sum()
        errors.append(abs((a-b)/2e-5 - np.sum(gx*t)))
    require(max(errors) < 2e-6, "Rotation chain rule")
    print(f"n20 {e:.9f}, gradient max {diff:.3g}, directional max {max(errors):.3g}")


def generate():
    with (OUT / "xyz/relaxed.xyz").open("w", encoding="utf-8") as full, \
         (OUT / "xyz/controls.xyz").open("w", encoding="utf-8") as partial:
        for model, keys in fixed_cases():
            print("generating", model, keys[0], flush=True)
            for key in keys:
                modes = ["full"]
                if key.startswith("200-") and model in ("I518", "I513"):
                    modes += ["R", "T", "S025"]
                    if model == "I518":
                        modes += ["S003", "S004"]
                for mode in modes:
                    y, it = solve(inputs[key], model, mode)
                    stream = full if mode == "full" else partial
                    print(3*len(y), file=stream)
                    print(f"model={model} source={key} mode={mode} iterations={it}", file=stream)
                    for mol in y:
                        for name, p in zip("OHH", mol):
                            print(name, *(f"{x:.12f}" for x in p), file=stream)


if __name__ == "__main__":
    probes()
    OUT.mkdir(parents=True, exist_ok=True)
    calc = compile_kernel()
    validate()
    (OUT / "xyz").mkdir(exist_ok=True)
    (OUT / "xyz/inputs.xyz").write_text(snapshot(), encoding="utf-8")
    (OUT / "xyz/n20.xyz").write_bytes((BASE / "n20.xyz").read_bytes())
    inputs = {k: projected(next(water.read(path))[1]) for k, path in sources().items()}
    generate()
