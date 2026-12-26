"""Independent polygon and 1 m DoD check for Stammler et al. (2026).

Stammler et al., doi:10.1594/PANGAEA.988303, CC BY 4.0.
Inventory credited to IANIGLA-CONICET (2018).
Independent of replicate.py. Use unoptimized Python for the input checks.
Only NumPy and Pillow (libtiff) are required.
"""
import os
if not __debug__:
    raise SystemExit("Please run without -O so all data-integrity checks are enabled.")
for env in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[env] = "1"
import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from struct import unpack_from, iter_unpack
from zipfile import ZipFile
import numpy as np
from PIL import Image

A = 6378137.0
F = 1.0 / 298.257223563
E2 = F * (2 - F)
K = 0.9996
OBJECT = 60
ZIP = "IANIGLA_Inventory_OBJECTID_final.zip"
GNSS = "DGNSS_All.csv"
ORDER = ("22T_19", "23T_22T", "24T_23T", "25T_24T", "25T_19", "25B_19")
DATES = {"19":"2019-03-17", "22T":"2022-02-14", "23T":"2023-02-13",
         "24T":"2024-02-12", "25T":"2025-03-02", "25B":"2025-03-03"}  # Table 1
DAYS = [(date.fromisoformat(DATES[b]) - date.fromisoformat(DATES[a])).days
        for b,a in (q.split("_") for q in ORDER)]

def digest(path):
    h = sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda:stream.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()

def inventory(path):
    """Join *physical* record positions, before using OBJECTID_1. No SHX."""
    with ZipFile(path) as z:
        members = {Path(f).suffix.lower():f for f in z.namelist() if not f.endswith("/")}
        prj = z.read(members[".prj"]).decode("ascii")
        assert prj.startswith("GEOGCS") and "WGS_1984" in prj
        assert "6378137.0,298.257223563" in prj and 'UNIT["Degree"' in prj
        encoding = z.read(members[".cpg"]).decode("ascii")
        b = z.read(members[".dbf"])
        shp = z.read(members[".shp"])
    n,head,stride = unpack_from("<IHH", b, 4)
    assert b[head-1] == 13 and (head-33)%32 == 0
    fields = [(b[j:j+11].split(b"\0")[0].decode("ascii"),chr(b[j+11]),b[j+16],b[j+17])
              for j in range(32,head-1,32)]
    assert sum(w for _,_,w,_ in fields) + 1 == stride
    assert unpack_from(">i",shp)[0]==9994 and unpack_from(">i",shp,24)[0]*2==len(shp)
    assert unpack_from("<ii",shp,28)==(1000,5)
    features_by_id = {}
    pos = 100
    for rec in range(1,n+1):
        j = head + (rec-1)*stride
        assert b[j:j+1]==b" "  # no deleted rows here
        row = {}
        j += 1
        for name,typ,w,_ in fields:
            item = b[j:j+w].decode(encoding).strip()
            row[name] = float(item) if typ in ("F","N") else item
            j += w
        oid = int(row["OBJECTID_1"])
        assert row["OBJECTID_1"] == oid and oid not in features_by_id
        number,words = unpack_from(">ii",shp,pos)
        block = shp[pos+8:pos+8+2*words]
        assert number==rec
        typ,x0,y0,x1,y1,nparts,npts = unpack_from("<i4dii",block)
        assert typ==5 and len(block)==44+4*nparts+16*npts
        parts = unpack_from("<%di" % nparts,block,44)+(npts,)
        assert parts[0]==0 and all(a<b for a,b in zip(parts,parts[1:]))
        pts = list(iter_unpack("<dd",block[44+4*nparts:]))
        rings = [pts[a:b] for a,b in zip(parts,parts[1:])]
        assert all(r[0]==r[-1] and len(r)>=4 for r in rings)
        box = (x0,y0,x1,y1)
        assert bounds(pts)==box
        features_by_id[oid] = dict(rec=rec,offset=pos,dbf_offset=head+(rec-1)*stride,
                                   row=row,box=box,rings=rings)
        pos += 8+2*words
    assert pos==len(shp) and set(features_by_id)==set(range(1,n+1))
    return features_by_id,dict(prj=prj,fields=fields,n=n,shx=".shx" in members,
                               id_equals_position=all(q["rec"]==i for i,q in features_by_id.items()),
                               types=dict(Counter(q["row"]["Type"] for q in features_by_id.values())))

def bounds(ring):
    x,y = zip(*ring)
    return (min(x), min(y), max(x), max(y))

def utm(lon,lat):
    """WGS84, UTM zone 19S. Krueger forward expansion through n**6."""
    n = F/(2-F)
    a = A/(1+n)*(1+n*n/4+n**4/64+n**6/256)
    alpha = (n/2-2*n**2/3+5*n**3/16+41*n**4/180-127*n**5/288+7891*n**6/37800,
             13*n**2/48-3*n**3/5+557*n**4/1440+281*n**5/630-1983433*n**6/1935360,
             61*n**3/240-103*n**4/140+15061*n**5/26880+167603*n**6/181440,
             49561*n**4/161280-179*n**5/168+6601661*n**6/7257600,
             34729*n**5/80640-3418889*n**6/1995840, 212378941*n**6/319334400)
    p,l = math.radians(lat), math.radians(lon+69)
    e = math.sqrt(E2)
    t = math.sinh(math.asinh(math.tan(p))-e*math.atanh(e*math.sin(p)))
    xi = math.atan2(t,math.cos(l))
    eta = math.asinh(math.sin(l)/math.hypot(t,math.cos(l)))
    x,y = eta,xi
    for j,z in enumerate(alpha,1):
        x += z*math.cos(2*j*xi)*math.sinh(2*j*eta)
        y += z*math.sin(2*j*xi)*math.cosh(2*j*eta)
    return 500000+K*a*x, 10000000+K*a*y

def distance(point,r):
    x,y=point
    best=math.inf
    for (a,b),(c,d) in zip(r,r[1:]):
        dx,dy=c-a,d-b
        q=dx*dx+dy*dy
        t=max(0,min(1,((x-a)*dx+(y-b)*dy)/q)) if q else 0
        best=min(best,math.hypot(x-a-t*dx,y-b-t*dy))
    return best

def contains(x,y,r):
    return sum((b>y)!=(d>y) and (x<a+(y-b)*(c-a)/(d-b))
               for (a,b),(c,d) in zip(r,r[1:]))%2==1

def independent_edge_mask(r,shape):
    """Segment vs closed square: both axes and the line normal must overlap.

    The candidate rectangle enforces both axis tests. For the normal test
    the signed cross product at a cell centre has half-width (|dx|+|dy|)/2.
    """
    h,w=shape
    mask=np.zeros(shape,dtype=bool)
    for (x,y),(u,v) in zip(r,r[1:]):
        j0=max(0,math.ceil(min(x,u)-1))
        j1=min(w,math.floor(max(x,u))+1)
        i0=max(0,math.ceil(min(y,v)-1))
        i1=min(h,math.floor(max(y,v))+1)
        if i0>=i1 or j0>=j1:
            continue
        dx,dy=u-x,v-y
        col=np.arange(j0,j1)+.5-x
        row=np.arange(i0,i1)+.5-y
        mask[i0:i1,j0:j1] |= np.abs(dx*row[:,None]-dy*col[None,:])<=.5*(abs(dx)+abs(dy))
    return mask

def native_grid(ring,left,top):
    return [(x-left,top-y) for x,y in ring]

def centers(r,shape,offset=(0.5,0.5)):
    """Strict interior. Use even-odd scan then remove centres exactly on an edge."""
    h,w=shape
    dx,dy=offset
    hits=[[] for _ in range(h)]
    ties=[]
    for (a,b),(c,d) in zip(r,r[1:]):
        if b==d:
            if (b-dy)%1==0 and 0<=b-dy<h:
                ties.append((int(b-dy),math.ceil(min(a,c)-dx),math.floor(max(a,c)-dx)+1))
            continue
        if b>d:
            a,b,c,d=c,d,a,b
        for row in range(max(0,math.ceil(b-dy)),min(h,math.ceil(d-dy))):
            x=a+(row+dy-b)*(c-a)/(d-b)
            hits[row].append(x)
            if (x-dx)%1==0:
                ties.append((row,int(x-dx),int(x-dx)+1))
        if (d-dy)%1==0 and 0<=d-dy<h and (c-dx)%1==0:
            ties.append((int(d-dy),int(c-dx),int(c-dx)+1))
    mask=np.zeros(shape,dtype=bool)
    for row,x in enumerate(hits):
        x.sort()
        assert len(x)%2==0
        for a,b in zip(x[::2],x[1::2]):
            l=max(0,math.ceil(a-dx))
            u=min(w,math.ceil(b-dx))
            if u>l:
                mask[row,l:u]=True
    for row,l,u in ties:
        if u>0:
            mask[row,max(0,l):u]=False
    return mask

def read_raster(path):
    with Image.open(path) as im:
        tags=im.tag_v2
        assert im.mode=="F" and im.n_frames==1 and tags.get(274,1)==1
        g=tags[34735]
        keys={g[i]:g[i+3] for i in range(4,len(g),4) if g[i+1:i+3]==(0,1)}
        assert keys[3072]==32719 and keys[3076]==9001 and keys[1025]==1
        assert tags[33550]==(1.,1.,0.) and 34264 not in tags
        tie=tags[33922]
        assert tie[:3]==(0.,0.,0.) and len(tie)==6 and float(tags[42113])==0
        info=dict(name=path.name,sha256=digest(path),shape=[im.height,im.width],
                  origin=tie[3:5],epsg=keys[3072],pixel_is_area=True,nodata=0,
                  compression=tags[259],predictor=tags[317])
        z=np.asarray(im)
    assert z.dtype==np.float32 and np.isfinite(z).all()
    return info,z

def rasters(directory):
    files={}
    for path in directory.glob("*poly60*align_diff.tif"):
        m=re.fullmatch(r"(\d\d[TBR]?)_poly60_(\d\d[TBR]?)_poly60_nuth_.*_align_diff\.tif",path.name)
        if m:
            key="_".join(m.groups())
            assert key not in files
            files[key]=path
    return [files[key] for key in ORDER]

def order_bounds(fixed, possible):
    """Exact lower and upper medians using a cumulative integer histogram.
    Observations must lie on this archive's 1/2048 m lattice. Optional
    values are unrestricted, and may also be omitted.
    """
    v = fixed * 2048
    assert len(v) <= possible < 2*len(v) and np.all(v == np.rint(v))
    low = int(v.min())
    counts = np.bincount(v.astype(np.int64)-low).cumsum()
    u = possible - len(v)
    p, q = (possible-1)//2, possible//2
    ix = [p-u, q-u, p, q]
    ranks = np.searchsorted(counts, np.array(ix)+1) + low
    limits = [int(ranks[0]+ranks[1])/4096, int(ranks[2]+ranks[3])/4096]
    return dict(fixed=len(v), total=possible, free=u, indices0=ix, bounds=limits)


def summarize(z, mask):
    a = z[mask]
    v = a[a!=0]
    same = order_bounds(v, len(v))["bounds"]
    assert same[0] == same[1]
    return dict(n=len(v), zero=len(a)-len(v), median=same[0],
                mean=float(v.mean(dtype=float)), with_zero=float(np.median(a.astype(float))))


def tests():
    from itertools import product
    from statistics import median
    assert utm(-69.,0.) == (500000.,10000000.)
    tri = [(1,1),(4,1),(1,4),(1,1)]
    c = centers(tri,(6,6))
    t = c | independent_edge_mask(tri,(6,6))
    for row,col in product(range(6),repeat=2):
        assert c[row,col] == (row>=1 and col>=1 and row+col<4)
        assert t[row,col] == (row<=4 and col<=4 and row+col<=5)
    # Known interior/edge cells; the only difference is the mask convention.
    assert c.sum()==3 and t.sum()==19
    base = [1.,3.,8.,11.,15.]
    for n in (1,2):
        actual = [median(base+[j for j in p if j is not None])
                  for p in product([None,-100.,0.,7.,100.], repeat=n)]
        assert order_bounds(np.array(base),len(base)+n)["bounds"] == [min(actual),max(actual)]
    assert DAYS[:4] == [1065,364,364,384] and sum(DAYS[:4])==2177
    z = np.array([-9.,-7.,0.,-1.,0.,-3.])
    check = summarize(z,np.ones_like(z,dtype=bool))
    assert check["median"] == -5 and check["with_zero"] == -2
    v = np.array([-3.,-2.,-1.,1.,2.,3.])
    assert select(v,365,"2")["raw_median"] == -3
    assert select(v,365,"2","two_sided")["raw_median"] == 0
    assert select(v,730,"1")["count"] == 1


def location(fs, csv_file):
    """Use only ANF 2022 horizontal positions as a locator, never as ice heights."""
    with csv_file.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        assert next(rows)[:4] == ["Name_New","X22","Y22","Z22"]
        pts = [(float(r[1]),float(r[2])) for r in rows if r[0].startswith("ANF")
               and r[1:4] != ["99999"]*3]
    ice = {i:[[utm(*point) for point in ring] for ring in rec["rings"]]
           for i,rec in fs.items() if rec["row"]["Type"]=="Glacier"}
    close = Counter(min((min(distance(p,r) for r in rings),oid)
                        for oid,rings in ice.items())[1] for p in pts)
    assert len(pts)==21 and len(ice[OBJECT])==1
    ring = ice[OBJECT][0]
    return dict(glaciers=len(ice), stations=len(pts), nearest_outline=dict(close),
                inside=sum(contains(x,y,ring) for x,y in pts),
                area_candidates=[i for i in ice if abs(fs[i]["row"]["Area_km2"]-1.09)<.05])


def files(tab, paths):
    lines = tab.read_text(encoding="utf-8-sig").splitlines()
    header = next(i for i,s in enumerate(lines) if s.startswith("Event\t"))
    rows = list(csv.DictReader(lines[header:],delimiter="\t"))
    names = [r["Binary"] for r in rows]
    assert all(names)
    keys = [names.index(path.name) for path in paths]
    return dict(data_points=int(next(s.split()[1] for s in lines[:header] if s.startswith("Size:"))),
                header_line=header+1, rows=len(rows), unique_names=len(set(names)),
                extensions=dict(Counter(Path(s).suffix for s in names)),
                lines=[header+2+i for i in keys],
                zip_line=header+2+names.index(ZIP),
                gnss_line=header+2+names.index(GNSS),
                comments=sorted(set(rows[i]["Comment"] for i in keys)))


def select(z, days, limit, mode="decline", year=365):
    """Post hoc stress test. Limit is a rational number in m/year.
    Compare integers, with z on the verified 1/2048 grid. Keep physical
    values for the median, not the thresholded binary indicator.
    """
    from fractions import Fraction
    tol = Fraction(limit)
    indices = (z*2048).astype(np.int64)
    assert np.all(indices == z*2048)
    value = indices*year*tol.denominator
    bound = days*2048*tol.numerator
    if mode=="decline":
        use = value < -bound
    elif mode=="two_sided":
        use = np.abs(value)>bound
    else:
        raise ValueError(mode)
    raw = float(np.median(z[use].astype(float)))
    return dict(limit=str(limit),count=int(use.sum()),removed=int((~use).sum()),
                raw_median=raw,rate=raw*year/days)


def check(path, ring, days, limit):
    meta, z = read_raster(path)
    xy = native_grid(ring,*meta["origin"])
    c = centers(xy,z.shape)
    edge = independent_edge_mask(xy,z.shape)
    t = c | edge
    f = c & ~edge & (z!=0)
    # Reversing raster axes must leave every cell decision unchanged.
    rev = [(y,x) for x,y in xy]
    assert np.array_equal(c,centers(rev,z.shape[::-1]).T)
    assert np.array_equal(edge,independent_edge_mask(rev,z.shape[::-1]).T)
    fixed = z[f]
    b = order_bounds(fixed,int(t.sum()))
    r = dict(file=path.name,sha256=meta["sha256"],days=days,center=summarize(z,c),
             touched=summarize(z,t),envelope=b)
    if limit is not None:
        obs = z[c & (z!=0)]
        r["decline_only"] = select(obs,days,limit)
    if days==384:
        r["alternatives"] = dict(
            all_negative=select(obs,days,"0"),
            symmetric=select(obs,days,limit,"two_sided"),
            touched_decline=select(z[t & (z!=0)],days,limit),
            decline_lower=select(obs,days,"0.035"), decline_upper=select(obs,days,"0.045"))
        # Half-step closest to zero for the printed -2.4. Treat equality
        # generously. Count how many core pixels still fall short of this rank.
        gap = {}
        for y in (365,365.25,366,None):
            cut = -2.35 * (days/y if y else 1)
            from fractions import Fraction
            cutoff = math.floor(Fraction(-47*2048,20)*(Fraction(days)/Fraction(y) if y else 1))
            have = int(np.count_nonzero(fixed*2048 <= cutoff))
            gap[str(y) if y else "stored_as_rate"] = dict(cut=cut, lattice_cut=cutoff, in_core=have,
                shortfall=(b["total"]+1)//2-b["free"]-have)
        r["thresholds"] = gap
    return r


def compare(independent, primary):
    """No target totals are used to generate the masks or the ranks."""
    for interval, rec in zip(ORDER,independent):
        key = "_".join(reversed(interval.split("_")))
        ref = primary["native"][key]
        sen = ref["sensitivity"]
        assert rec["file"]==primary["filenames"][key] and rec["sha256"]==ref["grid"]["sha256"]
        assert rec["days"]==ref["days"]
        assert rec["center"]["n"]==ref["n"] and rec["center"]["zero"]==ref["zeros"]
        assert rec["center"]["median"]==ref["median"]
        assert abs(rec["center"]["mean"]-ref["mean"])<1e-12
        assert rec["touched"]["n"]==sen["outer_valid"]
        assert rec["touched"]["zero"]==sen["outer_cells"]-sen["outer_valid"]
        assert rec["touched"]["median"]==sen["all_touched_median"]
        assert abs(rec["touched"]["mean"]-sen["all_touched_mean"])<1e-12
        assert rec["envelope"]["fixed"]==sen["inner_valid"]
        assert rec["envelope"]["bounds"]==sen["edge_and_fill_unknown"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,required=True,help="directory with six TIFFs")
    parser.add_argument("--support",type=Path,required=True,help="directory with inventory ZIP and DGNSS_All.csv")
    parser.add_argument("--manifest",type=Path,required=True,help="PANGAEA textfile with header")
    parser.add_argument("--results",type=Path,help="optional replicate.py results for comparison at end")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    assert args.out.suffix==".json" and (not args.results or args.results.resolve()!=args.out.resolve())
    tests()
    paths = rasters(args.data)
    support = [args.support/ZIP,args.support/GNSS,args.manifest]
    digests = [digest(f) for f in support]
    assert digests == [
        "bfb3776c6f56a7b6bf39713d58031d59b21833966679720f7297bbf0218a127b",
        "4a962133098abac45bc3b98b2e9f2eba8562fb1f4d2a2d510b8b008e2fd8bc9b",
        "75be80644bbb5e91ac2180ed92c1f9f27016f73b73055038b071dadd2b846f13"]
    names = files(args.manifest,paths)
    fs, meta = inventory(support[0])
    loc = location(fs,support[1])
    print("Inventory",meta["types"],loc)
    print("Manifest data points",names["data_points"],"rows",names["rows"],"unique",names["unique_names"])
    r = [utm(*pt) for pt in fs[OBJECT]["rings"][0]]
    # The first four thresholds are the printed magnitudes in Table 6.
    limits = ["0.02","0.02","0.01","0.04",None,None]
    records = [check(path,r,d,l) for path,d,l in zip(paths,DAYS,limits)]
    out = dict(input_hashes=digests, manifest=names,location=loc,rasters=records)
    out["decline_only_total_m"] = math.fsum(rec["decline_only"]["raw_median"] for rec in records[:4])
    print("Post hoc decline-only sum",out["decline_only_total_m"])
    for rule in ("center","touched"):
        v = [a[rule]["median"] for a in records[:4]]
        out[rule] = dict(sum_m=math.fsum(v),rate365=[u*365/d for u,d in zip(v,DAYS)],
                         rate36525=[u*365.25/d for u,d in zip(v,DAYS)])
        print(rule,out[rule])
    print("Last interval envelope",records[3]["envelope"])
    print("Shortfall to the least negative rounding threshold",records[3]["thresholds"])
    if args.results:
        compare(records,json.loads(args.results.read_text(encoding="utf8")))
        print("Independent counts, medians, means and rank bounds agree on all six rasters.")
    args.out.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__ == "__main__":
    main()
