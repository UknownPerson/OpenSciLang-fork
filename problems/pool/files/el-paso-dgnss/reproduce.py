"""One analysis of the EP 2023-24 DGNSS medians. No network or raster input.
Usage: python -B reproduce.py [--source DGNSS_All.csv IANIGLA_Inventory_OBJECTID_final.zip]
Outputs are millimetres (raw) or mm per year (annualized). See RUN.md.
"""
import argparse
import csv
from pathlib import Path
from collections import Counter
from datetime import date
from decimal import Decimal as D, ROUND_HALF_EVEN
from itertools import combinations
from math import comb, sqrt
from statistics import median, median_high
from ep_data import load, geometry, components, check

IDS = set(range(1,37))
C = {18,19,27,29,30,31,32,33,34,35}       # comparison only, legacy C2
G = {10,13,18,19,26,27,30,31,33,35}       # no spatial restriction
W = {10,13,18,19,27,30,32,33,34,35}       # all inventory-inside sites on
TARGET = (160,660,300,70)                  # on V, on H, off V, off H
POLICIES = ("strict2","even2","strict1")
EPS=1e-8                                  # mm, only for roundoff comparisons
SHORT=(date(2024,2,14)-date(2023,2,2)).days
LONG=(date(2024,2,14)-date(2023,2,1)).days

def rates(raw,year=365.25,short=(1,),durations=None):
    rates_by_site={}
    for i,(v,h) in raw.items():
        days=SHORT if i in short else LONG
        days=(durations or {}).get(i,days)
        rates_by_site[i]=(v*year/days,h*year/days)
    return rates_by_site

def four(data,off,method=median):
    return tuple(method(data[i][j] for i in group)
                 for group in (IDS.difference(off),off) for j in (0,1))

def band(value,n,policy):
    """-1 below, 0 accepted, +1 above. Strict excludes exact endpoints."""
    step=100 if n==2 and policy=="strict1" else 10
    diff=value-TARGET[n]
    a=abs(diff)-step/2
    if a < -EPS or (abs(a)<=EPS and policy=="even2" and (TARGET[n]//step)%2==0):
        return 0
    return -1 if diff<0 else 1

def hit(vals,policy):
    return all(band(v,j,policy)==0 for j,v in enumerate(vals))

def fmt(seq):
    return " ".join(f"{x:.6f}" for x in seq)

def ids(seq):
    return " ".join(map(str,sorted(seq)))

def controls():
    check((SHORT,LONG)==(377,378),"duration")
    check(median([1,2,7,8])==4.5 and median_high([1,2,7,8])==7,"median choice")
    check(components({1:(1,1,10,4,5,8)})[1]==(-2,5),"3-4-5 sign control")
    check(band(305,2,"strict2")==1 and band(305,2,"even2")==0 and
          band(295,2,"even2")==0 and band(75,3,"even2")==1 and
          band(250,2,"strict1")==-1 and band(251,2,"strict1")==0,"ties")
    check(D("0.305").quantize(D("0.01"),rounding=ROUND_HALF_EVEN)==D("0.30"),"even")
    print("Controls passed: 3-4-5, sign, times, medians, ties, geometry")

def required(raw):
    """Prune by order statistics. A raw mean of middle ranks, B annual upper."""
    z=sorted(IDS,key=lambda i:raw[i][0])
    h=sorted(IDS,key=lambda i:-raw[i][1])
    need=set(z[:14])|set(h[:13])
    check(need==set(z[:14])|set(h[:14]) and len(need)==17,"necessary IDs")
    # Omitting one of the first 14 in either list cannot improve on losing the 14th.
    check((raw[z[12]][0]+raw[z[14]][0])/2>165 and
          (raw[h[12]][1]+raw[h[14]][1])/2<655,"A rank pruning")
    check(raw[z[14]][0]*365/LONG>165 and raw[h[13]][1]*366/SHORT<655,
          "B rank pruning")
    bound=(raw[h[12]][1]+raw[h[13]][1])/2
    print("Required inside the surface group",ids(need))
    print("H ranks 13,14 descending",h[12],h[13],fmt([raw[h[12]][1],raw[h[13]][1]]))
    print("H midpoint upper raw, Y365, Y365.25, Y366, relaxed",
          fmt([bound,*(bound*y/SHORT for y in (365,365.25,366)),(bound+sqrt(2))*366/376]))
    check((bound+sqrt(2))*366/376<655,"robust annual midpoint bound")
    check(raw[h[13]][1]<655 and raw[h[12]][1]>665,"raw rank gap")
    check(raw[h[12]][1]*365/SHORT>665 and raw[h[12]][1]*366/LONG>665,
          "short EP36 and leap-year failures")
    return need

def dates(raw):
    # Test endpoints of [365,365.25] x {377,378}. All bands except
    # the on-H class of EP36 are constant. No need to assume a common day.
    for mode in POLICIES:
        varying=set()
        for i in IDS:
            for j in range(4):
                possible={band(raw[i][j%2]*y/t,j,mode) for y in (365,365.2425,365.25)
                          for t in (SHORT,LONG)}
                if len(possible)>1:
                    varying.add((i,j))
        check(varying=={(36,1)},"date sensitivity "+repr(varying))
    print("Annual upper changing classification only at EP36 on-H; 377/378 days")
    for y in (365,365.2425,365.25,366):
        print(y,fmt([raw[36][1]*y/t for t in (SHORT,LONG)]))

def sample_counts(raw,annual,need,geo):
    # Compute all (A,B) matches for each convention. No pruning by geography.
    # Store only matching outer groups; A and B must share the same group to intersect.
    good={p:(set(),set()) for p in POLICIES}
    examined=0
    exact_C=0
    Cvals=four(raw,C)
    endpoints=Counter()
    for off in combinations(sorted(IDS-need),10):
        examined+=1
        a=four(raw,off)
        b=four(annual,off,median_high)
        exact_C+=int(a==Cvals)
        for policy,(ga,gb) in good.items():
            if hit(a,policy):ga.add(off)
            if hit(b,policy):gb.add(off)
        if hit(a,"even2") and not hit(a,"strict2"):endpoints[a[2]]+=1
    print("All on/off partitions; examined after exact pruning",comb(36,10),examined)
    print("Equal to four unrounded C medians",exact_C,"extra ties",dict(endpoints))
    print("Class A B intersection A_EP26_on B_EP26_on")
    for policy,(A,B) in good.items():
        print(policy,len(A),len(B),len(A&B),sum(26 not in s for s in A),sum(26 not in s for s in B))
    A,B=good["strict2"]
    print("Strict B required off",ids(set.intersection(*[set(s) for s in B])))
    print("Closest B to inventory: changed labels, count",
          *min(Counter(len(set(s)^geo) for s in B).items()))
    print("Closest joint strict solution",ids(min(A&B,key=lambda s:(len(set(s)^geo),s))))
    check(examined==comb(19,10) and tuple(sorted(G)) in A&B,"count / G")
    return good

def spatial(raw,annual,geo):
    # Entire independent list of 1001 choices, including those pruned above.
    S={m:(set(),set()) for m in POLICIES}
    results={}
    for s in combinations(sorted(geo),10):
        a=four(raw,s)
        b=four(annual,s,median_high)
        results[s]=(a,b)
        for mode,(A,B) in S.items():
            if hit(a,mode): A.add(s)
            if hit(b,mode): B.add(s)
    check(len(results)==1001,"geographic enumeration")
    return S,results

def spatial_summary(raw,annual,geo,all_sets):
    S,vals=spatial(raw,annual,geo)
    print("All inventory-inside on (1001 partitions): A B joint")
    for mode,(A,B) in S.items():
        print(mode,len(A),len(B),len(A&B))
        check((A,B)==tuple({s for s in cohort if set(s)<=geo} for cohort in all_sets[mode]),
              "spatial counts differ between unpruned and pruned passes")
    A2,B2=S["strict2"]
    A1,B1=S["strict1"]
    print("Outer sites added to surface | strict A | one-decimal A,B | A and B off-V")
    for s in sorted(A1|B1,key=lambda q:sorted(geo-set(q))):
        a,b=vals[s]
        print(ids(geo-set(s)),"|",int(s in A2),"|",int(s in A1),int(s in B1),"|",fmt([a[2],b[2]]))
    print("Intersection of strict-A and broad-joint rosters",
          [ids(geo-set(s)) for s in sorted(A2&A1&B1)])
    check(A2&A1&B1=={tuple(sorted(W))} and not B2,"W / strict")
    return S,vals

def roster_rows(geo,S,vals):
    """Survivors of at least one rule, in order of the added exterior IDs."""
    header=["exterior_added_to_surface","off","A_two","B_two","A_one","B_one"]
    header += [m+q for m in ("raw_mm","rate_mm_yr")
               for q in ("_V_on","_H_on","_V_off","_H_off")]
    yield header
    A2,B2=S["strict2"]
    A1,B1=S["strict1"]
    for s in sorted(A1|B1,key=lambda q:sorted(geo-set(q))):
        a,b=vals[s]
        yield [ids(geo-set(s)),ids(s)]+[str(int(s in t)) for t in (A2,B2,A1,B1)]+[
            f"{v:.6f}" for v in (*a,*b)]

def verify_spatial_order(raw,geo,need,ss):
    """Independent rank-only check: 22 inside plus three forced outside.
    Only the fourth added exterior ID can vary. Decimal.sqrt for the horizontal
    separation and explicit ranks to check both raw and annual comparisons.
    """
    forced=geo & need
    check(forced=={1,3,11},"rank-based additions")
    answers={p:[set(),set()] for p in POLICIES}
    for extra in geo-forced:
        off=geo-forced-{extra}
        for annual in (False,True):
            values=[]
            for group in (IDS-off,off):
                for j in (0,1):
                    vec=[]
                    for i in group:
                        v=D(raw[i][0]) if j==0 else D(round(raw[i][1]**2)).sqrt()
                        if annual:
                            v*=D("365.25")/D(377 if i==1 else 378)
                        vec.append(v)
                    vec.sort()
                    n=len(vec)//2
                    values.append(vec[n] if annual else (vec[n-1]+vec[n])/2)
            for mode in answers:
                passes=[]
                for pos,(value,tgt) in enumerate(zip(values,TARGET)):
                    if mode=="even2":
                        passes.append(value.quantize(D("1E1"),rounding=ROUND_HALF_EVEN)==tgt)
                    else:
                        passes.append(abs(value-tgt)<(50 if mode=="strict1" and pos==2 else 5))
                if all(passes):
                    answers[mode][int(annual)].add(tuple(sorted(off)))
    for m in answers:
        check(tuple(answers[m])==ss[m],"independent decimal rank pass")
    print("Forced external sites on:",ids(forced),"; 11 fourth choices. Decimal check passed.")


def perturb(raw,geo,coords):
    z23,z24=coords[34][2],coords[34][5]
    l=D(z23)-D("0.4")
    u=D(z24)+D("0.4")
    check(round(l)==z23 and round(u)==z24 and u-l==D("304.8"),"round-trip height")
    print("EP34 hypothetical mm heights",l,u,"changed V",u-l)
    altered=raw.copy()
    altered[34]=(float(u-l),raw[34][1])
    print("EP34 latent W raw",fmt(four(altered,W)))
    for y in (365,365.25):
        print("Year, V ceiling without EP26, extra mm needed, hours for 304 to reach 295",
              y,fmt([304*y/377,295*377/y-304,(377-304*y/295)*24]))
        for tag,obs,rate in [
                ("unchanged",raw,rates(raw,y,{34})),
                ("latent",altered,rates(altered,y,{34})),
                ("shorter",raw,rates(raw,y,{34},{34:376.25}))]:
            ss,_=spatial(obs,rate,geo)
            a,b=ss["strict2"]
            print(y,tag,"W annual upper",fmt(four(rate,W,median_high)),
                  "strict A B joint",len(a),len(b),len(a&b))
            if tag=="latent":
                check(a&b=={tuple(sorted(W))},"latent witness")
        check(sorted(raw[i][0] for i in geo)[-5]==304,"outside fifth highest")

def main(sources=None):
    coords,outline=load(sources)
    geo,ds,area,ring=geometry(coords,outline)
    controls()
    print("Area km2",f"{area:.10f}","inside/outside",36-len(geo),len(geo))
    print("Geometrically outside",ids(geo))
    for i in (13,26,29,34):
        print("Site, signed d23 d24 (m), zero-based edge",i,
              fmt([x for x,k in ds[i]]),ds[i][0][1],ds[i][1][1])
    print("EP26 near edge endpoints (m)",fmt([v for p in ring[100:102] for v in p]))
    raw=components(coords)
    annual=rates(raw)
    print("Order: on V H, off V H. mm raw or mm/year for rates.")
    for name,group in (("C",C),("G",G),("W",W),("inventory 22/14",geo)):
        print(name, "off",ids(group))
        for tag,obs,fn in (("raw midpoint",raw,median),("annual midpoint",annual,median),
                           ("annual upper",annual,median_high)):
            print(tag,fmt(four(obs,group,fn)))
    print("W upper at Y=365",fmt(four(rates(raw,365),W,median_high)))
    print("W date test: change EP36 to 377",fmt(four(rates(raw,365.25,{1,36}),W,median_high)))
    slow=sorted(IDS,key=lambda i:raw[i][1])[:10]
    print("Ten slowest off raw",fmt(four(raw,slow)))
    check(not hit(four(raw,slow),"strict1"),"slowest control")
    need=required(raw)
    dates(raw)
    all_sets=sample_counts(raw,annual,need,geo)
    S,vals=spatial_summary(raw,annual,geo,all_sets)
    verify_spatial_order(raw,geo,need,S)
    with Path(__file__).with_name("rosters.csv").open(encoding="utf8",newline="") as f:
        check(list(csv.reader(f))==list(roster_rows(geo,S,vals)),"stored 11 rows")
    perturb(raw,geo,coords)
    print("Checks passed.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",nargs=2,metavar=("CSV","ZIP"),help="compare packaged extracts with both public originals")
    main(parser.parse_args().source)
