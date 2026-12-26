"""Bottom-cell diagnostics for the archived Kmec et al. data, Python 3.9+.
Run locally with budget_slices.zip and kmec_82.py, or use --raw DIR after
kmec_data.py --fetch --all --dir DIR. Does not read the whole-domain deficit or run MATLAB.
All indices below are one-based. One-step equivalence and archive label
agreement compare different pairs of quantities.
"""
import argparse
import csv
import io
from math import fsum, sqrt
from pathlib import Path
import sys
from zipfile import ZipFile

from kmec_82 import CELLS, SRC, PAPER

BASE = Path(__file__).resolve().parent
NX = 124
NT = 25
POR, DX, G, MU = .35, .0025, 9810., 9e-4   # [-], m, Pa/m, Pa s
STORAGE = POR*DX                           # m per unit saturation, Eq. (1)
DT = .25e-3 * (DX/.01)**2                  # seconds, PorousMediaFlow.m L74-75
K, KP = float(SRC), float(PAPER)           # intrinsic permeability, m^2
CAP = .05
CASES = {"f403":.03, "f404":.04, "f405":.05}
PLACES = [(i,j) for i in (199,200) for j in range(1,NX+1)]
CONFIGS = ("cumulative", "reset", "printed")


def need(value, message):
    if not value:
        raise ValueError(message)


def subset():
    with ZipFile(BASE/"budget_slices.zip") as z:
        def read(name):
            with z.open(name+".csv") as source:
                for row in csv.reader(io.TextIOWrapper(source, encoding="ascii")):
                    if row[0] not in ("row", "minute"):
                        yield row
        field = {(int(i),int(j)):float(x) for i,j,x in read("field") if int(i)>=199}
        for case in CASES:
            data = {(int(t),int(i),int(j)):(float(s),float(p))
                    for t,i,j,s,p in read(case+"_layers") if int(i)>=199}
            yield case, field, data


def original():
    from kmec_data import members, matrices, sample
    (_, blob), = members("field")
    shape, v = matrices(blob)
    need(shape == (200,130), "field shape")
    offset = {(i,j): (j-1)*200+i-1 for i,j in PLACES}
    field = {key:v["randomPerm"][k] for key,k in offset.items()}
    for case in CASES:
        dims, sat, pressure = sample(case)
        need(dims == (200,124,25), "incomplete MAT file")
        data = {}
        for t in range(1, NT+1):
            for (i,j), off in offset.items():
                k = off + 24800*(t-1)
                data[t,i,j] = sat[k], pressure[k]
        del sat, pressure
        yield case, field, data


def coefficient(r):
    need(r != 0, "unexpected zero in the sampled field")
    return K*(1+r if r>0 else 1/(1-r))


def endpoints(case, field, data):
    """Compute all faces from hydraulic conductivity (m/s) and head (m).
    t=0 uses uniform pressure for differences only. No external bottom face.
    Flow is positive downwards and to the right. The exterior side faces vanish.
    """
    for t in range(NT+1):
        hc, head = {}, {}
        for loc in PLACES:
            s, p = data[(t,)+loc] if t else (CASES[case], 0.)
            need(0 < s < 1, "saturation")
            rel = s**.8 * (1-(1-s**(623/523))**(523/623))**2
            hc[loc] = G/MU * coefficient(field[loc])*rel
            head[loc] = p/G

        def q(a, b):
            return sqrt(hc[a]*hc[b])*((b[0]-a[0])+(head[a]-head[b])/DX)

        side = [0.] + [q((200,j),(200,j+1)) for j in range(1,NX)] + [0.]
        down = [q((199,j),(200,j)) for j in range(1,NX+1)]
        u = [v+left-right for v,left,right in zip(down,side,side[1:])]
        need(abs(fsum(u)-fsum(down))<1e-17, "lateral sum")
        need(min(u)>0, "positive archived net inflow assumed in this diagnostic")
        # The signed candidate b only enters the hypothetical next fine step.
        b = [hc[200,j]*(1+head[200,j]/DX) for j in range(1,NX+1)]
        yield t, u, b if t else None


def compute(case, field, data):
    need(len(field)==2*NX and len(data)==2*NX*NT, "missing cells")
    if case=="f404":
        for (i,j), expected in CELLS.items():
            got = (field[i,j],)+data[1,i,j]+data[2,i,j]
            need(got==expected, "four-cell inputs differ")
    s0 = CASES[case]
    times = list(endpoints(case, field, data))
    out = []
    for j in range(1, NX+1):
        # Fixed-state fluxes. Since samples have positive net inflow, clipping
        # after each increment is equivalent to clipping the accumulated sum.
        increments = []
        last = s0
        recursive = s0
        for t in range(1,NT+1):
            u0 = times[t-1][1][j-1]
            u = times[t][1][j-1]
            b = times[t][2][j-1]
            s = data[t,200,j][0]
            need(s<=CAP and b<=-u, "one-step equivalence conditions")
            trial = s + (DT/STORAGE)*u
            need(0<trial<.999, "other limiter")
            def rule(level):
                return max(trial + (DT/STORAGE)*b, min(trial,level))
            need(rule(1.05)==trial, "unexpected effect at default level")
            increments.append(30*(u0+u)/STORAGE)
            total = fsum(increments)
            recursive = min(CAP,recursive+increments[-1])
            need(abs(recursive-min(CAP,s0+total))<1e-15 and
                 (recursive==CAP)==(s0+total>=CAP), "cumulative vs sequential")
            out.append(dict(case=case,minute=t,column=j,archived_S=s,
                            u_m_s=u,b_m_s=b,T_fine=trial,rule05=rule(.05),
                            cap_fine=min(trial,CAP),rule105=rule(1.05),
                            cumulative=s0+total,reset=last+increments[-1],
                            printed=s0+total*KP/K,
                            kcrit_m2=(CAP-s0)*K/total))
            last = s
    return out


def index(row):
    return row["case"],row["minute"],row["column"]


def diagnostics(all_rows):
    need(len(all_rows)==9300 and len(set(map(index,all_rows)))==9300,"incomplete grid")
    messages = ["PASS 20 embedded inputs, full 3x25x124 grid, lateral cancellation",
                f"dt={DT:g} s, steps per minute={60/DT:.0f}, Table/source ratio={KP/K:.9f}"]
    for group in list(CASES)+["all"]:
        rows = all_rows if group=="all" else [r for r in all_rows if r["case"]==group]
        same = sum(r["rule05"]==r["cap_fine"] for r in rows)
        clipped = sum(r["T_fine"]>CAP for r in rows)
        pins = sum(r["archived_S"]==CAP for r in rows)
        messages.append(f"{group} n={len(rows)} next_fine_rule_matches={same} "
                        f"T_gt_cap={clipped} archived_eq_cap={pins}")
        need(same==len(rows), "one-step disagreement")
        for mode in CONFIGS:
            tp = sum(r[mode]>=CAP and r["archived_S"]==CAP for r in rows)
            fp = sum(r[mode]>=CAP and r["archived_S"]!=CAP for r in rows)
            missed = [index(r) for r in rows if r[mode]<CAP and r["archived_S"]==CAP]
            err = max(abs(min(r[mode],CAP)-r["archived_S"]) for r in rows)
            messages.append(f"  {mode} binary_matches={len(rows)-fp-len(missed)} "
                            f"TP={tp} FP={fp} FN={len(missed)} "
                            f"TN={len(rows)-pins-fp} max_abs_dS={err:.10g}")
            if group=="all":
                expected = [("f404",2,82)] if mode=="cumulative" else []
                need(missed==expected and fp==0, "unexpected binary disagreement")
                for r in rows:
                    if index(r) in missed:
                        messages.append("  only miss: "+str(index(r))+" "+
                                        " ".join(f"{key}={r[key]:.15g}" for key in
                                        ("archived_S","cumulative","reset","printed")))
    default_matches = sum(r["rule105"] == r["cap_fine"] for r in all_rows)
    need(default_matches==2492, "default setting vs hard cap")
    messages.append(f"Enabled default 1.05 vs hard cap: {default_matches} same, "
                    f"{len(all_rows)-default_matches} different. No next-fine-step archive.")
    # Conditional threshold window, holding r, S and P fixed. Every positive
    # coefficient scales the per-column integral linearly. A stored .05 gives
    # a lower bound, a smaller S gives a strict upper bound.
    lower = max((r["kcrit_m2"],index(r)) for r in all_rows if r["archived_S"]==CAP)
    upper = min((r["kcrit_m2"],index(r)) for r in all_rows if r["archived_S"]<CAP)
    need(K<lower[0]<KP<upper[0], "unexpected coefficient threshold")
    messages.append(f"All labels match at fixed-state kappa in [{lower[0]:.12g}, "
                    f"{upper[0]:.12g}) m^2 (limits rounded) from {lower[1]} and {upper[1]}")
    for digits in (4,5,6):
        rounded = float(format(K, f".{digits}g"))
        errors = [index(r) for r in all_rows
                  if (rounded>=r["kcrit_m2"]) != (r["archived_S"]==CAP)]
        messages.append(f"kappa to {digits} significant figures: {rounded:g} m^2, "
                        f"disagreements {errors}")
    # Restrict to columns starting below the cap.
    arrivals = {}
    for r in all_rows:
        if CASES[r["case"]]<CAP:
            key = r["case"],r["column"]
            obs, pred = arrivals.setdefault(key, [None,None])
            arrivals[key] = [obs or (r["minute"] if r["archived_S"]==CAP else None),
                             pred or (r["minute"] if r["cumulative"]>=CAP else None)]
    messages.append(f"Initially below cap: {len(arrivals)} columns, "
                    f"{sum(a is None for a,b in arrivals.values())} never reached in archive. "
                    "Different first minutes (archive, cumulative): "+
                    str([(key,v) for key,v in arrivals.items() if v[0]!=v[1]]))
    return messages


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw",type=Path,metavar="DIR",help="directory of original byte ranges")
    ap.add_argument("--csv",action="store_true",help="all cells, minute trials before clipping")
    args=ap.parse_args()
    if args.raw:
        import kmec_data
        kmec_data.BASE = args.raw.resolve()
    rows=[]
    for case,field,data in (original() if args.raw else subset()):
        rows.extend(compute(case,field,data))
    messages=diagnostics(rows)
    if args.csv:
        writer=csv.DictWriter(sys.stdout,fieldnames=tuple(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(*messages,sep="\n")


if __name__=="__main__":
    main()
