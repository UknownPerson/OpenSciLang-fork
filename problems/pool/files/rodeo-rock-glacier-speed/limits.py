"""Figure S5, printed pp. 5-6. Read dashed LoD traces in two representations.
Native RGB rows and the team's second, separately calibrated 170 dpi extraction.
Input: exact supplement, directory with two local pdftoppm PNGs. No network.
"""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import argparse
import csv
from pathlib import Path
from statistics import mean
import numpy as np
from PIL import Image
from sources import checked, stream

ROOT=Path(__file__).resolve().parent
# Row calibrations from printed pages 5-6, rendered with pdftoppm -r 170.
ZERO=[264,422,581,739,896.5,1056,1213.5,1371,261,419,576.5,735]
TWO=[154,317,472,630,787.5,947,1104.5,1262,152.5,310,468,626.5]
NAMES={4:"DosLenguas",5:"ElPaso",9:"ID9",40:"ID40"}


def rendered(im, x, half, row):
    z=ZERO[row]
    scale=(z-TWO[row])/2
    y=np.arange(round(z)-90,round(z)+5)
    v=im[y,x-half:x+half,:].min(axis=2).astype(float)
    # The dark continuous trace is the speed. Do not insert zero for a missing stroke.
    solid=np.clip(224-v.mean(axis=1),0,None)
    peak=solid.argmax()
    if solid[peak]<=105:
        return None,None
    solid[abs(np.arange(len(y))-peak)>2]=0
    speed=(z-np.average(y,weights=solid))/scale
    # The grey dashed line has brightness modulation along each horizontal slice.
    span=np.percentile(v,85,axis=1)-np.percentile(v,15,axis=1)
    score=np.where((v.min(axis=1)>142)&(v.max(axis=1)>218),np.maximum(span-16,0),0)
    m=score.argmax()
    if score[m]<7:
        return speed,None
    score[abs(np.arange(len(y))-m)>1]=0
    return speed,(z-np.average(y,weights=score))/scale


def native(image,r):
    x,y2,y0=[int(r[k]) for k in ("x","y2","y0")]
    hits=[]
    for y in range(y2+8,y0+2):
        ink=[image[(825*y+j)*3:(825*y+j)*3+3]==bytes((169,)*3) for j in range(x-11,x+12)]
        if 6<=sum(ink)<=17 and sum(a!=b for a,b in zip(ink,ink[1:]))>=4:
            hits.append(y)
    if len(hits)!=1:
        return None,None
    return hits[0],2*(y0-hits[0])/(y0-y2)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("supp",type=Path)
    p.add_argument("rendered_dir",type=Path)
    args=p.parse_args()
    supp=checked(args.supp,"supp")
    with (ROOT/"s5.csv").open(encoding="utf8",newline="") as f:
        panels=list(csv.DictReader(f))
    with (ROOT/"t7.csv").open(encoding="utf8",newline="") as f:
        table=list(csv.DictReader(f))
    ids=[int(r["id"]) for r in panels]
    if ids!=[1,2,3,4,5,6,7,8,9,*range(11,28),30,35,37,38,39,40,*range(41,53),55,56,57]:
        raise ValueError("Unexpected S5 layout")
    rows=[]
    for part,num in enumerate([79,83]):
        raw=stream(supp,num)
        with Image.open(args.rendered_dir/f"s-{part+6:02}.png") as png:
            im=np.asarray(png.convert("RGB"))
        if im.shape[:2]!=(1988,1406):
            raise ValueError(f"Expected 170 dpi image, got {im.shape}")
        for k,r in enumerate(panels):
            row,col=divmod(k,4)
            if int(row>=8)!=part:
                continue
            i=ids[k]
            dash,level=native(raw,r)
            for j,x in enumerate([238,311,348,385]):
                v,l=rendered(im,x+253*col,46 if j==0 else 14,row)
                dv=dl=None
                if i in NAMES:
                    dv=None if v is None else v-float(table[j][NAMES[i]+"_HCh"])
                    dl=None if l is None else l-float(table[j][NAMES[i]+"_LoD"])
                if j==2 or i in NAMES or (i==23 and j==1):
                    rows.append(dict(id=i,start=table[j]["period"][:4],page=part+5,
                         native_yL=dash if j==2 else None,native_L=level if j==2 else None,
                         render_V=v,render_L=l,dV_table7=dv,dL_table7=dl))
    with (ROOT/"limits.csv").open("w",encoding="utf8",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    for key in ("dV_table7","dL_table7"):
        e=[abs(r[key]) for r in rows if r[key] is not None]
        print(key,"n/MAE/max",len(e),mean(e),max(e))
    for key in ("native_L","render_L"):
        print(key,"missing in 2023-24",[r["id"] for r in rows if r["start"]=="2023" and r[key] is None])


if __name__=="__main__":
    main()
