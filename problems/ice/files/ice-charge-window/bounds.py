"""Fixed-coordinate order over a continuous TIP4P parameter box.
dainuofei, CC BY 4.0. Requires python-flint (tested with 0.9.0).
Certified energy bounds use real balls. Core membership uses water.ice.
"""
import sys
from itertools import combinations
from typing import NamedTuple
from flint import arb as B, ctx
from bank import HERE, OUT, SIZES, frames, require, snapshot, water

ctx.prec = 112
ctx.threads = 1
D0, D1 = B(".15"), B(".1577")
H = D1 - D0
T = B(0).union(H)
K = B("1389.3526")
S0 = B(2510400) / B("2552.24")     # sigma^6, not sigma
S1 = B("3.1668")**6
EPS0 = B("2552.24")**2 / (4 * 2510400)
EPS1 = B("106.1") * B(".00831446262")
Q1 = B(".5897")
OH, ANGLE = B(".9572"), B("104.52") * B.pi() / 360
Z0, X0 = OH * ANGLE.cos(), OH * ANGLE.sin()


class Terms(NamedTuple):
    p: B     # sum R^-12
    b: B     # -sum R^-6
    v0: B    # electrostatics for q=1 at d=D0
    v1: B    # likewise at D1
    dd: B    # enclosure of electrostatic second derivative on [D0,D1]


def sub(x, y):
    return (x[0]-y[0], x[1]-y[1], x[2]-y[2])


def dot(x, y):
    return x[0]*y[0] + x[1]*y[1] + x[2]*y[2]


def unit(x):
    norm = dot(x, x).sqrt()
    require(norm > 0, "Degenerate input")
    return tuple(a / norm for a in x)


def rigid(o, h1, h2):
    # Same projection as water.rigid, evaluated on decimal input.
    u, v = unit(sub(h1, o)), unit(sub(h2, o))
    z = unit(tuple(a+b for a, b in zip(u, v)))
    x = unit(sub(u, v))
    hs = [tuple(a+Z0*b+s*X0*c for a, b, c in zip(o, z, x)) for s in (1, -1)]
    m = tuple(a+D0*b for a, b in zip(o, z))
    return o, hs, m, z


def add_frame(data, label, rows, saved):
    require(label not in data, f"Duplicate frame: {label}")
    # The claim is conditional on water.py's discrete labels. Check those
    # labels directly, even when bounds.py runs without the other scripts.
    raw = [list(map(float, row)) for row in rows]
    core = water.ice([raw[j:j+3] for j in range(0, len(raw), 3)])[1]
    require(len(rows) == 3 * int(label.split("-")[0]) and
            (len(core) >= 10) == label.endswith("-i"), f"Wrong class or size: {label}")
    # Keep each ball (including its radius and exponent) in one tab field.
    # All subsequent inequalities use the enclosures recoverable from the table.
    if saved is None:
        raw_terms = coefficients(rows)
        line = "\t".join([label, *(x.str(25) for x in raw_terms)])
    else:
        line = next(saved, "")
    name, *fields = line.split("\t")
    require(name == label and len(fields) == 5, f"Wrong coefficient row: {label}")
    terms = Terms(*map(B, fields))
    require(all(x.is_finite() for x in terms), f"Nonfinite terms: {label}")
    if saved is None:
        require(all(x.contains(y) for x, y in zip(terms, raw_terms)), f"Round trip: {label}")
    data[label] = terms
    print(line, flush=True)


def coefficients(rows):
    xyz = [tuple(map(B, row)) for row in rows]
    mols = [rigid(*xyz[i:i+3]) for i in range(0, len(xyz), 3)]
    p, b, hh, v0, v1, dd = (B(0) for _ in range(6))
    for (o, hs, m, z), (a, gs, r, w) in combinations(mols, 2):
        dr = sub(o, a)
        h = 1 / dot(dr, dr)**3
        p += h*h
        b -= h
        for hi in hs:
            for gj in gs:
                x = sub(hi, gj)
                hh += 1 / dot(x, x).sqrt()
        for x, u, weight in ((sub(m, gs[0]), z, -2), (sub(m, gs[1]), z, -2),
                             (sub(r, hs[0]), w, -2), (sub(r, hs[1]), w, -2),
                             (sub(m, r), sub(z, w), 4)):
            # r(t)^2 = |x + t u|^2, with t=d-D0.
            a0, a1, a2 = dot(x, x), dot(x, u), dot(u, u)
            v0 += weight / a0.sqrt()
            v1 += weight / (a0 + H*(2*a1 + H*a2)).sqrt()
            r2 = a0 + T*(2*a1 + T*a2)
            require(r2 > 0, "Site collision")
            dd += weight * (3*(a1 + T*a2)**2/r2 - a2) / (r2*r2.sqrt())
    return Terms(p, b, K*(hh+v0), K*(hh+v1), K*dd)


def delta(x, y):
    return Terms(*(a-b for a, b in zip(x, y)))


def lj_lower(u, lo, hi):
    # Minimize p*s^2+b*s exactly over s=sigma^6, then multiply by 4 epsilon.
    vals = [u.p*s*s + u.b*s for s in (S0, S1)]
    if u.p > 0:
        vertex = -u.b/(2*u.p)
        if not (vertex < S0 or vertex > S1):
            vals.append(-u.b*u.b/(4*u.p))
    elif not u.p < 0:
        s = S0.union(S1)
        vals.append(u.p*s*s+u.b*s)
    return min((4*e*x).lower() for e in (lo, hi) for x in vals)


def electro_lower(u, lo, hi):
    # Difference from secant slope <= max |V''| * H/2.
    # If monotonicity is inconclusive, use linear interpolation error.
    value = min(u.v0.lower(), u.v1.lower())
    m = u.dd.abs_upper()
    monotone = (u.v1-u.v0).abs_lower() > m*H*H/2
    if not monotone:
        value = (value - m*H*H/8).lower()
    return min((q*q*value).lower() for q in (lo, hi)), monotone


def witness(x, y, qs, es):
    u = delta(x, y)
    v, mono = electro_lower(u, *qs)
    return (lj_lower(u, *es)+v).lower(), mono


def split(values):
    require(all(x < y for x, y in zip(values, values[1:])), "Unordered split")
    return list(zip(values, values[1:]))


def bounds(data, qmin, verbose=False):
    results = {}
    for n in SIZES:
        group = {k: v for k, v in data.items() if k.startswith(f"{n}-")}
        # The less-favored class must be beaten one candidate at a time.
        bad = [k for k in group if k.endswith("-i") == (n <= 150)]
        good = [k for k in group if k not in bad]
        scores = []
        for iq, qs in enumerate(split([qmin, B(".526"), Q1])):
            for ie, es in enumerate(split([EPS0, B(".8"), B(".86"), EPS1])):
                for x in bad:
                    score, y, mono = max((v, y, mono) for y in good
                                         for v, mono in [witness(group[x], group[y], qs, es)])
                    scores.append(score)
                    if verbose:
                        print("cell", iq, ie, x, ">", y, "by", fmt(score),
                              "monotone" if mono else "secant_bound")
        results[n] = min(scores)
    return results


def fmt(x):
    # Truncate down. The floor is checked, not inferred from decimal conversion.
    j = int((x.lower()*10**8).floor().unique_fmpz())
    require(B(j)/10**8 <= x.lower(), "Invalid rounding")
    return f"{'-' if j < 0 else ''}{abs(j)//10**8}.{abs(j)%10**8:08d}"


def check_minima(data, ice, other, q, s, eps, site):
    """Compare both proposed winners with every same-class rival at this size."""
    def gap(x, y):
        u = delta(data[x], data[y])
        return 4*eps*s*(u.p*s + u.b) + q*q*getattr(u, site)

    prefix = ice.split("-")[0] + "-"
    for k in data:
        if k.startswith(prefix) and k not in (ice, other):
            require(gap(k, ice if k.endswith("-i") else other) > 0, f"Rival: {k}")
    return gap(ice, other)


def switch(data):
    for q, ice in ((B(".52"), "175-BT-i"), (Q1, "175-AT-i")):
        gap = check_minima(data, ice, "175-BT-u", q, S0, EPS0, "v0")
        require(gap < 0, "175 class order")
        print("switch 175 q =", q.str(5, radius=False), "minima", ice, "175-BT-u G =", gap.str(12))


def edge(data, key, qlo, qhi, tight):
    """The first tie over the whole box, not just a zero on one edge."""
    ice, other = key+"-i", key+"-u"
    # Only this one unfavoured candidate can obstruct the extension to qlo.
    rest = min(bounds({k: v for k, v in data.items() if k != other}, qlo).values())
    require(rest > B("10.24685" if key == "200-I" else ".96299"), "Other candidates")
    # D = E_other - E_ice = 4 eps J(s) + q^2 F(d).
    u = delta(data[other], data[ice])
    slope = 2*u.p*S1 + u.b
    j0 = S0*(u.p*S0 + u.b)
    slack = u.v0 - u.v1 - u.dd.abs_upper()*H*H/2
    require(u.p > 0 and slope < 0 and j0 < 0, "Need J decreasing and negative")
    require(slack > 0 and u.v1 > 0, "Need F decreasing and positive")
    lj = 4*EPS1*S1*(u.p*S1 + u.b)
    root = (-lj/u.v1).sqrt()
    require(0 < qlo < root < qhi < B(".52"), "Root not bracketed")
    if tight is not None:
        require(qlo < B(tight[0]) < root < B(tight[1]) < qhi, "Published root interval")
    print("corner", key, "rest floor", fmt(rest), "J'(s1)", slope.str(12),
          "J(s0)", j0.str(12), "F slack", slack.str(12))
    print(key, "q* =", root.str(22), "G_LJ =", (-lj).str(20), "DeltaV(d1) =", (-u.v1).str(20))
    for q, sign in ((qlo, 1), (qhi, -1)):
        gap = check_minima(data, ice, other, q, S1, EPS1, "v1")
        require(sign*gap > 0, "Wrong corner sign")
        print("corner q =", q.str(9, radius=False), "ice minus other =", gap.str(14))


def certify(data, key, left, right, margin200, tight):
    margins = ("53.29", "11.54", "10.24", "12.59", margin200, "144.34")
    print("pool", len(data), "q >= 0.52")
    normal = bounds(data, B(".52"), True)
    for n, limit in zip(SIZES, margins):
        print("floor", n, fmt(normal[n]))
        require(normal[n] > B(limit), f"{n}, {limit}")
    # Extending just the lower q endpoint, leave the other three ranges fixed.
    a, b = B(left), B(right)
    print("pool", len(data), "q >=", right)
    low = bounds(data, b, True)
    print("q >=", right, "floors", " ".join(f"{n}:{fmt(low[n])}" for n in SIZES))
    require(all(x > 0 for x in low.values()), "Extension not certified")
    edge(data, key, a, b, tight)


if __name__ == "__main__":
    origin = OUT if "--fresh" in sys.argv else HERE
    text = (origin / "xyz/inputs.xyz").read_text(encoding="utf-8")
    require(text == snapshot(), "Inputs differ from the upstream records")
    saved = None
    if "--readback" in sys.argv:
        lines = (origin / "bounds.txt").read_text(encoding="utf-8").splitlines()
        saved = (line for line in lines if "\t" in line)
    print("label P12 -P6 V(d0) V(d1) V_second_derivative_enclosure")
    data = {}
    for header, rows in frames(text):
        add_frame(data, header["label"], rows, saved)
    require(len(data) == 50, "Unexpected input count")
    switch(data)
    certify(data, "200-I", ".51877064", ".51877065", ".75434",
            (".518770646866407799", ".518770646866407800"))
    for header, rows in frames((origin / "xyz/relaxed.xyz").read_text(encoding="utf-8")):
        if header["model"] == "I518" and header["source"] in ("200-I-u", "200-I-i"):
            add_frame(data, "200-R-" + header["source"][-1], rows, saved)
    require(len(data) == 52, "Missing relaxed pair")
    require(saved is None or next(saved, None) is None, "Extra coefficient rows")
    # The narrow 52-frame interval refers to the supplied coordinates only.
    certify(data, "200-R", ".513801", ".513802", "3.3397",
            (".513801707107700644", ".513801707107700645") if origin == HERE else None)
