"""Bound the discrete ice-core decisions for all 156 large frames.
Only standard library and python-flint. dainuofei, CC BY 4.0.
"""
from fractions import Fraction
from heapq import nsmallest
from itertools import product
import sys

from flint import arb as B, ctx
from bank import HERE, OUT, frames, require, water

ctx.prec = 112
ctx.threads = 1
UNIT = 10**12
R = 7*UNIT//2
DELTA = B("1e-5")
LIMITS = [B("-.8"), B("-.35"), B(".25")]


def integer(s):
    x = UNIT * Fraction(s)
    require(x.denominator == 1, "More than 12 decimal places")
    return x.numerator


def neighbours(p, i, delta):
    """Compare distances as integers, bounding changes only at the cut."""
    x, y, z = p[i]
    r = nsmallest(5, (((x-a)**2 + (y-b)**2 + (z-c)**2, j)
                      for j, (a, b, c) in enumerate(p) if j != i))
    k = sum(d < R**2 for d, _ in r[:4])
    move = 2 * B(3).sqrt() * delta * UNIT
    require(k > 0 and B(r[0][0]).sqrt() > move, "Isolated or coincident O")
    last = B(r[k-1][0]).sqrt()
    other = B(r[k][0]).sqrt()
    require(last + move < R, "Lost neighbour")
    if k == 4:
        require(last + 2*move < other, "Fourth and fifth may interchange")
    else:
        require(other - move > R, "New neighbour")
    return {j for _, j in r[:k]}


def direction(x, y, delta):
    error = B(0, (2 * delta).upper())
    v = [B(b-a)/UNIT + error for a, b in zip(x, y)]
    n = sum(t*t for t in v).sqrt()
    require(n > 0, "Null direction")
    return [t/n for t in v]


def kernel(u, v):
    value = B(0)
    for x in u:
        for y in v:
            t = x[0]*y[0] + x[1]*y[1] + x[2]*y[2]
            value += t*(5*t*t-3)
    return value/2


def precise(p, near, i, j):
    def rays(k):
        return [direction(p[k], p[t], B(0)) for t in sorted(near[k])]
    x, y = rays(i), rays(j)
    return kernel(x, y) / (kernel(x, x)*kernel(y, y)).sqrt()


def refine(p, near, v, norms, i, j, delta):
    """Mean-value enclosure. Aggregate derivatives at shared O positions."""
    numerator = kernel(v[i], v[j])
    denominator = (norms[i]*norms[j]).sqrt()
    gradient = {}

    def partial(x, directions):
        # First-argument derivative of sum P_3(x dot y).
        g = [B(0)]*3
        for y in directions:
            t = sum(a*b for a, b in zip(x, y))
            w = (15*t*t-3)/2
            g = [a+w*b for a, b in zip(g, y)]
        return g

    def accumulate(k, dy):
        old = gradient.get(k, [B(0)]*3)
        gradient[k] = [x+y for x, y in zip(old, dy)]

    for a, b in ((i, j), (j, i)):
        for t, u in zip(sorted(near[a]), v[a]):
            left, right = partial(u, v[b]), partial(u, v[a])
            g = [(x-numerator*y/norms[a])/denominator for x, y in zip(left, right)]
            prod = sum(x*y for x, y in zip(g, u))
            err = B(0, (2*delta).upper())
            length = sum((B(y-x)/UNIT+err)**2 for x, y in zip(p[a], p[t])).sqrt()
            require(length > 0, "Mean-value ray")
            h = [(x-prod*y)/length for x, y in zip(g, u)]
            accumulate(t, h)
            accumulate(a, [-x for x in h])
    change = delta * sum(t.abs_upper() for g in gradient.values() for t in g)
    return precise(p, near, i, j) + B(0, change.upper())


def bond(c):
    a, b, d = LIMITS
    if c < a:
        return "s"
    if b < c < d:
        return "e"
    if a < c < b or c > d:
        return "-"
    return "se-"  # retain all possible tags when a threshold is crossed


def label(tags):
    if tags.count("s") == 4:
        return "Ic"
    if tags.count("s") == 3 and tags.count("e") == 1:
        return "Ih"
    return ""


def largest(near, kind):
    # Undirected components restricted to ice vertices. Lowest index wins ties.
    parent = list(range(len(near)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    groups = {}
    for i, js in enumerate(near):
        if kind[i]:
            for j in js:
                if kind[j]:
                    a, b = sorted((root(i), root(j)))
                    parent[b] = a
    for i, k in enumerate(kind):
        if k:
            groups.setdefault(root(i), []).append(i)
    return max(groups.values(), key=len, default=[])


def verify(rows, delta, control=False):
    p = [tuple(map(integer, o)) for o in rows[::3]]
    near = [neighbours(p, i, delta) for i in range(len(p))]
    v = [[direction(p[i], p[j], delta) for j in sorted(js)] for i, js in enumerate(near)]
    norms = [kernel(u, u) for u in v]
    kind = [""]*len(p)
    edges = {}
    refined = 0
    for i, js in enumerate(near):
        if len(js) < 4:
            continue
        tags = []
        for j in sorted(js):
            key = min(i, j), max(i, j)
            if key not in edges:
                n = norms[i] * norms[j]
                require(n > B("1e-12"), "Small norm in correlation")
                c = kernel(v[i], v[j]) / n.sqrt()
                if len(bond(c)) > 1:
                    c = refine(p, near, v, norms, i, j, delta)
                    refined += 1
                edges[key] = bond(c)
            tags.append(edges[key])
        possible = {label(t) for t in product(*tags)}
        require(len(possible) == 1, f"Type undecided for {i}: {tags}")
        kind[i] = possible.pop()
    core = largest(near, kind)

    raw = [list(map(float, r)) for r in rows]
    m = [raw[i:i+3] for i in range(0, len(raw), 3)]
    require(near == list(map(set, water.neighbours(m))), "Neighbour mismatch")
    require((kind, core) == water.ice(m), "Label or membership mismatch")
    if control:
        # Translate a single molecule along x by 0.00001 angstrom.
        i, j = 115, 175
        require(j in near[i] and len(near[j]) == 3, "Control pair")
        start = precise(p, near, i, j)
        x, y, z = p[i]
        p[i] = x + 10**7, y, z
        end = precise(p, near, i, j)
        require(start > LIMITS[0] and end < LIMITS[0], "No crossed threshold")
        require(not kind[i] and not kind[j] and len(core) == 33, "Control types")
        print("crossing", i, j, start.str(13), end.str(13))
    return kind, core, len(edges), refined, sum(len(t) > 1 for t in edges.values())


def report(origin):
    print("O coordinate half-width (angstrom)", DELTA.str(4))
    total = marked = unresolved = 0
    for name, count in (("inputs", 50), ("relaxed", 50), ("controls", 56)):
        i = 0
        data = (origin / "xyz" / (name+".xyz")).read_text(encoding="utf-8")
        for i, (meta, rows) in enumerate(frames(data), 1):
            probe = name == "controls" and i == 7 and origin == HERE
            kind, core, n, tighter, wide = verify(rows, DELTA, probe)
            total += n
            marked += tighter
            unresolved += wide
            tag = meta.get("label", meta.get("source"))
            require((len(core) >= 10) == tag.endswith("-i"), "Class mismatch")
            print(name, i, tag, "edges", n, "refined", tighter,
                  "ambiguous", wide, "Ih", kind.count("Ih"), "Ic", kind.count("Ic"),
                  "largest", len(core), *core, flush=True)
        require(i == count, "Unexpected frame count")
    print("totals", total, "refined", marked, "ambiguous", unresolved)
    if origin == HERE:
        require((total, marked, unresolved) == (54138, 90, 2), "Decision counts")
    for x in LIMITS:
        require(bond(x + B(0, DELTA.upper())) == "se-", "Ambiguity missed")
    print("All three ambiguity controls detected")


if __name__ == "__main__":
    report(OUT if "--fresh" in sys.argv else HERE)
