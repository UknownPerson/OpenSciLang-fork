"""Minute-scale water budget below an internal horizontal cut.
Python 3.9+. Read budget_slices.zip offline by default. With --raw DIR, compare
all inputs with the selected Zenodo members obtained using kmec_data.py --fetch --all --dir DIR.
--prepare creates a new derived archive from those members. No networking.
"""
import argparse
import csv
import io
import math
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
SLICES = HERE / "budget_slices.zip"
CASES = {"fig9a": .0003, "f403": .03, "f404": .04, "f405": .05}
H, W, T, FIRST = 200, 124, 25, 189    # 1-based row labels
CUTS = (199, 195, 189)
DX, THETA, WIDTH, QB = .0025, .35, .01, .00008
K0, MU, RHOG = 2.293577981651376e-10, .0009, 9810.
K_TABLE = 2.294e-10  # m^2, Table 1 M136-M138. Only for a fixed-state sensitivity check.
M = 1 - 1 / 6.23
C = THETA * DX**2
RATE = WIDTH * QB
NOTES = """Data attribution and changes
Jakub Kmec, Miloslav Šír, Tomáš Fürst and Rostislav Vodák (2023).
Simulation data for: Semi-continuum modelling of unsaturated porous media flow
to explain the Bauters' paradox. Zenodo v4, 20 February 2023.
https://doi.org/10.5281/zenodo.7657002
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Related article https://doi.org/10.5194/hess-27-1279-2023
Derived subset under CC BY 4.0. Numbers were decoded from the public MAT
files, retained as round-trippable decimal doubles or summed as noted below.
field.csv contains the raw randomPerm values for Fig. 3 (d) rows 189-200,
columns 1-124. For each of the 25 archived minutes, <case>_layers.csv gives
all S and P (Pa) at those indices. <case>_rows.csv gives the sum of S-S0
across all 124 columns for each of the 200 rows, and its min and max S.
One-based indices. No simulated time zero in the files.
fig9a uses Fig9a_initialsaturation_0.0003.mat. f403, f404, f405 use
Fig4_initialsaturation_0.0300.mat, 0.0400.mat and 0.0500.mat, respectively,
under intrinsicpermeability_(d). The 0.04 case is not drawn in Fig. 4.
Source archive: simulation data.zip. See ranges.tsv next to this ZIP for the
full relative paths, inclusive byte ranges, SHA-256 values and member CRC32.
The stem of the range file identifies each case. The field uses field.bin.
The checks/ directory holds final snapshots for additional tests. Nine
Fig2*.csv names correspond to the matching .mat in fig2.bin. The other names
match range stems. For fig9a the first 188 rows at minute 25 appear there,
and rows 189-200 are already in fig9a_layers.csv. All S are dimensionless,
P in pascals. Rows and columns start at 1. No external programs included.
"""


def require(test, why):
    if not test:
        raise ValueError(why)


def encode_csv(rows):
    out = io.StringIO(newline="")
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue().encode("ascii")


def raw_tables():
    from kmec_data import members, matrices, sample
    (_, raw), = members("field")
    dims, data = matrices(raw)
    require(dims == (200, 130), "Fig. 3 field size")
    random = data["randomPerm"]
    yield "README.txt", NOTES.encode("utf8")
    yield "field.csv", encode_csv(
        [("row", "col", "randomPerm")] +
        [(i, j, random[(j-1)*H+i-1]) for i in range(FIRST, H+1)
         for j in range(1, W+1)])
    for case, s0 in CASES.items():
        dims, sat, pres = sample(case)
        require(dims == (H, W, T), "Check complete 200 x 124 x 25 shape")
        rows = [("minute", "row", "sum_delta_S", "min_S", "max_S")]
        layers = [("minute", "row", "col", "S", "P_Pa")]
        for t in range(1, T+1):
            start = (t-1)*W*H
            for i in range(1, H+1):
                places = range(start+i-1, start+W*H, H)
                vals = [sat[k] for k in places]
                rows.append((t, i, math.fsum(x-s0 for x in vals), min(vals), max(vals)))
                if i >= FIRST:
                    layers.extend((t, i, j, sat[k], pres[k]) for j, k in enumerate(places, 1))
        yield case+"_rows.csv", encode_csv(rows)
        yield case+"_layers.csv", encode_csv(layers)
        del sat, pres, layers, rows
    from kmec_extra import extra_tables
    yield from extra_tables(encode_csv)


def prepare():
    with ZipFile(SLICES, "x") as z:
        for key, raw in raw_tables():
            z.writestr(ZipInfo(key), raw, compress_type=ZIP_DEFLATED, compresslevel=6)


def records(z, name, nrows):
    info = z.getinfo(name+".csv")
    require(info.file_size < 4_000_000, "Unexpected CSV size")
    reader = csv.reader(io.StringIO(z.read(info).decode("ascii")))
    next(reader)
    n = 0
    for n, line in enumerate(reader, 1):
        yield line
    require(n == nrows, "Incomplete CSV: "+name)


def permeability(z):
    coeff = {}
    for n, (i, j, raw) in enumerate(records(z, "field", (H-FIRST+1)*W)):
        require((int(i), int(j)) == (FIRST+n//W, 1+n%W), "field order")
        x = float(raw)
        # PorousMediaFlow.m:206-212. The active band has no exact zero.
        require(x != 0., "unexpected zero randomPerm")
        coeff[int(i), int(j)] = K0 * (1+x if x > 0 else 1/(1-x))
    return coeff


def frames(z, case, s0):
    """Read every CSV row in order. Check each lower-band row independently."""
    rows = iter(records(z, case+"_rows", H*T))
    layers = iter(records(z, case+"_layers", (H-FIRST+1)*W*T))
    for t in range(1, T+1):
        totals, cells = [], {}
        smax = 0.
        for i in range(1, H+1):
            minute, ix, val, lo, hi = next(rows)
            require((int(minute), int(ix)) == (t, i), "row order")
            totals.append(float(val))
            require(0 < float(lo) <= float(hi) < 1, "S range")
            smax = max(smax, float(hi))
            if i >= FIRST:
                row = []
                for j in range(1, W+1):
                    mt, ir, jc, s, p = next(layers)
                    require((int(mt), int(ir), int(jc)) == (t, i, j), "layer order")
                    cells[i, j] = float(s), float(p)
                    row.append(float(s))
                require(abs(math.fsum(x-s0 for x in row)-totals[-1]) < 1e-13
                        and (min(row), max(row)) == (float(lo), float(hi)), "row cross-check")
        yield t, totals, cells, smax
    require(next(rows, None) is None and next(layers, None) is None, "extra rows")


def kr(s):
    return s**.8 * (1-(1-s**(1/M))**M)**2


def face_flux(cells, ks, cut, mode="field"):
    """Equation (4), positive down. Sum face flux densities times width, m2/s."""
    terms = []
    for j in range(1, W+1):
        upper, lower = (cut, j), (cut+1, j)
        a, pa = cells[upper]
        b, pb = cells[lower]
        k1, k2 = (K0, K0) if mode == "uniform" else (ks[upper], ks[lower])
        grad = (pb-pa)/DX
        if mode == "wrong_sign":
            grad = -grad
        terms.append(math.sqrt(k1*kr(a)*k2*kr(b)) * (RHOG-grad)/MU)
    return DX * math.fsum(terms)


def q_initial(ks, cut, s0, mode="field"):
    # Uniform initial pressure implies zero gradient. The public code actually
    # leaves the interior flux at zero for the first 1/64000 s. We use the
    # physical t=0+ limit as endpoint in the minute-scale quadrature.
    coeffs = (math.sqrt(ks[cut,j]*ks[cut+1,j]) for j in range(1, W+1))
    total = W*K0 if mode == "uniform" else math.fsum(coeffs)
    return DX * total * kr(s0) * RHOG / MU


def integrate(points, stride=1, which="trap"):
    times = list(range(0, len(points)-1, stride)) + [len(points)-1]
    def value(i, j):
        if which == "left":
            return points[i]
        if which == "right":
            return points[j]
        return (points[i]+points[j])/2
    return math.fsum(60*(j-i)*value(i, j) for i, j in zip(times, times[1:]))


def cap_probe(cells, ks):
    """One predicted step from a saved state, NOT an observed next step.
    Compare the source's correction at S_rs=.05 and 1.05 with a hard ceiling.
    The published source enables 1.05, while .05 is a commented alternative.
    The direct cap is an independent counterexample, not an enabled switch.
    Side fluxes have zero exterior values. The trial is below the .999 limiter.
    """
    def conductivity(place):
        return ks[place]*kr(cells[place][0])/MU

    def flux(a, b, gravity):
        return math.sqrt(conductivity(a)*conductivity(b)) * (
            gravity-(cells[b][1]-cells[a][1])/DX)

    dt = .00025 * (DX/.01)**2
    scale = dt/(THETA*DX)
    net, drain, clipped, distinct = [], [], 0, 0
    for j in range(1, W+1):
        at = (H, j)
        top = flux((H-1, j), at, RHOG)
        left = flux((H, j-1), at, 0) if j > 1 else 0.
        right = flux(at, (H, j+1), 0) if j < W else 0.
        s, p = cells[at]
        q = top + left - right
        b = conductivity(at)*(RHOG+p/DX)
        trial = s + scale*q
        require(0 < trial < .999 and b < 0 and s <= .05, "probe outside domain")
        def step(rs):
            return max(trial+scale*b, min(trial, rs))
        require(step(1.05) == trial, "unexpected default correction")
        clipped += trial > .05
        distinct += step(.05) != min(trial, .05)
        net.append(q)
        drain.append(-b)
    return (clipped, distinct, min(net), max(net), min(drain),
            min((capacity/q for capacity, q in zip(drain, net) if q > 0),
                default=math.inf))


COLUMNS = ("case", "minute", "S0", "input_m2", "stored_m2", "deficit_m2",
           "Smax", "bottom_min", "bottom_max", "n_eq_0p05",
           "Q199_m2_s", "int199_m2", "bottom_stored_m2", "inferred_sink_m2",
           "upper_residual_m2", "cut195_sink_m2", "cut189_sink_m2")


def assess(z, case, s0, ks):
    flow = {cut: [q_initial(ks, cut, s0)] for cut in CUTS}
    tests = {m: [q_initial(ks, 199, s0, m)] for m in ("uniform", "wrong_sign")}
    out, probes = [], []
    first_capped = first_deficit = None
    for t, totals, cells, smax in frames(z, case, s0):
        water_in = RATE * (60*t)
        stored = C * math.fsum(totals)
        deficit = water_in-stored
        bottom = [cells[H,j][0] for j in range(1, W+1)]
        ncap = bottom.count(.05)
        probes.append(cap_probe(cells, ks))
        if first_capped is None and ncap:
            first_capped = t
        if first_deficit is None and deficit > 1e-10:
            first_deficit = t
        for m, q in tests.items():
            q.append(face_flux(cells, ks, 199, m))
        sink = {}
        for cut, q in flow.items():
            # This is an INTERNAL face. No archived boundary flux is read.
            q.append(face_flux(cells, ks, cut))
            sink[cut] = integrate(q)-C*math.fsum(totals[cut:])
        below = C*totals[-1]
        above = C*math.fsum(totals[:-1])
        integ = integrate(flow[199])
        # This equivalent form makes explicit that shared bottom storage
        # cancels out of the residual. No boundary condition is fitted.
        closure = water_in - above - integ
        require(abs(closure - (deficit - sink[199])) < 1e-16, "balance identity")
        out.append((case, t, s0, water_in, stored, deficit, smax,
                    min(bottom), max(bottom), ncap, flow[199][-1], integ,
                    below, sink[199], closure, sink[195], sink[189]))
    require(len(out) == T and all(len(v) == T+1 for v in flow.values()), "frame count")
    print(f"{case} S0={s0} frames={len(out)} I={water_in:.9g} A={stored:.12g} "
          f"A/I={stored/water_in:.10f} D={deficit:.11g} loss%={100*deficit/water_in:.8f}")
    print(f"  first_0.05={first_capped} first_D_gt_1e-10={first_deficit} "
          f"bottom=[{min(bottom):.12g},{max(bottom):.12g}] equal={ncap}/124 "
          f"Smax_all={max(r[6] for r in out):.8f}")
    print(f"  integral={integ:.11g} bottom_storage={below:.11g} sink199={sink[199]:.11g} "
          f"residual={closure:.7g} max_abs_residual_25frames={max(abs(r[14]) for r in out):.7g}")
    print("  sink_by_cut_m2 " + " ".join(f"{i}={sink[i]:.11g}" for i in CUTS))
    print(f"  one_step_probes={W*T} trial_gt_cap={sum(v[0] for v in probes)} "
          f"diff_vs_simple_cap={sum(v[1] for v in probes)} "
          f"min_net={min(v[2] for v in probes):.8g} max_net={max(v[3] for v in probes):.8g} "
          f"min_abs_b={min(v[4] for v in probes):.8g} "
          f"min_capacity_ratio={min(v[5] for v in probes):.8g}")
    require(all(v[1]==0 for v in probes), "one-step equivalence failed")
    q = flow[199]
    variants = {"trap_1min": sink[199], "trap_2min": integrate(q, 2)-below,
                "trap_5min": integrate(q, 5)-below,
                "left": integrate(q, which="left")-below,
                "right": integrate(q, which="right")-below,
                # At fixed S, P and randomPerm, the entire integral scales
                # linearly with kappa0. Stored water is unchanged.
                "table_kappa": integ*(K_TABLE/K0)-below,
                "omit_storage": integ, "reverse_flow": -integ-below,
                **{m: integrate(v)-below for m, v in tests.items()}}
    print("  estimates_m2 " + " ".join(f"{m}={x:.9g}" for m, x in variants.items()))
    if case != "fig9a":
        print("  percent_abs_error_vs_D " + " ".join(
            f"{m}={100*abs(x/deficit-1):.6g}" for m, x in variants.items()))
        print(f"  equivalent_q_in_if_zero_sink={stored/(WIDTH*60*T):.9g} "
              f"q_from_upper_balance={(above+integ)/(WIDTH*60*T):.9g} m/s")
        require(deficit > 0 and abs(closure) < .01*deficit, "1 percent diagnostic")
        require(variants["reverse_flow"] < 0, "direction control")
    else:
        require(abs(deficit) < 1e-10 and abs(sink[199]) < 1e-10, "dry control")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare", action="store_true", help="create missing slices ZIP")
    ap.add_argument("--raw", type=Path, metavar="DIR", help="re-derive all slices from original chunks and compare")
    ap.add_argument("--csv", action="store_true", help="emit all 100 minutes to stdout")
    args = ap.parse_args()
    if args.raw:
        import kmec_data
        kmec_data.BASE = args.raw.resolve()
    elif args.prepare:
        ap.error("--prepare also needs --raw DIR")
    if args.prepare:
        prepare()
    with ZipFile(SLICES) as z:
        if args.raw:
            for name, expected in raw_tables():
                require(z.read(name) == expected, "raw mismatch: " + name)
            if not args.csv:
                print("Compared 100 frames, Fig. 3 band and 19 control snapshots with 23 MAT members.")
        k = permeability(z)
        minute_rows = []
        if args.csv:
            import contextlib
            with contextlib.redirect_stdout(io.StringIO()):
                for tag, s0 in CASES.items():
                    minute_rows.extend(assess(z, tag, s0, k))
            print(encode_csv([COLUMNS] + minute_rows).decode("ascii"), end="")
        else:
            for tag, s0 in CASES.items():
                assess(z, tag, s0, k)


if __name__ == "__main__":
    main()
