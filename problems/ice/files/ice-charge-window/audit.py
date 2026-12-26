"""Recompute the tables and check every sample against water.py. CC BY 4.0.
Run checks.py first, with the same option (--fresh or no option).
"""
import csv
from itertools import combinations
import math
import re
import sys

from bank import HERE, OUT, frames, probes, require, sources, water
from checks import batches

TERMS = ("R12", "D6", "Coulomb", "E")


def split(m, model):
    """Signed components. Do not round before taking the gap."""
    _, _, a, c = water.MODELS[model]
    sites = [water.sites(mol, model) for mol in m]
    inv6 = [math.dist(x[0], y[0])**-6 for x, y in combinations(m, 2)]
    elec = water.COULOMB * math.fsum(q*r/math.dist(x, y)
                                   for u, v in combinations(sites, 2)
                                   for x, q in u for y, r in v)
    vals = [a*math.fsum(t*t for t in inv6), -c*math.fsum(inv6), elec]
    return vals + [math.fsum(vals)]


def gradient(m, model, mode, reference):
    if mode not in ("full", "R", "T"):
        return ""
    e, g = water.gradient(m, model)
    require(abs(e-reference) < 2e-7, "Energy vs water.gradient")
    mask = {"full": range(6), "R": range(3, 6), "T": range(3)}[mode]
    residual = max(abs(v) for j, v in enumerate(g) if j % 6 in mask)
    require(residual < 3e-4, f"{mode} residual {residual}")
    return residual


def scale(m0, m1):
    def centered(m):
        mu = [math.fsum(mol[0][k] for mol in m)/len(m) for k in range(3)]
        return [mol[0][k]-mu[k] for mol in m for k in range(3)]
    x, y = centered(m0), centered(m1)
    return math.fsum(a*b for a, b in zip(x, y))/math.fsum(a*a for a in x)


def audit(origin):
    log = (OUT / "check.txt").read_text(encoding="utf-8")
    pattern = r": (\S+)  n = (\d+)  E = ([-.0-9]+) .*?largest group (\d+)"
    lines = re.findall(pattern, log)
    require("NOT VALID" not in log and len(lines) == 315, f"check count {len(lines)}")
    files = {v: k for k, v in sources().items()}
    bases, entries = {}, []
    for override, paths in batches(origin):
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for i, (header, raw) in enumerate(frames(text), 1):
                tag = header.get("source", header.get("label", files.get(path, "n20")))
                mode = header.get("mode", "fixed")
                model = override or header["model"]
                xyz = [list(map(float, row)) for row in raw]
                m = [water.rigid(xyz[j:j+3])[0] for j in range(0, len(xyz), 3)]
                core = set(water.ice(m)[1])
                if mode == "fixed":
                    bases[tag] = m, core
                m0, c0 = bases[tag]
                vals = split(m, model)
                named, n, ref, size = lines[len(entries)]
                require(named == model and int(n) == len(m) and int(size) == len(core)
                        and abs(float(ref)-vals[-1]) < 0.0000501, f"Check mismatch {tag}")
                if tag != "n20":
                    require((len(core) >= 10) == tag.endswith("-i"), f"Class change {tag}")
                if len(m) == 200:
                    require(core == c0 and len(core) in (0, 33), f"Changed core membership {tag}")
                g = gradient(m, model, mode, vals[-1])
                s = scale(m0, m)
                if mode.startswith("S"):
                    require(abs(s-1-int(mode[1:])/1000) < 1e-10, "Dilation mismatch")
                entries.append(dict(row=len(entries)+1, file=path.name, frame=i, source=tag,
                                    n=len(m), model=model, mode=mode, core=len(core),
                                    lost=len(c0-core), added=len(core-c0), scale=s,
                                    max_grad=g, **dict(zip(TERMS, vals))))
            if path.name.endswith(".xyz") and i > 1:
                print("checked", len(entries), path.name, flush=True)
    require(len(entries) == len(lines), "Missing checks")
    return entries


def gaps(rows):
    groups = {}
    for row in rows:
        n, model, mode = (row[k] for k in ("n", "model", "mode"))
        if n == 20:
            continue
        keys = ["all"]
        if n in (150, 175):
            keys.append(row["source"].split("-")[1][0])
        for key in keys:
            groups.setdefault((n, model, mode, key), []).append(row)
    for (n, model, mode, group), states in groups.items():
        u, i = [min((r for r in states if (r["core"] >= 10) == b), key=lambda r: r["E"])
                for b in (False, True)]
        spread = max(x["E"] - (i if x["core"] >= 10 else u)["E"] for x in states)
        if n == 200 and mode == "full":
            require(spread < 1e-5 and len(states) == 7, "Start dependence")
        yield dict(n=n, model=model, mode=mode, group=group, count=len(states),
                   row_u=u["row"], row_i=i["row"], within_max=spread,
                   **{k: i[k]-u[k] for k in TERMS})


def save(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        csvout = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        csvout.writeheader()
        for row in rows:
            csvout.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    probes()
    rows = audit(OUT if "--fresh" in sys.argv else HERE)
    save("energies.csv", rows)
    table = list(gaps(rows))
    save("gaps.csv", table)
    print("checked rows", len(rows), "max residual", max(r["max_grad"] or 0 for r in rows))
