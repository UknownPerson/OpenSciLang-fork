"""Independent floating check of the stability example in the singlet basis.
Run after enclose.py. Reads only the published results.txt. dainuofei, CC BY 4.0.
"""

import json
from pathlib import Path

import audit
import numpy as np
from scipy import linalg


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    text = Path(__file__).with_name("results.txt").read_text(encoding="utf-8")
    logs = text.split("\nenclose.py\n")[1].split("\nsympy_note.py\n")[0].split("g=")[1:]
    t, _ = audit.adjacent(16, 0)
    geom = audit.geometry(4)
    x, y = audit.operators(t, geom)
    pairs = [p for p, k in geom.items() if k in (1, 2)]
    for g, log in zip(("0", "0.50", "0.55"), logs, strict=True):
        check(log.split(",")[0] == g, "order")
        j = np.array([1.0 if geom[p] == 1 else float(g) for p in pairs])
        h = x + float(g) * y
        e, v, _ = audit.solve(h, 3)
        v = v[:, 0]
        images = np.column_stack([audit.action(t, p, v) for p in pairs])
        c = v @ images
        w = images - v[:, None] * c[None, :]
        d = w.T @ w
        f = w.T @ (h @ w - e[0] * w)
        inverse = linalg.inv(d + 1) - np.outer(j, j) / j.sum() ** 2
        r = inverse @ f @ inverse
        for mat in [inverse, r]:
            check(np.max(abs(mat - mat.T)) < 1e-6, "symmetry")
            check(np.max(abs(mat.sum(axis=1))) < 1e-6, "null direction")
        printed = np.fromstring(log.split("d_R <= ")[1].splitlines()[0], sep=" ")
        actual = np.array(
            [abs(inverse).sum(), max(inverse.diagonal()), abs(r).sum(), max(r.diagonal())]
        )
        check(np.max(abs((printed - actual) / actual)) < 5e-6, "G and R constants")
        coeff = np.array(
            json.loads(log.split("near-state change in units of 1e-10: ")[1].splitlines()[0])
        )
        check(sum(coeff) == 0 and len(coeff) == 42 and max(abs(coeff)) == 8000000, "example")
        changed = h.copy()
        for dj, (i, k) in zip(coeff / 10**10, pairs, strict=True):
            p = t[i]
            for a in range(i + 1, k):
                p = t[a] @ p @ t[a]
            changed += dj / 2 * p  # constant vanishes because sum(coeff) = 0
        new, psi, _ = audit.solve(changed, 2)
        excess = v @ (changed @ v) - new[0]
        bound = float(log.split("max=0.0008, excess<=")[1].splitlines()[0])
        z = psi[:, 0]
        worst = max(abs(np.array([z @ audit.action(t, p, z) for p in pairs]) - c))
        print(f"g={g} singlet excess={excess:.6e}, bound={bound:.6e}, max change={worst:.6e}")
        check(0 < excess < bound and worst > 1e-8, "near-ground-state example")


if __name__ == "__main__":
    main()
