"""Recheck which sample supports the rank, and the conditional Table 4 implication.
Only Python's standard library and the supplied tables are needed.
"""
import csv
from pathlib import Path
from statistics import mean, median

ROOT=Path(__file__).resolve().parent


def load(name):
    with (ROOT/name).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def require(test, label):
    if not test:
        raise ValueError(label)


def main():
    rows={int(r["id"]):r for r in load("rank.csv")}
    panel={int(r["id"]):r for r in load("s5.csv")}
    traces=load("limits.csv")
    dashed={int(r["id"]):r for r in traces if r["start"]=="2023"}
    target=next(r for r in load("t7.csv") if r["period"]=="2023-2024")
    paper={4:"DosLenguas",5:"ElPaso",9:"ID9",40:"ID40"}
    printed={i:float(target[name+"_LoD"]) for i,name in paper.items()}
    a={i:float(r["touched_median"]) for i,r in rows.items()}
    c={i:float(r["center_median"]) for i,r in rows.items()}
    require(a.keys()==panel.keys()==dashed.keys() and len(a)==47, "different samples")
    # Table 5 identifies nine examples, not the full size classes.
    groups={"T5 small fast":{24,40,50},"T5 small":{24,40,50,35,39,44},
            "area <0.1 km2":{i for i,r in rows.items() if float(r["dbf_m2"])<100000},
            "inactive":{i for i,r in rows.items() if r["type"]=="RG_inactive"},
            "S2":set(a)}
    for label,ids in groups.items():
        above=sorted((i for i in ids if a[i]>a[40]),key=a.get,reverse=True)
        print(label,len(ids),"rank40",len(above)+1,"faster",above)
    print("T5 small fast speeds",[(i,a[i]) for i in (24,40,50)])
    require(a[40]>max(a[24],a[50]) and a[15]>a[40], "group contrast")
    require(max(groups["area <0.1 km2"],key=a.get)==15,"small leader")
    peak=max(rows,key=lambda i:float(rows[i]["center_max"]))
    print("center-pixel maximum",peak,rows[peak]["center_max"])
    # Printed Table 4, p. 2264. This is a conditional test of inclusion, not a
    # reproduction of the unknown random-point LoD calculation.
    n=28
    pos={i for i in a if a[i]>0}
    other={i for i in c if c[i]>0}
    require(len(pos)==n and len(other)<n,"sample sizes")
    order=sorted(pos,key=a.get)
    print("A positive",len(pos),sorted(pos))
    print("Middle two",[(i,a[i]) for i in order[13:15]])
    print("Positive A,C",median(a[i] for i in pos),len(other),median(c[i] for i in other))
    require(round(median(a[i] for i in pos),2)==float(target["All_HCh"]),"printed V")
    # Counterexample to using n and a median *alone*, not to V>L>=0.
    changed=(pos-{39})|{13}
    require(len(changed)==n and a[13]==0 and
            median(a[i] for i in changed)==median(a[i] for i in pos),"set counterexample")
    print("Swap 39 for 13: n and median preserved but zero violates strict threshold")
    for key in ("dV_table7","dL_table7"):
        diff=[abs(float(r[key])) for r in traces if r[key]]
        require(len(diff)==16,"table control count")
        print("render control",key,"MAE,max",mean(diff),max(diff))
    for i in (5,9):
        print("signed V errors for",i,[round(float(r["dV_table7"]),5) for r in traces if int(r["id"])==i])
    for name,values in (("native V",{i:float(r["v"]) for i,r in panel.items()}),("A",a),("C",c)):
        err=[(abs(float(dashed[i]["render_V"])-values[i]),i) for i in rows]
        print("render vs",name,"MAE, max (value,ID)",mean(v for v,i in err),max(err))
    estimates={i:[float(dashed[i][k]) for k in ("native_L","render_L") if dashed[i][k]] for i in pos}
    for key in ("native_L","render_L"):
        read={i:float(r[key]) for i,r in dashed.items() if r[key]}
        print(key,"missing",sorted(set(a)-set(read)),"missing positive",sorted(pos-set(read)))
        print("known at positive A, point V>L",sum(a[i]>read[i] for i in pos & read.keys()))
        print("ID56 V,L,V-L",a[56],read[56],a[56]-read[56])
        for eps in (0.02,0.04):
            guaranteed=sum(a[i]>read[i]+eps for i in pos & read.keys())
            possible=sum(i not in read or a[i]>read[i]-eps for i in pos)
            print("L tolerance",eps,guaranteed,possible)
    print("native L, positive median",median(estimates[i][0] for i in pos))
    # Simultaneously vary available L readings by +/-e. Pin four Ls at
    # their printed central values. No adjustment to A medians. Each candidate
    # L must lie below A. The constructed midpoints are not observations.
    for eps in (0.020,0.021,0.040):
        candidate={}
        impossible=[]
        for i in sorted(pos):
            lo=max(0,max(estimates[i])-eps)
            hi=min(a[i],min(estimates[i])+eps)
            if i in printed:
                lo=max(lo,printed[i])
                hi=min(hi,printed[i])
            if lo>hi or lo>=a[i]:
                impossible.append(i)
            else:
                candidate[i]=(lo+hi)/2
                require(0<=candidate[i]<a[i],"strict bound")
                require(all(abs(candidate[i]-v)<=eps+1e-12 for v in estimates[i]),"reading bound")
        print("Joint tolerance",eps,"infeasible IDs",impossible)
        if eps==.020:
            require(impossible==[56],"negative control")
        else:
            require(not impossible and round(median(candidate.values()),2)==float(target["All_LoD"]),"LoD witness")
            print("constructed only: median L",median(candidate.values()),"L56",candidate[56])
    print("PASS: a unique conditional candidate set, no claim of an observed selection.")


if __name__=="__main__":
    main()
