"""Additional controls from the original 79 rows. Only data are read.
Usage: python -B pairs.py DGNSS_All.csv [original.json]
The optional comparison reads a version-pinned text as data; no code is loaded.
"""
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import hypot
from pathlib import Path
from statistics import median, median_high
import json
import re
import sys

CSV_SHA = "4a962133098abac45bc3b98b2e9f2eba8562fb1f4d2a2d510b8b008e2fd8bc9b"
OLD_SHA = "77b9cc7cb608d99c58cf74423eafbb37ad109ebda46cfcc5a7b6dc74e19bcebb"

def check(q,message):
    if not q:
        raise ValueError(message)

def read_rows(path):
    raw=Path(path).read_bytes()
    check(sha256(raw).hexdigest()==CSV_SHA,"CSV version")
    lines=list(csv.reader(raw.decode("utf-8-sig").splitlines()))[1:]
    obs={}
    for j,year in [(0,2022),(5,2023),(10,2024)]:
        for row in lines:
            key=(row[j],year)
            vals=[Decimal(v) for v in row[j+1:j+4]]
            if 99999 in vals:
                check(vals==[99999]*3,"partial sentinel")
                continue
            check(key not in obs and all(x*1000==int(x*1000) for x in vals),"precision or ID")
            obs[key]=[int(x*1000) for x in vals]
    pairs={}
    for (name,y),a in obs.items():
        if (name,y+1) in obs:
            x,b,z=(v-u for v,u in zip(obs[name,y+1],a))
            pairs[name,y]=(z,hypot(x,b))
    print("IDs / valid visits by year",len(lines),sorted(Counter(y for i,y in obs).items()))
    print("Paired visits",len(pairs),sorted(Counter(y for i,y in pairs).items()))
    check(len(pairs)==120 and len(lines)==79,"pair counts")
    return pairs

def compare(path,pairs):
    raw=Path(path).read_bytes()
    check(sha256(raw).hexdigest()==OLD_SHA,"old attachment version")
    lines=json.loads(raw)["draft"]["artifact"].splitlines()
    ref={}
    for lo,hi,y in [(239,245,2022),(248,254,2023),(257,268,2023),(271,277,2022),(280,286,2023)]:
        text="\n".join(lines[lo-1:hi])
        for name,v,h in re.findall(r"\('([A-Z0-9]+)', (-?[\d.]+), ([\d.]+)\)",text):
            check((name,y) not in ref,"duplicate data")
            ref[name,y]=(float(v),float(h))
    check(set(pairs)==set(ref),"different station years")
    diffs=[max(abs(ref[k][j]-v[j]/1000) for k,v in pairs.items()) for j in (0,1)]
    print("Comparison V,H max absolute discrepancy (m)",*(f"{v:.10g}" for v in diffs))
    check(diffs[0]==0 and diffs[1]<.0000005,"displacement comparison")

def main(csv_file,old=None):
    pairs=read_rows(csv_file)
    if old is not None:
        compare(old,pairs)
    dates=[date(2022,3,8),date(2023,1,17),date(2024,2,26)]
    for a,b in zip(dates,dates[1:]):
        s=[q for (k,y),q in pairs.items() if k.startswith("ANF") and y==a.year]
        v,h=[median(x[j] for x in s) for j in (0,1)]
        d=(b-a).days
        print("ANF start / n / days / raw V,H mm / annual V,H mm per yr",a.year,len(s),d,
              *(f"{u:.6f}" for u in (v,h,v*365.25/d,h*365.25/d)))
    ep={int(k[2:]):q for (k,y),q in pairs.items() if k.startswith("EP") and y==2023}
    print("EP positive / zero / negative V / min mm",sum(x>0 for x,y in ep.values()),
          sum(x==0 for x,y in ep.values()),sum(x<0 for x,y in ep.values()),min(x for x,y in ep.values()))
    W=set(ep)-{10,13,18,19,27,30,32,33,34,35}
    print("W on H raw midpoint mm",round(median(ep[i][1] for i in W),6))
    for short in (1,11,36):
        # Same 26 surface stations and the same multiset of observation lengths.
        vals=[ep[i][1]*365.25/(377 if i==short else 378) for i in W]
        print("W one short interval: EP / annual midpoint / annual upper (mm per yr)",
              short,f"{median(vals):.6f}",f"{median_high(vals):.6f}")
    print("Controls passed.")

if __name__=="__main__":
    main(*sys.argv[1:])
