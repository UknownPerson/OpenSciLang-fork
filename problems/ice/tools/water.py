#!/usr/bin/env python3
"""Water clusters: check the energy of a structure in several water models and find the ice in it.
用几种水模型核对水团簇的能量，并找出其中的冰。只使用 Python 标准库，支持 3.9 及以上版本。

  water.py check FILE...           energy, geometry, hydrogen bonds and ice of each structure
  water.py relax FILE -o OUT       move the molecules to the nearest minimum of the energy
  water.py table                   lowest energies in all attachments of this topic

FILE is an XYZ file: the number of atoms, a comment line, then O, H, H for each molecule, in angstrom.
Several structures may follow one another in one file. The comment names the model, for example model=tip4p-ice.
The option --model overrides it. Without either, the model is tip4p.

Energy, in kJ/mol: rigid molecules with O-H 0.9572 and angle H-O-H 104.52 degrees, charges +q on H and -2q on a
point M, at the distance d from O towards the hydrogens. A pair of molecules has the energy
  1389.3526 * sum of q q' / r  +  A / R^12  -  C / R^6,   R = distance between the O atoms.
  model        q         d        A, C                                      reference
  tip4p        0.52      0.15     2510400, 2552.24                          doi.org/10.1063/1.445869
  tip4p-2005   0.5564    0.1546   from epsilon/k = 93.2 K, sigma = 3.1589   doi.org/10.1063/1.2121687
  tip4p-ice    0.5897    0.1577   from epsilon/k = 106.1 K, sigma = 3.1668  doi.org/10.1063/1.1931662
Structures of the model mb-pol are calculated by mbpol.py. The table repeats the energy written in their files.

Ice (CHILL+): a molecule needs four neighbours within 3.5 angstrom. A bond is staggered if the correlation c of the
surroundings of its two ends is at most -0.8, and eclipsed if c is between -0.35 and 0.25. Four staggered bonds make
a molecule cubic ice (Ic), three staggered bonds and one eclipsed bond make it hexagonal ice (Ih).
The ice core is the largest group of such molecules joined by neighbour bonds.
"""
import argparse, math, sys
from pathlib import Path

OH, ANGLE, COULOMB = 0.9572, math.radians(104.52), 1389.3526


def from_sigma(q, d, kelvin, sigma):
    e = 4 * kelvin * 0.00831446262
    return q, d, e * sigma ** 12, e * sigma ** 6


MODELS = {"tip4p": (0.52, 0.15, 2510400.0, 2552.24), "tip4p-2005": from_sigma(0.5564, 0.1546, 93.2, 3.1589), "tip4p-ice": from_sigma(0.5897, 0.1577, 106.1, 3.1668)}
CORE = 10  # an ice core has at least this many molecules
NEAR = 3.5


def sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a):
    n = math.sqrt(dot(a, a))
    return [x / n for x in a]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


# ---------- reading and geometry ----------

def read(path):
    """Yield the structures of an XYZ file as (model named in the comment, molecules [O, H, H])."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    at = 0
    while at < len(lines):
        if not lines[at].strip():
            at += 1
            continue
        try:
            n = int(lines[at])
            rows = [x.split() for x in lines[at + 2:at + 2 + n]]
            atoms = [(r[0], [float(x) for x in r[1:4]]) for r in rows]
        except (ValueError, IndexError):
            raise SystemExit(f"{path}, line {at + 1}: not an XYZ structure")
        if n < 3 or n % 3 or len(atoms) != n or [a for a, _ in atoms] != ["O", "H", "H"] * (n // 3) or not all(len(p) == 3 and all(map(math.isfinite, p)) for _, p in atoms):
            raise SystemExit(f"{path}, line {at + 1}: expected O, H, H for each molecule")
        named = [w[6:] for w in lines[at + 1].split() if w.startswith("model=")]
        if named and named[0] not in (*MODELS, "mb-pol"):
            raise SystemExit(f"{path}, line {at + 2}: unknown model {named[0]}. Known: {', '.join(MODELS)}, mb-pol")
        yield named[0] if named else "tip4p", [[atoms[i + k][1] for k in range(3)] for i in range(0, n, 3)]
        at += 2 + n


def rigid(mol):
    """Return the molecule with the exact shape of the model, and the largest shift of an atom."""
    o, u, v = mol[0], unit(sub(mol[1], mol[0])), unit(sub(mol[2], mol[0]))
    z = unit([a + b for a, b in zip(u, v)])
    x = unit([a - b for a, b in zip(u, v)])
    c, s = OH * math.cos(ANGLE / 2), OH * math.sin(ANGLE / 2)
    new = [o] + [[o[k] + c * z[k] + t * s * x[k] for k in range(3)] for t in (1, -1)]
    return new, max(math.dist(a, b) for a, b in zip(mol, new))


def sites(mol, model):
    q, d = MODELS[model][:2]
    o = mol[0]
    z = unit([mol[1][k] + mol[2][k] - 2 * o[k] for k in range(3)])
    return [(mol[1], q), (mol[2], q), ([o[k] + d * z[k] for k in range(3)], -2 * q)]


def energy(mols, model="tip4p", forces=False):
    """Energy in kJ/mol. With forces, also the force on O and on the three charges of each molecule."""
    a12, c6 = MODELS[model][2:]
    s, total = [sites(m, model) for m in mols], 0.0
    f = [[[0.0] * 3 for _ in range(4)] for _ in mols]
    for i in range(len(mols)):
        for j in range(i):
            d = sub(mols[i][0], mols[j][0])
            r6 = 1 / dot(d, d) ** 3
            total += a12 * r6 * r6 - c6 * r6
            if forces:
                g = (12 * a12 * r6 * r6 - 6 * c6 * r6) / dot(d, d)
                for k in range(3):
                    f[i][0][k] += g * d[k]
                    f[j][0][k] -= g * d[k]
            for a, (p, qa) in enumerate(s[i]):
                for b, (q, qb) in enumerate(s[j]):
                    d = sub(p, q)
                    r2 = dot(d, d)
                    e = COULOMB * qa * qb / math.sqrt(r2)
                    total += e
                    if forces:
                        for k in range(3):
                            f[i][a + 1][k] += e / r2 * d[k]
                            f[j][b + 1][k] -= e / r2 * d[k]
    return (total, f) if forces else total


# ---------- hydrogen bonds and ice ----------

def bonds(mols):
    """Hydrogen bonds (donor, acceptor): O-O distance below 3.5 and O-H...O angle above 150 degrees."""
    out = []
    for i, m in enumerate(mols):
        for h in m[1:]:
            for j, other in enumerate(mols):
                if i != j and math.dist(m[0], other[0]) < NEAR and dot(unit(sub(m[0], h)), unit(sub(other[0], h))) < -math.cos(math.radians(30)):
                    out.append((i, j))
    return out


def neighbours(mols):
    """The up to four nearest molecules within 3.5 angstrom."""
    o = [m[0] for m in mols]
    return [[j for d, j in sorted((math.dist(p, q), j) for j, q in enumerate(o) if j != i) if d < NEAR][:4] for i, p in enumerate(o)]


def correlation(u, v):
    """Correlation of two sets of directions, summed over the spherical harmonics of degree 3."""
    def total(a, b):
        return sum((5 * x ** 3 - 3 * x) / 2 for x in (dot(p, q) for p in a for q in b))
    n = total(u, u) * total(v, v)
    return total(u, v) / math.sqrt(n) if n > 1e-12 else 0.0


def ice(mols):
    """Return the kind of each molecule ("Ih", "Ic" or "") and the ice core as a sorted list of indices."""
    near = neighbours(mols)
    ways = [[unit(sub(mols[j][0], mols[i][0])) for j in js] for i, js in enumerate(near)]
    kind = []
    for i, js in enumerate(near):
        c = [correlation(ways[i], ways[j]) for j in js]
        staggered, eclipsed = sum(x <= -0.8 for x in c), sum(-0.35 <= x <= 0.25 for x in c)
        kind.append("" if len(js) < 4 else "Ic" if staggered == 4 else "Ih" if (staggered, eclipsed) == (3, 1) else "")
    best, seen = [], set()
    for i in range(len(mols)):
        if kind[i] and i not in seen:
            group, todo = [], [i]
            seen.add(i)
            while todo:
                a = todo.pop()
                group.append(a)
                for b in range(len(mols)):
                    if kind[b] and b not in seen and (b in near[a] or a in near[b]):
                        seen.add(b)
                        todo.append(b)
            if len(group) > len(best):
                best = sorted(group)
    return kind, best


# ---------- relaxation ----------

def gradient(mols, model="tip4p"):
    """Energy and its derivative with respect to a shift and a small rotation about O of each molecule."""
    e, f = energy(mols, model, True)
    g = []
    for m, fm in zip(mols, f):
        turn = [0.0] * 3
        for (p, _), x in zip(sites(m, model), fm[1:]):
            turn = [a + b for a, b in zip(turn, cross(sub(p, m[0]), x))]
        g += [-sum(x[k] for x in fm) for k in range(3)] + [-x for x in turn]
    return e, g


def moved(mols, step):
    out = []
    for i, m in enumerate(mols):
        t, w = step[6 * i:6 * i + 3], step[6 * i + 3:6 * i + 6]
        angle = math.sqrt(dot(w, w))
        o = [m[0][k] + t[k] for k in range(3)]
        new = [o]
        for h in m[1:]:
            v = sub(h, m[0])
            if angle > 1e-14:
                n = [x / angle for x in w]
                c, s, along, side = math.cos(angle), math.sin(angle), dot(n, v), cross(n, v)
                v = [v[k] * c + side[k] * s + n[k] * along * (1 - c) for k in range(3)]
            new.append([o[k] + v[k] for k in range(3)])
        out.append(new)
    return out


def relax(mols, model="tip4p"):
    """Move to the nearest minimum. Return the structure and the largest remaining force."""
    mols, _, force = descend([rigid(m)[0] for m in mols], lambda x: gradient(x, model), moved, 1e-4)
    return mols, force


def descend(place, slope_at, shifted, tolerance, limit=2000):
    """L-BFGS method. slope_at returns energy and derivative. Return the place, its energy and the largest remaining force."""
    e, g = slope_at(place)
    old = []
    for _ in range(limit):
        if max(map(abs, g)) < tolerance:
            break
        d, alphas = [-x for x in g], []
        for s, y, r in reversed(old):
            a = r * sum(x * z for x, z in zip(s, d))
            alphas.append(a)
            d = [x - a * z for x, z in zip(d, y)]
        if old:
            s, y, r = old[-1]
            scale = 1 / (r * sum(x * x for x in y))
            d = [x * scale for x in d]
        for (s, y, r), a in zip(old, reversed(alphas)):
            b = r * sum(x * z for x, z in zip(y, d))
            d = [x + (a - b) * z for x, z in zip(d, s)]
        slope = sum(x * z for x, z in zip(d, g))
        if slope >= 0:
            d, old, slope = [-x for x in g], [], -sum(x * x for x in g)
        size = min(1.0, 0.2 / max(map(abs, d)))
        while size > 1e-12:
            step = [size * x for x in d]
            new = shifted(place, step)
            e2, g2 = slope_at(new)
            if e2 <= e + 1e-4 * size * slope + 1e-10:
                break
            size /= 2
        else:
            break
        y = [a - b for a, b in zip(g2, g)]
        sy = sum(a * b for a, b in zip(step, y))
        if sy > 1e-12:
            old = old[-19:] + [(step, y, 1 / sy)]
        place, e, g = new, e2, g2
    return place, e, max(map(abs, g))


# ---------- output ----------

def report(mols, model="tip4p"):
    """Return a dictionary with the results. The energy is that of molecules with the exact shape of the model."""
    fixed = [rigid(m) for m in mols]
    shift, mols = max(s for _, s in fixed), [m for m, _ in fixed]
    e, g = gradient(mols, model)
    kind, core = ice(mols)
    closest = min((math.dist(a[0], b[0]) for i, a in enumerate(mols) for b in mols[:i]), default=math.inf)
    errors = []
    if shift > 0.01:
        errors.append(f"an atom is {shift:.3f} angstrom away from the shape of the model")
    if closest < 2.3:
        errors.append(f"two O atoms are only {closest:.3f} angstrom apart")
    joined, todo = {0}, [0]
    while todo:
        a = todo.pop()
        for b in range(len(mols)):
            if b not in joined and math.dist(mols[a][0], mols[b][0]) < 4:
                joined.add(b)
                todo.append(b)
    if len(joined) < len(mols):
        errors.append("the structure is not one connected cluster")
    return {"n": len(mols), "model": model, "energy": e, "force": max(map(abs, g)), "bonds": len(bonds(mols)), "Ih": kind.count("Ih"), "Ic": kind.count("Ic"), "core": len(core), "errors": errors}


def line(r):
    text = f"{r['model']}  n = {r['n']}  E = {r['energy']:.4f} kJ/mol  per molecule {r['energy'] / r['n']:.4f}  hydrogen bonds {r['bonds']}  Ih {r['Ih']}  Ic {r['Ic']}  largest group {r['core']}  ice core: {'yes' if r['core'] >= CORE else 'no'}"
    if r["force"] > 0.01:
        text += f"\n  not relaxed: largest force {r['force']:.3g}. Use water.py relax"
    return text + "".join(f"\n  NOT VALID: {e}" for e in r["errors"])


def recorded(path, mols):
    """A structure of the model mb-pol, with the energy given in the first comment of the file."""
    e = [w[2:] for w in Path(path).read_text(encoding="utf-8").splitlines()[1].split() if w.startswith("E=")]
    return {"n": len(mols), "energy": float(e[0]) if e else 0.0, "core": len(ice(mols)[1]), "errors": [] if e else ["no energy"]}


def table(folder):
    """Lowest valid energy for each model and number of molecules, with and without an ice core."""
    best = {}
    for path in sorted(folder.glob("*/*.xyz")):
        for model, mols in read(path):
            r = recorded(path, mols) if model not in MODELS else report(mols, model)
            key = model, r["n"], r["core"] >= CORE
            if not r["errors"] and (key not in best or r["energy"] < best[key][0] - 1e-6):
                best[key] = r["energy"], r["core"], path.relative_to(folder).as_posix()
    print("| Model | Molecules | Without ice core | With ice core (molecules in it) | With - without | Files |\n|---|---|---|---|---|---|")
    for model, n in sorted({k[:2] for k in best}, key=lambda k: (k[0] in MODELS, k)):
        a, b = best.get((model, n, False)), best.get((model, n, True))
        print(f"| {model} | {n} | {f'{a[0]:.4f}' if a else ''} | {f'{b[0]:.4f} ({b[1]})' if b else ''} | {f'{b[0] - a[0]:+.2f}' if a and b else ''} | {', '.join(f'`{x[2]}`' for x in (a, b) if x)} |")


def write(path, mols, comment):
    rows = [f"{name} {p[0]:.10f} {p[1]:.10f} {p[2]:.10f}" for m in mols for name, p in zip("OHH", m)]
    Path(path).write_text("\n".join([str(3 * len(mols)), comment] + rows) + "\n", encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub_ = ap.add_subparsers(dest="do", required=True)
    c = sub_.add_parser("check")
    c.add_argument("files", nargs="+")
    r = sub_.add_parser("relax")
    r.add_argument("file")
    r.add_argument("-o", "--output", required=True)
    for x in (c, r):
        x.add_argument("--model", choices=list(MODELS), help="use this model instead of the one named in the file")
    sub_.add_parser("table")
    a = ap.parse_args()
    if a.do == "check":
        bad = False
        for path in a.files:
            for model, mols in read(path):
                if (a.model or model) not in MODELS:
                    print(f"{path}: this structure belongs to the model {model}. Use mbpol.py, or choose another model with --model")
                    continue
                r = report(mols, a.model or model)
                bad |= bool(r["errors"])
                print(f"{path}: {line(r)}")
        sys.exit(bad)
    elif a.do == "relax":
        model, mols = next(read(a.file))
        model = a.model or model
        if model not in MODELS:
            raise SystemExit("choose a model with --model, or use mbpol.py")
        mols, _ = relax(mols, model)
        r = report(mols, model)
        write(a.output, mols, f"model={model} n={r['n']} E={r['energy']:.6f} kJ/mol")
        print(line(r))
    else:
        table(Path(__file__).resolve().parent.parent / "files")


if __name__ == "__main__":
    main()
