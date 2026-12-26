"""Independent checks using the distributed CSV slices only.
Run beside kmec_budget.py, kmec_data.py, kmec_labels.py, kmec_82.py,
minutes.csv and budget_slices.zip.
Does not run the original model or write any files.
"""
import csv
from io import StringIO
from math import fsum, isclose, sqrt
from pathlib import Path
from zipfile import ZipFile

import kmec_budget as main
import kmec_data as data
import kmec_labels as labels

ROOT = Path(__file__).resolve().parent


def ensure(value, msg):
    if not value:
        raise RuntimeError(msg)


def table(z, name):
    return csv.DictReader(StringIO(z.read(name+".csv").decode("ascii")))


def agrees(a, b, msg):
    ensure(isclose(a, b, rel_tol=2e-11, abs_tol=2e-17),
           f"{msg}: {a!r} vs {b!r}")


def synthetic():
    # Constant conductivity, flat pressure: a closed form flux and its sign.
    ks = {(i,j): 1e-10 for i in (199,200) for j in range(1,125)}
    state = {k: (1., -100.) for k in ks}
    q = main.face_flux(state, ks, 199)
    agrees(q, .31*1.e-10*9810/.0009, "gravity-only flow")
    # Hydrostatic column: zero flow. Twice this gradient reverses it.
    for factor in (1., 2.):
        for j in range(1,125):
            state[200,j] = (1., -100. + factor*24.525)
        agrees(main.face_flux(state, ks, 199), (1-factor)*q, "pressure gradient")
    for stride in (1,2,5):
        agrees(main.integrate([1.e-8*t for t in range(26)], stride),
               1500*25e-8/2, "integral of linear flow")
    try:
        data.checked(bytes(200061), "field")
    except ValueError as exc:
        ensure("SHA-256" in str(exc), "length and content are distinct checks")
    else:
        raise RuntimeError("corrupt field accepted")
    print("PASS constant head-gradient, hydrostatic zero, reversed gradient, linear quadrature, corrupt chunk")


def sample_checks(z, case, initial, rows, k):
    # Independent implementation in water head units (m).
    def conductivity(i, j, s):
        m = 5.23/6.23
        rel = s**.8 * (1-(1-s**(6.23/5.23))**m)**2
        return 9810/.0009 * k[i,j] * rel

    def section(t, h):
        vals = []
        for j in range(1,125):
            a, u = field[t,h,j] if t else (initial,0.)
            b, v = field[t,h+1,j] if t else (initial,0.)
            dh = .0025 + (u-v)/9810
            vals.append(dh*sqrt(conductivity(h,j,a)*conductivity(h+1,j,b)))
        return fsum(vals)
    field = {(int(r["minute"]),int(r["row"]),int(r["col"])): (float(r["S"]),float(r["P_Pa"]))
             for r in table(z,case+"_layers")}
    sums = {(int(r["minute"]),int(r["row"])): float(r["sum_delta_S"])
            for r in table(z,case+"_rows")}
    ensure(len(field)==25*12*124 and len(sums)==25*200, "data dimensions")
    get = {int(r["minute"]):r for r in rows if r["case"] == case}
    ensure(set(get) == set(range(1,26)), "timestamps")
    aeps = []
    for h in (189,195,199):
        flows = [section(t,h) for t in range(26)]
        name = "inferred_sink_m2" if h==199 else f"cut{h}_sink_m2"
        for t in range(1,26):
            r = get[t]
            factor = .35/400**2
            a = fsum(sums[t,i] for i in range(1,201))*factor
            # Recompute the storage below the cut directly from S, no row aggregates.
            low = factor*fsum(field[t,i,j][0]-initial
                              for i in range(h+1,201) for j in range(1,125))
            transfer = 60*(fsum(flows[1:t])+(flows[0]+flows[t])/2)
            agrees(transfer-low, float(r[name]), case+" cut")
            if h != 199:
                continue
            d = t*.000048-a
            agrees(d, float(r["deficit_m2"]), "domain")
            agrees(flows[t], float(r["Q199_m2_s"]), "head form")
            agrees(low, float(r["bottom_stored_m2"]), "bottom")
            n = sum(field[t,200,j][0] == .05 for j in range(1,125))
            ensure(n == int(r["n_eq_0p05"]), "bottom count")
            ensure((d>1.e-10) == (n>0), "timing mismatch")
            aeps.append(abs(d-transfer+low))
    d25 = float(get[25]["deficit_m2"])
    print(f"PASS {case}: 25 frames x 3 cuts, peak abs residual {max(aeps):.6g} m2, "
          f"first half-interval sensitivity={30*flows[0]:.8g} m2, "
          f"initial one-step scale={flows[0]/64000:.8g} m2")
    if initial>.01:
        ensure(abs(d25)>1000*max(aeps), "terminal signal vs largest residual")


def crosscheck_local(rows):
    """Check the internal-face and cell scales independently of the deficit."""
    section = {(r["case"],int(r["minute"])):r for r in rows}
    ensure((main.K0,main.K_TABLE,main.DX,main.THETA,main.MU,main.RHOG)==
           (labels.K,labels.KP,labels.DX,labels.POR,labels.MU,labels.G),
           "constants disagree")
    for case,field,data_band in labels.subset():
        grid = labels.compute(case,field,data_band)
        by_time = {t:[] for t in range(1,26)}
        for x in grid:
            by_time[x["minute"]].append(x)
        for t,part in by_time.items():
            rec = section[case,t]
            ensure(len(part)==124, "124 columns required")
            # Closed walls imply lateral-face cancellation. The cell net
            # density u in m/s must sum, after multiplication by dx, to Q199.
            agrees(main.DX*fsum(x["u_m_s"] for x in part),
                   float(rec["Q199_m2_s"]), "internal face vs column net")
            # Integrate all columns BEFORE any cap, then compare with the
            # actual last row. Both storage factors are required.
            below = main.C*fsum(x["archived_S"]-labels.CASES[case] for x in part)
            inferred = main.C*fsum(x["cumulative"]-x["archived_S"] for x in part)
            agrees(below, float(rec["bottom_stored_m2"]), "bottom storage")
            agrees(inferred, float(rec["inferred_sink_m2"]), "uncapped column budget")
            rounded = main.C*fsum(x["printed"]-x["archived_S"] for x in part)
            agrees(rounded, float(rec["int199_m2"])*main.K_TABLE/main.K0-below,
                   "table kappa changes flux only")
    print("PASS 75 row budgets from local uncapped trials, both kappa precisions")


def run():
    synthetic()
    rows = list(csv.DictReader((ROOT/"minutes.csv").read_text(encoding="utf8").splitlines()))
    ensure(len(rows)==100, "missing results")
    with ZipFile(ROOT/"budget_slices.zip") as z:
        ensure(z.testzip() is None, "ZIP integrity")
        k = {}
        for r in table(z,"field"):
            x = float(r["randomPerm"])
            k[int(r["row"]),int(r["col"])] = (2.293577981651376e-10
                                               * (1+abs(x))**(1 if x>0 else -1))
        ensure(len(k)==12*124, "field size")
        for name, s0 in [("fig9a",.0003),("f403",.03),("f404",.04),("f405",.05)]:
            sample_checks(z, name, s0, rows, k)
    crosscheck_local(rows)


if __name__ == "__main__":
    run()
