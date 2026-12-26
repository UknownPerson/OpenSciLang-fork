# Adapted from the companion spatial computation (GPT-6.3 Astra, Codex). Added --speed-dir for offline input.
"""Independent, standard-library-only check for this specific dataset. No network.
Usage: python audit_stdlib.py IANIGLA_Inventory_OBJECTID_final.zip
Read TIFFs in speed/ beside this script. Compare rank.csv if present.
Restricted TIFF layout: little-endian stripped LZW float32, one band, no predictor.
"""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
import csv
from hashlib import sha256
from math import sin, cos, tan, sqrt, pi, floor, isfinite
from pathlib import Path
from struct import unpack_from, iter_unpack
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
# Manually keyed from Table S2. Use an explicit list rather than inferred file numbers.
IDS = (1,2,3,4,5,6,7,8,9,11,12,13,14,15,16,17,18,19,20,21,22,23,24,
       25,26,27,30,35,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,55,56,57)

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def lzw(block, expected):
    """TIFF LZW codes, high bit first, early change at 511, 1023 and 2047."""
    out = bytearray()
    word = bits = 0
    width = 9
    table = []
    prev = b""
    for octet in block:
        word = (word<<8) | octet
        bits += 8
        if bits < width:
            continue
        bits -= width
        code = word >> bits
        word &= (1<<bits)-1
        if code == 256:
            table = [bytes([j]) for j in range(256)] + [b"",b""]
            prev, width = b"", 9
            continue
        if code == 257:
            check(len(out)==expected, "strip length")
            return out
        check(code < len(table) or (code==len(table) and prev), "dictionary")
        chunk = table[code] if code<len(table) else prev+prev[:1]
        out += chunk
        check(len(out) <= expected, "unexpected extent")
        if prev:
            table.append(prev + chunk[:1])
            if len(table)==(1<<width)-1 and width<12:
                width+=1
        prev = chunk
    raise ValueError("Missing LZW end code")

def tiff(path):
    src = path.read_bytes()
    check(src[:4]==b"II*\x00", "TIFF signature")
    start = unpack_from("<I",src,4)[0]
    n = unpack_from("<H",src,start)[0]
    d = {}
    for j in range(n):
        p = start+2+12*j
        key,kind,count,pointer = unpack_from("<HHII",src,p)
        if kind not in (2,3,4,12):
            continue
        width,form = {2:(1,"s"),3:(2,"H"),4:(4,"I"),12:(8,"d")}[kind]
        data = p+8 if width*count<=4 else pointer
        d[key]=unpack_from(f"<{count}{form}",src,data)
    check(all(d[k]==(v,) for k,v in [(258,32),(259,5),(277,1),(317,1),(339,3)]),"TIFF layout")
    check(d[42113][0].strip(b"\0").lower()==b"nan" and
          path.stem.removesuffix("_clipped").encode() in d[42112][0], "no-data or label")
    check(d[33550][:2]==(5,5) and d[33922][:3]==(0,0,0) and 32719 in d[34735], "georeference")
    width,height,rows = d[256][0],d[257][0],d[278][0]
    check(0 < width*height <= 100000 and len(d[273])==len(d[279])==(height+rows-1)//rows,"extent")
    buf=bytearray()
    for s,(off,size) in enumerate(zip(d[273],d[279])):
        buf += lzw(src[off:off+size],4*width*min(rows,height-s*rows))
    return (width,height,*d[33922][3:5],list(v for v, in iter_unpack("<f",buf)),
            sha256(src).hexdigest())

def xy(lon,lat):
    """Independent near-meridian transverse Mercator expansion, with
    meridional distance from Simpson integration of the radius of curvature.
    Used only in the inventory's <1 degree longitude band from 69 W.
    """
    check(abs(lon+69)<1 and -31<lat<-30,"local extent")
    f=1/298.257223563
    e2=f*(2-f)
    a=6378137.
    phi=lat*pi/180
    h=phi/128
    m=a*(1-e2)*h/3*sum((1 if j in (0,128) else 2 if j%2==0 else 4)/
                         (1-e2*sin(j*h)**2)**1.5 for j in range(129))
    N=a/sqrt(1-e2*sin(phi)**2)
    t=tan(phi)**2
    ep=e2/(1-e2)
    c=ep*cos(phi)**2
    u=(lon+69)*pi/180*cos(phi)
    east=N*(u+(1-t+c)*u**3/6+(5-18*t+t*t+72*c-58*ep)*u**5/120)
    north=m+N*tan(phi)*(u*u/2+(5-t+9*c+4*c*c)*u**4/24+
                           (61-58*t+t*t+600*c-330*ep)*u**6/720)
    return 500000+0.9996*east, 10000000+0.9996*north

def inventory(path):
    name="IANIGLA_Inventory_OBJECTID_final"
    with ZipFile(path) as z:
        s=z.read(name+"/"+name+".shp")
        d=z.read(name+"/"+name+".dbf")
    check(unpack_from("<IHH",d,4)==(81,161,89) and d[128:138]==b"OBJECTID_1", "DBF schema")
    pos = 100
    result={}
    for j in range(81):
        db = d[161+j*89:161+(j+1)*89]
        gid = int(float(db[-13:]))
        size=unpack_from(">I",s,pos+4)[0]*2
        record = s[pos+8:pos+8+size]
        pos+=8+size
        if gid not in IDS:
            continue
        check(db[7:10]==b"RG_" and unpack_from("<I",record,36)==(1,),"type or parts")
        result[gid]=[xy(x,y) for x,y in iter_unpack("<dd",record[48:])]
    check(set(result)==set(IDS),"inventory")
    return result

def crosses(p, q, col, row):
    """Finite segment versus closed unit square using parameter intervals."""
    low,high=0.,1.
    for a,b,left in zip(p,q,(col,row)):
        if a==b:
            if not left<=a<=left+1:
                return False
        else:
            u=(left-a)/(b-a)
            v=(left+1-a)/(b-a)
            low,high=max(low,min(u,v)),min(high,max(u,v))
            if low>high:
                return False
    return True

def cells(ring,width,height):
    boundary=set()
    center=set()
    for p,q in zip(ring, ring[1:]):
        # Include both adjacent cells for a segment exactly on a grid line.
        for row in range(max(0,floor(min(p[1],q[1]))-1),min(height,floor(max(p[1],q[1]))+1)):
            for col in range(max(0,floor(min(p[0],q[0]))-1),min(width,floor(max(p[0],q[0]))+1)):
                if crosses(p,q,col,row):
                    boundary.add(row*width+col)
    for row in range(height):
        y=row+.5
        xs=sorted(x1+(y-y1)*(x2-x1)/(y2-y1)
                  for (x1,y1),(x2,y2) in zip(ring,ring[1:]) if (y1>y)!=(y2>y))
        for col in range(width):
            k=bisect_right(xs,col+.5)
            if k%2 or k!=bisect_left(xs,col+.5):
                center.add(row*width+col)
    return center,center|boundary

def summarize(vals, ids, width, which, gid):
    order=sorted((vals[k],k) for k in ids if isfinite(vals[k]))
    n=len(order)
    a,b=order[(n-1)//2],order[n//2]
    v=(a[0]+b[0])/2
    if gid in (9,11,15,40):
        print(gid,which,"n",n,"1-based ranks", (n+1)//2,n//2+1,
              "median",v,"witnesses (value,row0,col0)",[(q,*divmod(k,width)) for q,k in sorted({a,b})])
    return {which+"_n":n,which+"_zero":sum(q==0 for q,k in order),which+"_median":v}

def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("inventory",type=Path)
    ap.add_argument("--speed-dir", type=Path, default=ROOT/"speed", help="Read-only input directory for TIFF files")
    args = ap.parse_args()
    c,t = cells([(.2,.2),(1.2,.2),(1.2,1.8),(.2,1.8),(.2,.2)],2,2)
    check(c=={0,2} and t=={0,1,2,3}, "synthetic masks")
    outlines=inventory(args.inventory)
    results=[]
    pair={}
    for i in IDS:
        path=args.speed_dir/f"movement_rate_results_poly{i}_first_image_time_2023_clipped.tif"
        w,h,x0,y0,vals,digest=tiff(path)
        grid=[((x-x0)/5,(y0-y)/5) for x,y in outlines[i]]
        c,t=cells(grid,w,h)
        active={k for k,v in enumerate(vals) if isfinite(v)}
        rec={"id":i,"sha256":digest,"finite_xor_touch":len(active^t)}
        rec.update(summarize(vals,c,w,"center",i))
        rec.update(summarize(vals,t,w,"touched",i))
        results.append(rec)
        if i in (9,40):
            pair[i]=[vals[k] for k in t if isfinite(vals[k])]
    # All TIFF and spatial calculations occur before consulting rank.csv.
    with (ROOT/"audit.csv").open("w",newline="",encoding="utf-8") as fd:
        out=csv.DictWriter(fd,fieldnames=list(results[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(results)
    ceiling=max(pair[40])
    print("ID40 touched maximum",ceiling,"ID9 cells above it",sum(v>ceiling for v in pair[9]),"of",len(pair[9]))
    print("TIFFs",len(results),"sum finite XOR touched",sum(r["finite_xor_touch"] for r in results))
    for key in ("touched_median","center_median"):
        order=sorted(results,key=lambda r:-r[key])
        print(key,[(r["id"],r[key]) for r in order[:5]],"ID40 rank",1+sum(r[key]>results[IDS.index(40)][key] for r in order))
    if (ROOT/"rank.csv").exists():
        with (ROOT/"rank.csv").open(encoding="utf-8",newline="") as fd:
            main_table={int(r["id"]):r for r in csv.DictReader(fd)}
        for r in results:
            ref=main_table[r["id"]]
            for k,v in r.items():
                col = "finite_zero" if k=="touched_zero" else k
                check((ref[col]==v if k=="sha256" else float(ref[col])==v),(r["id"],k,v,ref[col]))
        print("Main table cross-check passed for all IDs, SHA256, counts, zeros and both medians.")

if __name__=="__main__":
    main()
