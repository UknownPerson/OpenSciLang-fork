"""Small offline pass over supplied derived tables. Python 3.9+, no external packages.
See RUN.md for regenerating them from the original sources. No downloads.
"""
import csv
import json
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_FLOOR
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
KEYS = {"A":"touched_median", "C":"center_median", "F":"full_median",
        "W":"overlap_median","Apos":"finite_positive_median","Cpos":"center_positive_median"}


def read(file):
    with (HERE/file).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def indexed(file):
    records = read(file)
    data = {int(r["id"]):r for r in records}
    assert len(data) == len(records)
    return data


def rank(values, i):
    return 1+sum(x>values[i] for x in values.values())


def bounds(lo, hi, i):
    # Offset choices may differ for each object. Ties receive the same rank.
    return (1+sum(lo[j]>hi[i] for j in lo if j!=i),
            1+sum(hi[j]>lo[i] for j in lo if j!=i))


def check_claim_inputs(records):
    # Link every structured ID9 comparison to the derived full-precision table.
    doc=json.loads((HERE/"claim.json").read_bytes())
    cases=[r for r in doc["cases"] if r["kind"]=="example"]
    assert len(cases)==46
    by_name={r["name"]:r for r in cases}
    for i,r in records.items():
        if i == 9:
            continue
        case=by_name[f"ID9 vs ID{i}"]
        q={k:D(v) for k,v in case["inputs"].items()}
        assert q["a"]==D(records[9]["touched_median"]) and q["b"]==D(r["touched_median"])
        assert q["a"]-q["da"]==D(records[9]["boundary_low"])
        assert q["b"]+q["db"]==D(r["boundary_high"])
        assert case["expected"] is True
    print("Claim inputs linked to all 46 native competitor intervals.")


def cohort():
    s = {int(r["id"][2:]):r for r in read("s2.csv") if r["id"]!="Median"}
    c = indexed("cohort.csv")
    rock = {i for i,v in c.items() if v["type"] in ("RG_active","RG_inactive")}
    files = [{i for i,v in c.items() if v["from_"+y]=="1"} for y in ("2019","2022","2023","2024")]
    all4 = set.intersection(*files)
    assert len(rock)==59 and len(s)==47 and set(s)==(all4 & rock)
    assert set(s)=={i for i,r in c.items() if r["table_S2"]=="1"}
    print("All file counts",list(map(len,files)),"rock",[len(f&rock) for f in files],
          "four periods",len(all4),"exclude",sorted(all4-rock),"S2",len(s))
    print("2023 file labels outside S2", sorted(files[2]-s.keys()))
    high = [i for i,r in s.items() if D(r["Median"])>D(".50")]
    print("S2 median <=.50",len(s)-len(high),"above",high)
    assert len(high)==12
    return s


def native(s, records, graph):
    check_claim_inputs(records)
    proof = indexed("audit.csv")
    assert set(s) == set(records) == set(proof) == set(graph)
    for i,r in records.items():
        for k, v in proof[i].items():
            name = "finite_zero" if k=="touched_zero" else k
            assert r[name] == v
        assert int(r["finite_xor_touch"]) == 0
        assert int(r["finite_n"])==int(r["touched_n"])
        assert int(r["finite_n"])+int(r["nan_n"]) == int(r["rows"])*int(r["cols"])
        assert r["entire_finite_median"]==r["touched_median"]
        assert r["file"]==f"movement_rate_results_poly{i}_first_image_time_2023_clipped.tif"
    for key in ("bytes","finite_n","finite_zero","nan_n","center_n","center_zero","full_n","finite_outside_center"):
        print(key,sum(int(r[key]) for r in records.values()))
    t = next(r for r in read("t7.csv") if r["period"]=="2023-2024")
    names = {4:"DosLenguas", 5:"ElPaso", 9:"ID9", 40:"ID40"}
    reported = {i:D(t[k+"_HCh"]) for i,k in names.items()}
    print("Printed V/L and V-L")
    for i,k in names.items():
        v,l = reported[i],D(t[k+"_LoD"])
        print(i,"V",v,"L",l,"V/L",round(v/l,5),"V-L",v-l)
    print("Area (km2) of middle S2 object",median(float(r["dbf_m2"]) for r in records.values())/1e6)
    med = {m:{i:float(r[key]) for i,r in records.items()} for m,key in KEYS.items()}
    lo = {i:float(r["boundary_low"]) for i,r in records.items()}
    hi = {i:float(r["boundary_high"]) for i,r in records.items()}
    for m,vs in med.items():
        if m in ("A","C","F","W"):
            assert all(lo[i]<=v<=hi[i] for i,v in vs.items())
        nearest, floor = [sum(D(str(vs[i])).quantize(D(".01"),rounding=mode)==value
                              for i,value in reported.items()) for mode in (ROUND_HALF_UP,ROUND_FLOOR)]
        misses = [i for i,v in vs.items() if not float(graph[i]["low"])<=v<=float(graph[i]["high"])]
        err = max((abs(v-float(graph[i]["v"])),i) for i,v in vs.items())
        pos = [x for x in vs.values() if x>0]
        print(m, "first", sorted(vs,key=vs.get,reverse=True)[:5],
              "rank40",rank(vs,40),"median",round(median(vs.values()),6),
              "positive n/median",len(pos),round(median(pos),6),
              "T7 nearest/trunc",nearest,floor,"S5 misses",len(misses),sorted(misses)[:4],"max err",err)
        if m=="A":
            assert not misses and nearest==4 and rank(vs,9)==1 and rank(vs,40)==12
        if m=="C":
            assert misses==[39] and rank(vs,9)==1 and rank(vs,40)==12
    active={i for i,r in records.items() if r["type"]=="RG_active"}
    positive={i for i,v in med["A"].items() if v>0}
    print("Active/positive/shared",len(active),len(positive),len(active&positive))
    assert (len(active),len(positive),len(active&positive))==(28,28,19)
    for label,ids in (("active",active),("positive",positive)):
        print(label,"median km2",median(float(records[i]["dbf_m2"])/1e6 for i in ids),
              "median A",median(med["A"][i] for i in ids))
    print("Active only",sorted(active-positive),"positive only",sorted(positive-active))
    rival = max((j for j in hi if j!=9),key=hi.get)
    print("Boundary: leader min",lo[9],"rival",rival,"max",hi[rival],"gap",lo[9]-hi[rival])
    print("Boundary rank outer bounds",[(k,bounds(lo,hi,k))for k in [9,11,15,40]])
    print("Counterfactual 357-390 day limits",lo[9]*365/390,hi[rival]*365/357)
    assert lo[9] > hi[rival] and lo[9]*365/390>hi[rival]*365/357
    print("ID9 minus ID40 (A)",med["A"][9]-med["A"][40])
    print("ID11 minus ID15 (A,C)",*(med[m][11]-med[m][15] for m in ("A","C")))
    print("ID39 zeros A/C", records[39]["finite_zero"],records[39]["finite_n"],
          records[39]["center_zero"],records[39]["center_n"])
    for m in ("A","C"):
        diff = [i for i in s if (med[m][i]>0) != (med["A"][i]>0)]
        print("positive median set differs from A",m,diff)
    # Readable crosswalk, no coordinates or personal information.
    out = []
    for i in sorted(s,key=lambda k:(-med["A"][k],k)):
        rec = dict(id=i,S2_2023=s[i]["2023-2024"],S2_median=s[i]["Median"],
                   printed_V=reported.get(i,""),printed_LoD=t[names[i]+"_LoD"] if i in names else "",
                   S5_est=round(float(graph[i]["v"]),5))
        for m in ("A","C","F","W"):
            rec[m]=round(med[m][i],9)
            rec[m+"_rank"]=rank(med[m],i)
        rec["edge_min"],rec["edge_max"] = round(lo[i],9),round(hi[i],9)
        out.append(rec)
    with (HERE/"results.csv").open("w",encoding="utf8",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(out)
    return med


def plot(graph):
    for i,r in graph.items():
        y0,y2,yv = map(float,(r["y0"],r["y2"],r["yv"]))
        a,b = y0-yv,y0-y2
        assert abs(2*a/b-float(r["v"]))<1e-10
        assert abs(max(0,2*(a-3)/(b+3))-float(r["low"]))<1e-10
        assert abs(2*(a+3)/(b-3)-float(r["high"]))<1e-10
    last=max(float(r["high"]) for i,r in graph.items() if i!=9)
    assert last<1.175
    print("S5 other 46 largest upper",last)
    # Ref. companion sources.py: ID11, x=372, grey dashes at y=348.
    r=graph[11]
    a,b=float(r["y0"])-float(r["yv"]),float(r["y0"])-348
    assert a==42.5 and b==7
    print("ID11 graph ratio",a/b,"eps 1.5 lower",(a-3)/(b+3),
          "eps 2 lower (same origin)",a/(b+4),"ID40 upper",.565/.155)
    assert min((a-3)/(b+3),a/(b+4)) > .565/.155


def threshold_checks(med):
    rows=read("threshold.csv")
    pairs={(int(row["id"]),row["mask"]) for row in rows}
    assert len(rows)==8 and pairs=={(i,m) for i in (4,5,9,40) for m in ("A","C")}
    for row in rows:
        i,m=int(row["id"]),row["mask"]
        assert float(row["unfiltered"]) == med[m][i]
        assert float(row["positive_median"]) == med[m+"pos"][i]
        assert float(row["above_median"])>=float(row["positive_median"])>float(row["printed_v"])+.01
    print("All 8 strict pixel threshold examples miss Table 7, including positive-only limit.")


def coarsening(med):
    data = read("scale.csv")
    assert len(data)==564
    margins=[]
    print("Scale stress: mask size method min9 other maxOther margin ranks11 ranks40")
    for mask in ("A","C"):
        for size in (10,20,40):
            for rule in ("mean","median"):
                rows=[r for r in data if (r["mask"],int(r["block_m"]),r["statistic"])==(mask,size,rule)]
                lo={int(r["id"]):float(r["low"]) for r in rows}
                hi={int(r["id"]):float(r["high"]) for r in rows}
                assert set(lo)==set(med[mask]) and len(rows)==len(lo)
                for r in rows:
                    k=int(r["id"])
                    assert int(r["phases"])==(size//5)**2 and float(r["native"])==med[mask][k]
                    assert lo[k]<=float(r["origin"])<=hi[k]
                rival=max((i for i in hi if i!=9),key=hi.get)
                gap=lo[9]-hi[rival]
                margins.append(gap)
                print(mask,size,rule,f"{lo[9]:.6f}",rival,f"{hi[rival]:.6f}",f"{gap:.6f}",
                      bounds(lo,hi,11),bounds(lo,hi,40))
    print("Scale estimates",sum(int(r["phases"]) for r in data),"minimum gap",min(margins))
    assert min(margins)>0


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    s=cohort()
    graph=indexed("s5.csv")
    med=native(s,indexed("rank.csv"),graph)
    plot(graph)
    threshold_checks(med)
    coarsening(med)
    print("PASS: 47-object cross-check. See results.csv for individual results.")
