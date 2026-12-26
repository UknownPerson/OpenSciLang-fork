# Adapted from the companion spatial computation (GPT-6.3 Astra, Codex). Added --speed-dir for offline input.
"""Recompute 2023-24 horizontal velocity summaries. Offline, from PANGAEA.988303.
Python 3.9+, NumPy, Pillow (libtiff), Shapely >=2.0. No GDAL or SHX needed.
Run python analyze.py <tab-delimited catalog> <inventory ZIP> [--partial]
TIFFs go in speed/ next to this script. Uses only horizontal TIFFs in Table S2.
"""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import argparse
import csv
from datetime import date
from hashlib import sha256
import io
import math
from pathlib import Path
import re
from statistics import median
import struct
from zipfile import ZipFile
import numpy as np
import shapely as sp
from PIL import Image

HERE = Path(__file__).resolve().parent
YEARS = {2019: 2022, 2022: 2023, 2023: 2024, 2024: 2025}
# Manual transcription of the ID column of Table S2, supplement p.13 (file page 14).
S2 = {*range(1, 10), *range(11, 28), 30, 35, *range(37, 53), 55, 56, 57}
# Table 1, p.2260. Horizontal catalog comments give T dates only.
DATES = {"T": ("2023-02-13", "2024-02-12"), "B": ("2023-02-20", "2024-02-19"),
         "R": ("2023-02-14", "2024-03-09")}
DAYS = {k: (date.fromisoformat(b)-date.fromisoformat(a)).days for k, (a,b) in DATES.items()}

def require(test, label):
    if not test:
        raise ValueError(label)

def csvout(name, records):
    with (HERE / name).open("w", newline="", encoding="utf-8") as out:
        wr = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(records)

def read_catalog(path):
    txt = path.read_text(encoding="utf-8-sig")
    table = csv.DictReader(io.StringIO(txt[txt.index("Event\tEvent 2\t"):]), delimiter="\t")
    by_year = {yr: {} for yr in YEARS}
    pairs = {}
    for line in table:
        fn = line["Binary"]
        if fn.startswith("movement_") or line["Event 2"].startswith("Horizontal"):
            hit = re.fullmatch(r"movement_rate_results_poly(\d+)_first_image_time_(\d{4})_clipped\.tif", fn)
            require(hit, fn)
            gid, year = map(int, hit.groups())
            require(year in YEARS and gid not in by_year[year], "Duplicate or unknown year: " + fn)
            require(line["Event"] == f"movement_rate_results_polyX_first_image_time_{year}", fn)
            require(line["Event 2"] == f"Horizontal Surface Change {year}-{YEARS[year]} (Raster)", fn)
            require("time-normalized to full years" in line["Comment"] and
                    "Dates given for T tile" in line["Comment"], fn)
            by_year[year][gid] = fn
        # Used only as possible same-tile dates, never as definitive tracking metadata.
        m = re.fullmatch(r"24([BRT])_poly(\d+)_23\1_poly\2_nuth_.*_align_diff\.tif", fn)
        if m:
            pairs.setdefault(int(m[2]),set()).add(m[1])
    return by_year, pairs

def inventory(path):
    """Use record order to join SHP with DBF, then key on actual OBJECTID_1."""
    with ZipFile(path) as z:
        def part(ext):
            names = [name for name in z.namelist() if name.lower().endswith(ext)]
            require(len(names) == 1, ext)
            return z.read(names[0])
        dbf, shp, prj = part(".dbf"), part(".shp"), part(".prj")
    require(b"GCS_WGS_1984" in prj and b"Degree" in prj, "Inventory CRS")
    n, header, stride = struct.unpack_from("<IHH", dbf, 4)
    fields = {}
    offset = 1
    for pos in range(32, header-1, 32):
        key = dbf[pos:pos+11].rstrip(b"\0").decode("ascii")
        length = dbf[pos+16]
        fields[key] = slice(offset, offset+length)
        offset += length
    require(offset == stride and len(shp) == struct.unpack_from(">I", shp, 24)[0]*2, "File lengths")
    out = {}
    pos = 100
    for j in range(n):
        row = dbf[header+j*stride:header+(j+1)*stride]
        require(row[:1] == b" ", "Deleted DBF row")
        fid = float(row[fields["OBJECTID_1"]])
        require(fid.is_integer() and fid not in out, "Invalid polygon ID")
        seq, words = struct.unpack_from(">II", shp, pos)
        pos += 8
        kind = struct.unpack_from("<I", shp, pos)[0]
        npart, npts = struct.unpack_from("<II", shp, pos+36)
        require(seq == j+1 and kind == 5 and words*2 == 44+4*npart+16*npts, "Polygon record")
        typ = row[fields["Type"]].decode("ascii").strip()
        xy = np.frombuffer(shp, dtype="<f8", count=2*npts, offset=pos+44+4*npart).reshape(-1,2)
        if typ.startswith("RG_"):
            require(npart == 1 and np.all(xy[0] == xy[-1]), "Expected one closed rock glacier ring")
        out[int(fid)] = (typ, float(row[fields["Area_km2"]])*1e6, xy)
        pos += words*2
    require(pos == len(shp), "Record count")
    return out

def utm19s(lonlat):
    """WGS84 Krueger series to n^6, exact conformal latitude, restricted to the zone.
    Equations and coefficients: https://proj.org/en/stable/operations/projections/tmerc.html
    """
    lon, lat = lonlat.T
    require(np.all((abs(lon+69)<3.01) & (lat<=0) & (lat>=-80)), "UTM 19S domain")
    f = 1/298.257223563
    n = f/(2-f)
    e = math.sqrt(f*(2-f))
    scale = 0.9996 * 6378137 / (1+n) * (1+n**2/4+n**4/64+n**6/256)
    phi = np.deg2rad(lat)
    lam = np.deg2rad(lon+69)
    t = np.sinh(np.arcsinh(np.tan(phi)) - e*np.arctanh(e*np.sin(phi)))
    z = np.arctan2(t, np.cos(lam)) + 1j*np.arcsinh(np.sin(lam)/np.hypot(t,np.cos(lam)))
    a = [n/2-2*n**2/3+5*n**3/16+41*n**4/180-127*n**5/288+7891*n**6/37800,
         13*n**2/48-3*n**3/5+557*n**4/1440+281*n**5/630-1983433*n**6/1935360,
         61*n**3/240-103*n**4/140+15061*n**5/26880+167603*n**6/181440,
         49561*n**4/161280-179*n**5/168+6601661*n**6/7257600,
         34729*n**5/80640-3418889*n**6/1995840, 212378941*n**6/319334400]
    yx = scale * (z + sum(c*np.sin(2*k*z) for k,c in enumerate(a,1)))
    return np.column_stack((yx.imag + 500000, yx.real + 10000000))

def masks(polygon, shape, x0, y0):
    """PixelIsArea upper-left corner, north up. Include a center on the boundary."""
    rows, cols = shape
    x = x0 + 5*(np.arange(cols)+0.5)
    y = y0 - 5*(np.arange(rows)+0.5)
    sp.prepare(polygon)
    center = sp.intersects_xy(polygon, x[None,:], y[:,None])
    touched = np.zeros(shape, dtype=bool)
    full = np.zeros(shape, dtype=bool)
    overlap = np.zeros(shape)
    # Calculate exact polygon intersection areas only at the boundary.
    for start in range(0,rows,24):
        stop = min(start+24,rows)
        xx = x[None,:]
        yy = y[start:stop,None]
        cells = sp.box(xx-2.5, yy-2.5, xx+2.5, yy+2.5)
        hit = sp.intersects(polygon, cells)
        inside = sp.covers(polygon, cells)
        rim = hit & ~inside
        area = inside.astype(float)*25.0
        area[rim] = sp.area(sp.intersection(cells[rim],polygon))
        overlap[start:stop] = area
        touched[start:stop] = hit
        full[start:stop] = inside
    require(np.all(~center | touched) and np.all(~full | center), "Mask nesting")
    return center, touched, full, overlap

def weighted_median(v, w):
    """Smallest v at which cumulative intersected area reaches half."""
    order = np.argsort(v)
    idx = np.searchsorted(np.cumsum(w[order]), np.sum(w)*0.5)
    return float(v[order[idx]])

def med(values):
    return float(np.median(values)) if values.size else float("nan")

def boundary_bounds(required, touched):
    """Bounds for any weights 0..1 on the rim, 1 on every complete cell.
    A median <= x requires count(touched <= x) >= count(required > x).
    Rearranging gives the len(required)-th order statistic of the concatenation.
    Reverse the inequality for the upper bound. Both arrays retain zeros.
    """
    require(required.size > 0, "Empty mandatory support")
    z = np.sort(np.concatenate([required,touched]))
    return float(z[required.size-1]), float(z[-required.size])

def check_controls():
    origin = utm19s(np.array([[-69.,0.]]))[0]
    require(np.allclose(origin, [500000,10000000], rtol=0, atol=1e-7), "Origin")
    # Vertices are in meters, raster upper left (0,10), four 5x5 cells.
    c,t,f,w = masks(sp.box(1,1,6,9), (2,2), 0,10)
    require(c.tolist()==[[True,False],[True,False]] and t.all() and not f.any(), "Synthetic masks")
    require(np.array_equal(w, [[16,4],[16,4]]), "Synthetic intersection areas")
    u = np.array([[0.,100.],[2.,np.nan]])
    require(med(u[c]) == 1 and med(u[t & np.isfinite(u)]) == 2, "Synthetic medians")
    require(med(u[c & (u>0)]) == 2, "Zero exclusion control")
    require(weighted_median(np.array([1.,10.,100.]),np.array([3.,1.,1.])) == 1, "Weighted control")
    # Exhaustively enumerate all boundary subsets for tiny synthetic examples.
    from itertools import product
    for n in (1,2,3):
        for vals in product((0.,1.,4.),repeat=n+3):
            fixed, rim = vals[:n], vals[n:]
            z = [sorted(fixed + tuple(v for v,keep in zip(rim,bits) if keep))
                 for bits in product((False,True), repeat=3)]
            exact = min(v[(len(v)-1)//2] for v in z), max(v[len(v)//2] for v in z)
            require(boundary_bounds(np.array(fixed), np.array(vals)) == exact, "Boundary control")
    require(DAYS == {"T":364,"B":364,"R":389}, "Date intervals")

def summarize(gid, rec, file, pairs):
    typ, dbf_area, ll = rec
    ring = utm19s(ll)
    poly = sp.Polygon(ring)
    alternate = None
    if gid == 52:
        # First four vertices A,A,B,A retrace a sub-micrometer segment.
        # Use the ring starting at the fourth point. Also test GEOS make_valid.
        require(np.max(np.linalg.norm(ring[:4]-ring[3], axis=1)) < 1e-6
                and np.array_equal(ring[0],ring[3]), "Unexpected ID52 vertices")
        alternate = sp.make_valid(poly)
        original_area = poly.area
        poly = sp.Polygon(ring[3:])
        require(abs(original_area-poly.area) < 1e-6, "ID52 area")
    require(poly.is_valid and abs(poly.area-dbf_area)<0.01, f"Area/geometry for {gid}")
    with Image.open(file) as im:
        tag = im.tag_v2
        require(im.mode=="F" and im.n_frames==1, file.name)
        require(tag[33550][:2] == (5.,5.) and tag[33922][:3] == (0.,0.,0.), "Pixel geometry")
        x0, y0 = tag[33922][3:5]
        gk = tag[34735]
        keys = {gk[k]:gk[k+3] for k in range(4,len(gk),4) if gk[k+1]==0}
        require(keys[3072] == 32719 and keys[1025] == 1 and keys[3076] == 9001, "GeoKeys")
        require(str(tag[42113]).strip().lower()=="nan", "NoData")
        require(">"+file.stem.removesuffix("_clipped")+"<" in tag[42112], "Image description")
        a = np.asarray(im,dtype=float)
    valid = np.isfinite(a)
    require(valid.any() and not np.isinf(a).any() and np.all(a[valid]>=0), file.name)
    center, touched, full, area = masks(poly, a.shape, x0,y0)
    if alternate is not None:
        ref = masks(alternate,a.shape,x0,y0)
        require(all(np.array_equal(b,d) for b,d in zip((center,touched,full),ref[:3]))
                and np.allclose(area,ref[3],rtol=0,atol=1e-6), "ID52 mask")
        print("ID52 duplicate retrace: polygon and make_valid masks identical")
    require(abs(float(area.sum())-poly.area)<0.01, f"Clipped polygon {gid}")
    v = a[valid & center]
    require(v.size > 0 and median(v.tolist()) == med(v), "Independent median")
    s = med(v)
    vals = np.sort(v)
    lo,hi = boundary_bounds(a[valid & full], a[valid & touched])
    require(lo <= s <= hi and lo <= med(a[valid & touched]) <= hi, "Median bounds")
    vt = np.sort(a[valid & touched])
    require(median(vt.tolist()) == med(vt), "Touched median")
    return dict(id=gid, type=typ, center_median=s, entire_finite_median=med(a[valid]),
                touched_median=med(a[touched & valid]), full_median=med(a[full & valid]),
                overlap_median=weighted_median(a[valid],area[valid]),
                center_positive_median=med(v[v>0]), finite_positive_median=med(a[a>0]),
                center_mean=float(v.mean()), center_max=float(v.max()),
                center_lo=float(vals[(v.size-1)//2]), center_hi=float(vals[v.size//2]),
                touched_lo=float(vt[(vt.size-1)//2]), touched_hi=float(vt[vt.size//2]),
                boundary_low=lo, boundary_high=hi,
                center_n=int(v.size), center_zero=int((v==0).sum()),
                touched_n=int(touched.sum()), full_n=int(full.sum()), finite_n=int(valid.sum()),
                finite_zero=int((a==0).sum()), nan_n=int((~valid).sum()),
                missed_centers=int((center & ~valid).sum()), finite_outside_center=int((valid & ~center).sum()),
                finite_xor_touch=int((valid!=touched).sum()), dbf_m2=dbf_area,
                projected_m2=poly.area, valid_overlap_m2=float(area[valid].sum()),
                area_error_m2=abs(poly.area-dbf_area), rows=a.shape[0], cols=a.shape[1],
                west=x0, north=y0, vertical_pair_tiles="".join(sorted(pairs)),
                hypothetical_TB365=s*365/364, hypothetical_R365=s*365/389,
                hypothetical_TB36525=s*365.25/364, hypothetical_R36525=s*365.25/389,
                bytes=file.stat().st_size, sha256=sha256(file.read_bytes()).hexdigest(), file=file.name)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("catalog", type=Path)
    ap.add_argument("inventory", type=Path)
    scope = ap.add_mutually_exclusive_group()
    scope.add_argument("--partial", action="store_true", help="Use only available S2 TIFFs")
    scope.add_argument("--sample", action="store_true", help="Use IDs 40,9,5,4 only")
    ap.add_argument("--speed-dir", type=Path, default=HERE/"speed", help="Read-only input directory for TIFF files")
    args = ap.parse_args()
    check_controls()
    print("Controls passed. Table 1 days", DAYS)
    years, pairs = read_catalog(args.catalog)
    inv = inventory(args.inventory)
    all_four = set.intersection(*[set(d) for d in years.values()])
    rock = {gid for gid,(typ,_,_) in inv.items() if typ.startswith("RG_")}
    sample = rock & all_four
    print("Catalog by start year", {y:len(d) for y,d in years.items()})
    print("All four",len(all_four),"Other types",sorted((i,inv[i][0]) for i in all_four-rock))
    print("All-four rock glaciers",len(sample),sorted(sample))
    require(sample == S2 and len(sample)==47, "Inventory vs S2")
    csvout("cohort.csv", [dict(id=i, type=inv[i][0], **{f"from_{y}":int(i in d) for y,d in years.items()},
                               four=int(i in all_four), rock=int(i in rock), table_S2=int(i in S2),
                               vertical_pair_tiles="".join(sorted(pairs.get(i,())))) for i in sorted(inv)])
    files = {i: args.speed_dir/years[2023][i] for i in sorted(sample)}
    use = [40,9,5,4] if args.sample else [i for i,p in files.items() if p.is_file()]
    missing = sorted(sample-set(use))
    if not (args.sample or args.partial):
        require(not missing, f"Missing IDs {missing}. Use --partial for exploratory results.")
    require(use, "No TIFFs")
    rankings = [summarize(i,inv[i],files[i],pairs.get(i,())) for i in use]
    rankings.sort(key=lambda r:(-r["center_median"],r["id"]))
    name = "sample" if args.sample else ("partial" if args.partial else "rank")
    csvout(name+".csv", rankings)
    print(name, "n",len(rankings),"bytes",sum(r["bytes"] for r in rankings),"unassessed",missing)
    print("id   center    touched   complete  area_wt   positive  ncenter zeros mismatch")
    for r in rankings:
        print("{id:2}   {center_median:.6f}  {touched_median:.6f}  {full_median:.6f}  "
              "{overlap_median:.6f}  {center_positive_median:.6f}  {center_n:6} {center_zero:5} "
              "{finite_xor_touch:5}".format(**r))
    print("Boundary bounds on top four by center",[(r['id'],round(r["boundary_low"],6),
          round(r["boundary_high"],6)) for r in rankings[:4]])
    print("max DBF area residual (m2)",max(r["area_error_m2"] for r in rankings))
    print("sum XOR touched",sum(r["finite_xor_touch"] for r in rankings))
    print("sum missed centers",sum(r["missed_centers"] for r in rankings))
    print("sum outside centers",sum(r["finite_outside_center"] for r in rankings))
    print("sum finite",sum(r["finite_n"] for r in rankings))
    if missing:
        print("Subset only. No all-cohort maximum inferred.")
    for col in ("center_median","entire_finite_median","touched_median","full_median",
                "overlap_median","center_positive_median","finite_positive_median","center_mean","center_max"):
        order = sorted([r for r in rankings if math.isfinite(r[col])],key=lambda r:-r[col])
        print(col, "n", len(order), "top", [(r["id"],round(r[col],6)) for r in order[:4]],
              "median", round(median(r[col] for r in order),6))

if __name__=="__main__":
    main()
