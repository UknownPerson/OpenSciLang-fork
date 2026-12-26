"""Stammler et al., The Cryosphere (2026), doi:10.5194/tc-20-2257-2026.
Data: Stammler et al., PANGAEA.988303 (CC BY 4.0), IANIGLA-CONICET 2018.
Independent extraction of 1 m Pléiades elevation differences, polygon 60.
No network, no pyproj/GDAL or imagecodecs required. See inputs.tsv and methods.md for inputs.
"""
from __future__ import annotations
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
            "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import struct
import sys
import zipfile

import numpy as np
import PIL
from PIL import Image
import shapely
from shapely.geometry import Polygon
import tifffile

NAMES = {
    "19_22T": "22T_poly60_19_poly60_nuth_x-0.19_y 0.37_z 1.43_align_diff.tif",
    "22T_23T": "23T_poly60_22T_poly60_nuth_x-0.16_y-0.28_z 0.48_align_diff.tif",
    "23T_24T": "24T_poly60_23T_poly60_nuth_x 0.34_y-0.61_z-0.69_align_diff.tif",
    "24T_25T": "25T_poly60_24T_poly60_nuth_x-0.11_y 0.33_z-0.02_align_diff.tif",
    "19_25T": "25T_poly60_19_poly60_nuth_x-0.18_y-0.14_z 1.19_align_diff.tif",
    "19_25B": "25B_poly60_19_poly60_nuth_x-0.47_y 0.48_z-0.08_align_diff.tif",
}
PERIODS = tuple(NAMES)[:4]
DATES = dict(zip(("19","22T","23T","24T","25T","25B"),
                 ("2019-03-17","2022-02-14","2023-02-13","2024-02-12",
                  "2025-03-02","2025-03-03")))
DAYS = {k: (date.fromisoformat(DATES[b])-date.fromisoformat(DATES[a])).days
        for k in NAMES for a,b in [k.split("_")]}
NOMINAL = dict(zip(NAMES, (3,1,1,1,6,6)))


DIGESTS = {
    "inventory": "bfb3776c6f56a7b6bf39713d58031d59b21833966679720f7297bbf0218a127b",
    "19_22T": "d52e19d03e18efab8cb7d8a28128c898c94d29b1201b2ddf297417f1f15006e1",
    "22T_23T": "5fdf4a5213893e60d7490d75d698ea9b9376a9dc45c8096cfbafa86ed21e0d49",
    "23T_24T": "08a9b409df1a155683c036e5355db4def614aef9ce7252793843818e8563a099",
    "24T_25T": "0960911a4db6adbdb8e3969458aad63204fb67e05772dd804f8bf4b9ef750f38",
    "19_25T": "eb62412dabe443740ffc69b73937179d83d3a4eb8799481bac07b7dff4dd8ea9",
    "19_25B": "3b461775a084637b43a4b158e63294aaafa163af1b91eb74463211da9255b6eb"
}


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024**2), b""):
            h.update(b)
    return h.hexdigest()


def utm19s(ll):
    """WGS84 lon/lat to UTM south, central meridian -69 deg, Krüger O(n^4)."""
    lon, lat = np.deg2rad(np.asarray(ll).T)
    dl = lon - np.deg2rad(-69.)
    a, f = 6378137., 1/298.257223563
    e, n = np.sqrt(f*(2-f)), f/(2-f)
    radius = a/(1+n)*(1+n**2/4+n**4/64)
    alpha = (n/2-2*n**2/3+5*n**3/16+41*n**4/180,
             13*n**2/48-3*n**3/5+557*n**4/1440,
             61*n**3/240-103*n**4/140, 49561*n**4/161280)
    t = np.sinh(np.arcsinh(np.tan(lat))-e*np.arctanh(e*np.sin(lat)))
    xi = np.arctan2(t, np.cos(dl))
    eta = np.arcsinh(np.sin(dl)/np.hypot(t, np.cos(dl)))
    u, v = xi.copy(), eta.copy()
    for j, c in enumerate(alpha, start=1):
        u += c*np.sin(2*j*xi)*np.cosh(2*j*eta)
        v += c*np.cos(2*j*xi)*np.sinh(2*j*eta)
    return np.column_stack((500000+0.9996*radius*v, 10000000+0.9996*radius*u))


def utm_local_check(ll):
    """Independent longitude expansion through A^5 and A^6 near -69 deg.
    Meridian distance from numerical integration of the ellipsoid curvature.
    """
    lon,lat = np.deg2rad(ll.T)
    a, f = 6378137.,1/298.257223563
    e2 = 2*f-f*f
    ep2 = e2/(1-e2)
    u,w = np.polynomial.legendre.leggauss(10)
    phi = lat[:,None]*(1+u)/2
    meridian = a*(1-e2)*lat/2*np.sum(w/(1-e2*np.sin(phi)**2)**1.5,axis=1)
    r = a/np.sqrt(1-e2*np.sin(lat)**2)
    t,c = np.tan(lat)**2,ep2*np.cos(lat)**2
    al = (lon+np.deg2rad(69.))*np.cos(lat)
    x = r*(al+(1-t+c)*al**3/6+(5-18*t+t*t+72*c-58*ep2)*al**5/120)
    y = meridian+r*np.tan(lat)*(al**2/2+(5-t+9*c+4*c*c)*al**4/24+
                                 (61-58*t+t*t+600*c-330*ep2)*al**6/720)
    return np.column_stack((500000+.9996*x,10000000+.9996*y))


def inventory(path):
    """Decode one matched DBF+SHP record from this specific archive without SHX."""
    with zipfile.ZipFile(path) as z:
        def member(ext):
            name, = [s for s in z.namelist() if s.lower().endswith("."+ext)]
            check(z.getinfo(name).file_size < 2_000_000, "unexpected member size")
            return z.read(name)
        dbf, shp, prj = member("dbf"), member("shp"), member("prj")
    check(b'WGS_1984' in prj and b'6378137.0' in prj and b'298.257223563' in prj,
          "expecting geographic WGS84")
    nr, header, stride = struct.unpack_from("<IHH", dbf, 4)
    fields = [(dbf[i:i+11].split(b"\0")[0].decode(), dbf[i+16])
              for i in range(32, header-1, 32)]
    check(1+sum(s for _,s in fields)==stride, "DBF field sizes")
    found = []
    for rec in range(nr):
        j = header + rec*stride
        if dbf[j] == ord("*"):
            continue
        j += 1
        attrs = {}
        for key, size in fields:
            attrs[key] = dbf[j:j+size].decode("latin1").strip()
            j += size
        if round(float(attrs["Area_km2"]),5) == 1.09577:
            found.append((rec+1, attrs))
    (rec, attrs), = found
    check(float(attrs["OBJECTID_1"]) == 60 and attrs["Type"] == "Glacier", "ID/type")
    j = 100
    for i in range(1, rec+1):
        num, words = struct.unpack_from(">ii", shp, j)
        check(i==num, "unaligned DBF/SHP")
        content = shp[j+8:j+8+2*words]
        j += 8+2*words
    stype, xmin,ymin,xmax,ymax,nparts,npts = struct.unpack_from("<i4dii",content)
    check(stype==5 and nparts==1 and struct.unpack_from("<i",content,44)[0]==0,
          "expecting a single polygon ring")
    ll = np.frombuffer(content, "<f8", count=2*npts, offset=48).reshape(npts,2)
    check(np.array_equal(ll[0],ll[-1]), "ring not closed")
    xy = utm19s(ll)
    delta = float(np.max(np.abs(xy-utm_local_check(ll))))
    check(delta<.0001, "UTM projections disagree by over 0.1 mm")
    poly = Polygon(xy)
    check(poly.is_valid and not poly.is_empty, "invalid outline")
    shapely.prepare(poly)
    return poly, dict(oid=60, records=nr, dbf_record=rec, type=attrs["Type"],
                      utm_max_abs_check_m=delta,area_km2=float(attrs["Area_km2"]), area_grid_m2=poly.area,
                      vertices_with_closure=npts, bbox_ll=[xmin,ymin,xmax,ymax],
                      bbox_utm=poly.bounds, sha256=sha256(path))


def image_grid(path):
    with tifffile.TiffFile(path) as tif:
        a = tif.pages[0]
        t = a.geotiff_tags
        check(int(t["ProjectedCSTypeGeoKey"])==32719 and
              int(t["GTRasterTypeGeoKey"])==1 and
              tuple(t["ModelPixelScale"][:2])==(1.,1.) and
              tuple(t["ModelTiepoint"][:3])==(0.,0.,0.), "unexpected GeoTIFF grid")
        check(a.dtype==np.dtype("float32") and len(a.shape)==2 and
              float(a.tags[42113].value)==0, "unexpected nodata/type")
        check(all(o+b <= path.stat().st_size for o,b in zip(a.dataoffsets,a.databytecounts)),
              "truncated TIFF")
        x0,y0 = t["ModelTiepoint"][3:5]
        nr,nc = a.shape
        return dict(x0=x0,y0=y0,nr=nr,nc=nc,epsg=32719,nodata=0,
                    bounds=[x0,y0-nr,x0+nc,y0], bytes=path.stat().st_size,sha256=sha256(path))


def read_window(path, grid, poly):
    xmin,ymin,xmax,ymax = poly.bounds
    x0,y0 = grid["x0"],grid["y0"]
    # 3+ cells of halo for registration and mask perturbations.
    left,top = int(np.floor(xmin-x0))-3, int(np.floor(y0-ymax))-3
    right,bottom = int(np.ceil(xmax-x0))+3, int(np.ceil(y0-ymin))+3
    check(left>=0 and top>=0 and right<=grid["nc"] and bottom<=grid["nr"],
          "incomplete footprint")
    with Image.open(path) as im:
        check(im.mode=="F" and im.size==(grid["nc"],grid["nr"]), "Pillow TIFF mode")
        data = np.array(im.crop((left,top,right,bottom)))
    x = x0 + np.arange(left,right) + .5
    y = y0 - np.arange(top,bottom) - .5
    return x, y, data


def mask(poly,x,y):
    return shapely.contains_xy(poly,x[None,:],y[:,None])


def valid(z):
    return (z != 0) & np.isfinite(z)


def scan(poly, x, y):
    """Parity mask by horizontal intersections, independent of GEOS.
    A second mask flags every closed 1 m square intersecting the ring.
    The x-range of a segment clipped to a horizontal strip is an interval.
    """
    ring = np.asarray(poly.exterior.coords)
    edge = np.zeros((len(y),len(x)),dtype=bool)
    parity = np.zeros((len(y),len(x)+1),dtype=bool)
    for (x1,y1),(x2,y2) in zip(ring,ring[1:]):
        if y1>y2:
            x1,y1,x2,y2 = x2,y2,x1,y1
        rows = np.flatnonzero((y+.5>=y1) & (y-.5<=y2))
        if y1==y2:
            xlo,xhi = min(x1,x2),max(x1,x2)
            edge[rows,np.searchsorted(x,xlo-.5):np.searchsorted(x,xhi+.5,"right")] = True
            continue
        slope = (x2-x1)/(y2-y1)
        lo = x1 + slope*(np.maximum(y[rows]-.5,y1)-y1)
        hi = x1 + slope*(np.minimum(y[rows]+.5,y2)-y1)
        j0 = np.searchsorted(x,np.minimum(lo,hi)-.5)
        j1 = np.searchsorted(x,np.maximum(lo,hi)+.5,side="right")
        for r,b,e in zip(rows,j0,j1):
            edge[r,b:e] = True
        rows = np.flatnonzero((y>=y1)&(y<y2))
        crosses = x1 + slope*(y[rows]-y1)
        parity[rows,np.searchsorted(x,crosses,side="right")] ^= True
    inside = np.cumsum(parity[:,:-1],axis=1,dtype=np.int16)%2==1
    return inside, edge


def geos_edges(poly, x, y):
    """Independent candidate set and exact GEOS ring/square intersections.
    Sample ring at spacing <=0.5 m. A touched centre is within 0.75 m in
    both coordinates of one sample, hence in its 3x3 nearest-cell block.
    """
    ring = np.asarray(poly.exterior.coords)
    candidates = np.zeros((len(y),len(x)),dtype=bool)
    for p,q in zip(ring,ring[1:]):
        n = int(np.ceil(np.hypot(*(q-p))*2))+1
        points = np.linspace(p,q,n)
        ii = np.rint(y[0]-points[:,1]).astype(int)
        jj = np.rint(points[:,0]-x[0]).astype(int)
        for i in (-1,0,1):
            for j in (-1,0,1):
                candidates[ii+i,jj+j] = True
    rr,cc = np.nonzero(candidates)
    box = shapely.box(x[cc]-.5,y[rr]-.5,x[cc]+.5,y[rr]+.5)
    boundary = poly.boundary
    shapely.prepare(boundary)
    candidates[rr,cc] = shapely.intersects(boundary,box)
    return candidates


def envelope(fixed, total):
    """Bound any median of fixed plus 0..(total-len(fixed)) arbitrary cells."""
    n = len(fixed)
    check(n<=total and n*2>total, "too few fixed cells")
    i,j = (total-1)//2,total//2
    u = total-n
    idx = [i-u,j-u,i,j]
    q = np.partition(fixed,idx)[idx].astype(float)
    return [(q[0]+q[1])/2,(q[2]+q[3])/2]


def summarize_native(poly, x, y, z, m, key):
    inside, edge = scan(poly,x,y)
    check(np.array_equal(inside,m), "parity and GEOS masks disagree")
    check(np.array_equal(edge,geos_edges(poly,x,y)), "GEOS boundary and strip clipping disagree")
    vi = valid(z)
    inner, outer = m & ~edge, m | edge
    core = z[inner & vi]
    v = z[m & vi]
    all_valid = z[outer & vi]
    ef = envelope(core,int(outer.sum()))
    cm = float(np.median(core))
    edge_unknown = envelope(core,len(all_valid))
    edge_subset = subset_bounds(core,z[edge & vi])
    shifts = {}
    for dx,dy in ((-.5,.5),(.5,.5),(-.5,-.5),(.5,-.5)):
        test = mask(poly,x+dx,y+dy)
        check(not np.any((test^m) & ~edge), "corner membership outside boundary")
        shifts[f"{dx},{dy}"] = float(np.median(z[test & vi]))
    return dict(edge_cells=int(edge.sum()),inner_valid=len(core),outer_valid=len(all_valid),
                outer_cells=int(outer.sum()),inner_median=cm,
                all_touched_median=float(np.median(all_valid.astype(float))),
                all_touched_mean=float(np.mean(all_valid,dtype=float)),
                touched_keep_zeros=float(np.median(z[outer & np.isfinite(z)].astype(float))),
                touched_off_lattice=int(np.count_nonzero((all_valid*2048)%1)),
                scale_before_median={
                    str(ylen):float(np.median(all_valid.astype(float)*(ylen/DAYS[key])))
                    for ylen in (365,365.25)},
                edge_unknown=edge_unknown,edge_subset=edge_subset,fill_unknown=envelope(v,int(m.sum())),
                edge_and_fill_unknown=ef,
                edge_and_fill_unknown_rate365=[d*365/DAYS[key] for d in ef],
                corner_offsets=shifts,parity_disagreements=0,geos_edge_disagreements=0,
                p_negative=float(np.mean(v<0)),
                p_below_minus5=float(np.mean(v< -5)),
                p_below_minus10=float(np.mean(v< -10)))


def subset_bounds(core,optional):
    """Sharp min/max over every possible subset of the observed boundary.
    At fixed size k take the smallest (or largest) k optional values.
    For the low case, rank j (0-based) needs >= j+1 merged values and
    >= j+1-k core values no larger than the candidate. Reverse for high.
    """
    n,m = len(core),len(optional)
    check(n>m+1,"too few core pixels")
    a = np.sort(core)
    both = np.sort(np.concatenate((core,optional)))
    k = np.arange(m+1)
    def extremes(j):
        return np.maximum(both[j],a[j-k]), np.minimum(both[j+m-k],a[j])
    lo,hi = extremes((n+k-1)//2)
    lo2,hi2 = extremes((n+k)//2)
    return [float(np.min((lo.astype(float)+lo2)/2)),float(np.max((hi.astype(float)+hi2)/2))]


def baseline(path, poly, key, store):
    g = image_grid(path)
    x,y,z = read_window(path,g,poly)
    m = mask(poly,x,y)
    v = z[m & valid(z)]
    med = float(np.median(v.astype(float)))
    if not store:
        inner,edge = scan(poly,x,y)
        rr,cc = np.nonzero(inner|edge)
        store.update(x=x,y=y,rr=rr,cc=cc,center=m[rr,cc],nearest={},bilinear={})
    for kind in ("nearest","bilinear"):
        store[kind][key] = project(z,x,y,store["x"],store["y"],store["rr"],store["cc"],
                                   kind=="bilinear")
    return dict(sensitivity=summarize_native(poly,x,y,z,m,key),grid=g,
                centers=int(m.sum()),n=len(v),zeros=int((m & (z==0)).sum()),
                nonfinite=int((m & ~np.isfinite(z)).sum()),median=med,
                days=DAYS[key],rate365=med*365/DAYS[key],rate36525=med*365.25/DAYS[key],
                rate_nominal=med/NOMINAL[key],mean=float(np.mean(v,dtype=float)),
                min=float(v.min()),max=float(v.max()),
                off_lattice=int(np.count_nonzero((v*2048)%1)),
                including_zero=float(np.nanmedian(z[m])))


def sample(z,fx,fy,bilinear):
    """Vectorised sample at fractional column and row indices of z centres.
    No extrapolation. Any positive-weight NoData contributor invalidates it.
    """
    check(fx.min()>=0 and fy.min()>=0 and fx.max()<z.shape[1]-1 and
          fy.max()<z.shape[0]-1,"missing halo")
    if not bilinear:
        ans = z[np.floor(fy+.5).astype(int),np.floor(fx+.5).astype(int)].astype(float)
        ans[~valid(ans)] = np.nan
        return ans
    ix,iy = np.floor(fx).astype(int),np.floor(fy).astype(int)
    dx,dy = fx-ix,fy-iy
    ans = np.zeros_like(fx,dtype=float)
    for i,wy in enumerate((1-dy,dy)):
        for j,wx in enumerate((1-dx,dx)):
            w = wx*wy
            v = z[iy+i,ix+j].astype(float)
            v[~valid(v)] = np.nan
            ans += np.where(w>0,w*v,0)
    return ans


def project(z, x, y, xref, yref, rr, cc, bilinear=False):
    """Only affine alignment of archived rasters. Do not re-apply DEM shifts."""
    out = np.empty(len(rr),dtype=float)
    for j in range(0,len(rr),65536):
        s = slice(j,j+65536)
        fx = xref[cc[s]] - x[0]
        fy = y[0] - yref[rr[s]]
        out[s] = sample(z,fx,fy,bilinear)
    return out


def quant(z):
    return float(np.median(z))


def residual_stats(residual):
    return {"median":quant(residual),"median_absolute":quant(np.abs(residual)),
            "p90_absolute":float(np.quantile(np.abs(residual),.9))}


def joint(vals, keep):
    """Compare four interval changes and two direct endpoints on one XY grid."""
    a,b,c,d,t,bt = (vals[k] for k in NAMES)
    common = keep & np.isfinite(a) & np.isfinite(b) & np.isfinite(c) & np.isfinite(d)
    together = common & np.isfinite(t)
    both = together & np.isfinite(bt)
    union25 = keep & (np.isfinite(t) | np.isfinite(bt))
    pair25 = keep & np.isfinite(t) & np.isfinite(bt)
    s = a+b+c+d
    med4 = [quant(z[common]) for z in (a,b,c,d)]
    check(abs(sum(np.mean(z[common]) for z in (a,b,c,d))-np.mean(s[common]))<1e-10,
          "means must commute on identical support")
    rate_as_delta = sum(vals[k][together]*(DAYS[k]/365) for k in PERIODS)
    direct_rate = t[together]*(DAYS["19_25T"]/365)
    scaled = sum(vals[k][common]*(365*NOMINAL[k]/DAYS[k]) for k in PERIODS)
    res = {"n_reference":int(keep.sum()),"n4":int(common.sum()),
           "medians_on_four":med4,"sum_of_medians_on_four":sum(med4),
           "median_of_sum_on_four":quant(s[common]),
           "median_of_nominal_times_rate_sum_on_four":quant(scaled),
           "n4T":int(together.sum()),"median_of_sum_on_4T":quant(s[together]),
           "median_T_on_4T":quant(t[together]),
           "closure_raw":residual_stats(s[together]-t[together]),
           "closure_if_all_rates":residual_stats(rate_as_delta-direct_rate),
           "closure_if_only_intervals_rates":residual_stats(rate_as_delta-t[together]),
           "closure_if_nominal_rates":residual_stats(s[together]+2*a[together]-6*t[together]),
           "n6":int(both.sum()),"median_of_sum_on_six":quant(s[both]),
           "median_T_on_six":quant(t[both]),"median_B_on_six":quant(bt[both]),
           "closure_raw_B_on_six":residual_stats(s[both]-bt[both]),
           "n_TB":int(pair25.sum()),"n_T_or_B":int(union25.sum()),
           "T_minus_B":residual_stats(t[pair25]-bt[pair25]),
           "T_first_fill_B":quant(np.where(np.isfinite(t),t,bt)[union25]),
           "B_first_fill_T":quant(np.where(np.isfinite(bt),bt,t)[union25])}
    return res


def unit_scenarios(vals, keep):
    """The same five valid samples per position in every closure scenario.
    Hold the inventory geometry fixed. Bit 1 means 'interpret as already
    annualized and multiply by elapsed years'. Last bit is direct 19_25T.
    Compare all 32 interpretations as a diagnostic, not a unit estimator.
    """
    from itertools import product
    keys = (*PERIODS, "19_25T")
    common = keep.copy()
    for key in keys:
        common &= np.isfinite(vals[key])
    arrays = [vals[k][common] for k in keys]
    residual = sum(arrays[:4]) - arrays[-1]
    out = {"count":int(common.sum()), "bits":keys}
    for length in (365,365.25):
        extra = [arr*((DAYS[k]/length-1)*(1 if i<4 else -1))
                 for i,(k,arr) in enumerate(zip(keys,arrays))]
        cases = {}
        for bits in product((0,1), repeat=5):
            r = residual.copy()
            for flag, delta in zip(bits,extra):
                if flag:
                    r += delta
            cases["".join(map(str,bits))] = quant(np.abs(r))
        out[str(length)] = cases
    return out


def controls():
    """Known-answer cases run before the TIFFs are opened."""
    from itertools import combinations
    check(np.allclose(utm19s([[-69,0]])[0],[500000,10000000],atol=1e-8,rtol=0),
          "UTM origin")
    xy = np.arange(-5.,6.)
    square = Polygon([(-1.7,-1.7),(1.7,-1.7),(1.7,1.7),(-1.7,1.7)])
    ctr,edge = scan(square,xy,xy[::-1])
    check(ctr.sum()==9 and (ctr|edge).sum()==25 and edge.sum()==16 and
          np.array_equal(ctr,mask(square,xy,xy[::-1])) and
          np.array_equal(edge,geos_edges(square,xy,xy[::-1])), "test square")
    # One triangle with short edges, one narrow strip, one exact corner contact.
    for points in [[(-2.4,1.9),(-.25,1.6),(2.45,-1.7)],
                   [(-2.2,.3),(2.25,.3),(2.2,.25),(-2.2,.25)],
                   [(-1.5,1.5),(1.5,1.5),(.5,-1.5)]]:
        p = Polygon(points)
        inside,e = scan(p,xy,xy[::-1])
        boxes = shapely.box(xy[None,:]-.5,xy[::-1,None]-.5,
                             xy[None,:]+.5,xy[::-1,None]+.5)
        check(np.array_equal(inside|e,shapely.intersects(p,boxes)), "test polygon")
    z = np.array([[1.,2.],[3.,0.]])
    fx,fy = np.array([0.,.25,.5,.95]), np.array([0.,0.,.5,.95])
    check(np.allclose(sample(z,fx,fy,True),[1.,1.25,np.nan,np.nan],equal_nan=True),
          "NoData and zero interpolation weights")
    check(np.allclose(sample(z,fx,fy,False),[1.,1.,np.nan,np.nan],equal_nan=True),
          "nearest and NoData")
    u = np.array([1.,1.,10.])
    v = np.array([1.,10.,1.])
    check(quant(u)+quant(v)==2 and quant(u+v)==11, "medians need not commute")
    rng = np.random.default_rng(6019)
    cases = 0
    for n in range(5,12):
        for m in range(min(n-1,6)):
            core,opts = rng.integers(-6,9,size=n),rng.integers(-8,10,size=m)
            actual = [quant(np.r_[core,list(subset)]) for k in range(m+1)
                      for subset in combinations(opts,k)]
            check(subset_bounds(core,opts)==[min(actual),max(actual)], "edge subsets")
            lo,hi = envelope(core,n+m)
            check(lo==quant(np.r_[core,[-100]*m]) and hi==quant(np.r_[core,[100]*m])
                  and lo<=min(actual)<=max(actual)<=hi, "rank envelope")
            cases += 1
    check([DAYS[k] for k in PERIODS]==[1065,364,364,384] and
          sum(DAYS[k] for k in PERIODS)==DAYS["19_25T"]==2177, "T dates")
    return dict(utm_origin=True, test_polygons=4, interpolation=True, subset_tests=cases,
                nonadditive_medians=[2,11], summed_days=2177)


def compare(native):
    """Compute alternatives without rounding any intermediate measurements."""
    rate_table = np.array([-1.51,-.59,-1.85,-2.4])  # print Table 6, Agua Negra VCh
    halfstep = np.array([.005,.005,.005,.05])
    days = np.array([DAYS[k] for k in PERIODS])
    nominal = np.array([NOMINAL[k] for k in PERIODS])
    def table(w):
        total,err = float(sum(rate_table*w)),float(sum(halfstep*w))
        return dict(value=total,halfstep=err,rounding_interval=[total-err,total+err],
                    truncation_interval=[total-2*err,total])
    def scenario(values):
        d = np.array(values)
        answer = {"medians":values,"cumulative":np.cumsum(d).tolist(),"total":float(sum(d))}
        for length in (365,365.25,366):
            r = d*length/days
            answer[str(length)] = dict(rates=r.tolist(),round2=np.round(r,2).tolist(),
                                       truncate2=(np.trunc(r*100)/100).tolist(),
                                       nominal_total=float(sum(r*nominal)),
                                       back_to_elapsed=float(sum(r*days/length)))
        return answer
    data = [native[k] for k in PERIODS]
    s = [v["sensitivity"] for v in data]
    res = {"reported_total_m":-8.99,"reported_table6":rate_table.tolist(),
           "printed_rates_nominal":table(nominal),
           "printed_rates_elapsed":{str(y):table(days/y) for y in (365,365.25,366)},
           "center":scenario([v["median"] for v in data]),
           "center_zero_as_data":scenario([v["including_zero"] for v in data]),
           "inner":scenario([v["inner_median"] for v in s]),
           "touched":scenario([v["all_touched_median"] for v in s]),
           "touched_zero_as_data":scenario([v["touched_keep_zeros"] for v in s]),
           "any_observed_edges_sum":np.sum([v["edge_subset"] for v in s],axis=0).tolist(),
           "any_edges_and_gaps_sum":np.sum([v["edge_and_fill_unknown"] for v in s],
                                           axis=0).tolist(),
           "last_rate_bounds":{str(y):[v*y/days[-1] for v in s[-1]["edge_and_fill_unknown"]]
                               for y in (365,365.25,366)},
           "last_raw_rounding_target_365":[(-2.4+e)*days[-1]/365 for e in (-.05,.05)]}
    # These are arithmetic checks only. They do not alter the recorded Table 6.
    first3 = float(sum(rate_table[:3]*days[:3]))
    res["implied_last_if_first_three_exact"] = (-8.99*365-first3)/days[-1]
    rounded_measured_last = res["touched"]["365"]["round2"][-1]
    res["elapsed_total_with_measured_last_rounded2"] = (first3+rounded_measured_last*days[-1])/365
    for rule in ("center", "touched"):
        for ylen in (365,365.25):
            c = res[rule][str(ylen)]
            c["rounded_back_m"] = float(sum(np.array(c["round2"])*days/ylen))
            c["rates_sum_m_per_yr"] = sum(c["rates"])
            c["stored_as_rate_total_m"] = float(sum(np.array(res[rule]["medians"])*days/ylen))
    for k in ("19_25T","19_25B"):
        v = native[k]
        res[k] = {str(nd):{"touched_rate365":v["sensitivity"]["all_touched_median"]*365/nd,
                           "center_rate365":v["median"]*365/nd}
                  for nd in sorted({DAYS[k],2177})}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data",type=Path,required=True,help="directory with six TIFFs")
    ap.add_argument("--inventory",type=Path,required=True,help="IANIGLA_Inventory_OBJECTID_final.zip")
    ap.add_argument("--out",type=Path,required=True,help="results JSON")
    a = ap.parse_args()
    check(a.out.suffix.lower()==".json", "use a .json output filename")
    tests = controls()
    print("Synthetic controls passed:", tests,flush=True)
    check(sha256(a.inventory)==DIGESTS["inventory"], "unexpected inventory")
    for key, name in NAMES.items():
        check(sha256(a.data/name)==DIGESTS[key], "unexpected input: "+name)
    poly,info = inventory(a.inventory)
    check(info["sha256"]==DIGESTS["inventory"],"inventory digest mismatch")
    versions = dict(python=sys.version.split()[0],numpy=np.__version__,pillow=PIL.__version__,
                    shapely=shapely.__version__,tifffile=tifffile.__version__)
    out = {"versions":versions, "controls":tests, "inventory":info, "dates":DATES,
           "native":{}, "reference":PERIODS[0], "filenames":NAMES}
    print("Polygon",info["oid"],"projected area m2",info["area_grid_m2"])
    store = {}
    print("interval days center_n center_m touched_n touched_m touched_m_yr365")
    for k,name in NAMES.items():
        v = baseline(a.data/name,poly,k,store)
        check(v["grid"]["sha256"]==DIGESTS[k],k+" TIFF digest mismatch")
        out["native"][k] = v
        t = v["sensitivity"]
        print(k,v["days"],v["n"],v["median"],t["outer_valid"],t["all_touched_median"],
              f"{t['all_touched_median']*365/DAYS[k]:.9f}",flush=True)
    comp = out["comparison"] = compare(out["native"])
    print("Printed Table 6, nominal years:",round(comp["printed_rates_nominal"]["value"],6))
    for key in ("inner","center","touched","center_zero_as_data"):
        print(key,"sum of native medians",comp[key]["total"])
    print("Touched rates rounded to two decimals",comp["touched"]["365"]["round2"])
    print("Last period, any edge/missing values, m/yr",comp["last_rate_bounds"]["365"])
    for k in PERIODS:
        for ylen in (365,365.25):
            s = out["native"][k]["sensitivity"]
            check(abs(s["scale_before_median"][str(ylen)]
                      -s["all_touched_median"]*ylen/DAYS[k]) < 1e-12,
                  "constant positive scaling and median")
    out["unit_tests"] = unit_scenarios(store["nearest"],np.ones_like(store["center"]))
    out["joint"] = {}
    print("resampling footprint n4 sum(medians) median(sum) n4T median_abs_closure_m")
    for kind in ("nearest","bilinear"):
        for subset in ("center","touched"):
            keep = store["center"] if subset=="center" else np.ones_like(store["center"])
            res = joint(store[kind],keep)
            out["joint"][kind+"_"+subset] = res
            print(kind,subset,res["n4"],res["sum_of_medians_on_four"],res["median_of_sum_on_four"],
                  res["n4T"],res["closure_raw"]["median_absolute"],flush=True)
        del store[kind]
    check(abs(out["unit_tests"]["365"]["11111"]
              -out["joint"]["nearest_touched"]["closure_if_all_rates"]["median_absolute"])<1e-10,
          "independent closure expression")
    a.out.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

