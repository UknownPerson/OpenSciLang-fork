"""Optional direct source checks for the specific 2026 PDFs and the file catalogue.
Offline, read-only. No general PDF parser, GIS libraries, OCR, or raster products.
Run with python (without -O). See the accompanying study for source attribution.
"""
import argparse
import csv
import hashlib
import re
import struct
import zipfile
import zlib
from collections import Counter
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
YEARS = ("2019", "2022", "2023", "2024")
HASHES = {
    "paper": "ea2de7f85439139127c0a5a1a6fff6e5d811f2135f7ed78a020800ca17a0ae90",
    "supp": "e7007e3feadaaf938ccc8ca2e8751b2ed021ed47cd14b763e10a13597f27b9c1",
    "inventory": "bfb3776c6f56a7b6bf39713d58031d59b21833966679720f7297bbf0218a127b",
    "catalog": "75be80644bbb5e91ac2180ed92c1f9f27016f73b73055038b071dadd2b846f13",
}


def rows(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.reader(f))


def checked(path, source):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    print(source, digest)
    if digest != HASHES[source]:
        if source in ("paper", "supp"):
            raise ValueError("Different PDF bytes: verify the edition and object numbers first")
        print("WARNING: metadata file differs from the copy used for this study")
    return data


def stream(pdf, n):
    # Only for these exact, unencrypted, Flate-compressed PDF objects.
    pos = re.search(rb"(?m)^" + str(n).encode() + rb" 0 obj\b", pdf).end()
    start = re.compile(rb"\bstream\r?\n").search(pdf, pos).end()
    assert b"/FlateDecode" in pdf[pos:start]
    return zlib.decompress(pdf[start:pdf.index(b"endstream", start)])


def tokens(pdf, n):
    return [x.decode("ascii").replace(r"\226", "-")
            for x in re.findall(rb"\(([^()]*)\)", stream(pdf, n))]


def check_s2_t5(paper, supp):
    cells = re.findall(rb"/MCID \d+.*?BDC(.*?)EMC", stream(supp, 107), re.S)
    flat = [b"".join(re.findall(rb"\(([^()]*)\)", cell)).strip().decode("ascii")
            for cell in cells[1:]]  # Skip caption, retain header and footer.
    ref = rows("s2.csv")
    assert flat[0] == "Polygon ID" and ref[0][0] == "id"
    assert len(flat) == 294 and flat[1:] == sum(ref, [])[1:]
    t = rows("t5.csv")
    page = tokens(paper, 204)
    pos = page.index("2019-2022")
    assert page[pos-9:pos] == t[0][1:10]
    for row in t[1:5]:
        assert page[pos:pos+11] == row
        pos += 11
    assert page[pos] == "Median" and page[pos+2:pos+11] == t[5][1:10]
    print("PDF recheck S2: 47 IDs and 240 numbers. T5: 9 IDs and 49 numbers. All equal.")


def check_t4(paper):
    # The headings HVe, LoD, n are split by the TeX stream.
    page = tokens(paper,196)
    pos = next(j for j in range(len(page)) if page[j:j+4] == ["HV","e","LoD","n"])+4
    for row, n in zip(rows("t7.csv")[1:], ("38","25","28","33")):
        assert page[pos] == row[0]
        stop = next(k for k in range(pos+1,len(page)) if page[k] in {"2022-2023","2023-2024","2024-2025","VCh"})
        v,sign,ones,point,digits,count = page[stop-6:stop]
        assert (sign,point)==(r"\006",":")
        assert [v,ones+"."+digits,count] == [*row[1:3],n]
        pos=stop
    print("PDF T4 HVe, LoD, n verified: 4 rows, n=38/25/28/33.")


def check_t7(paper):
    t = rows("t7.csv")
    page = tokens(paper, 210)
    pos = page.index("2019-2022")
    assert page[pos-10:pos] == ["HCh", "LoD"]*5
    assert page[pos-17:pos-10] == ["El", "P", "aso", "Dos", "Lenguas", "ID9", "ID40"]
    for row in t[1:]:
        assert page[pos] == row[0]
        pos += 1
        for j in range(1, 11, 2):
            v, sign, ones, point, hundredths = page[pos:pos+5]
            # TeX font codes for the +/- glyph and the decimal point, verified visually.
            assert (sign, point) == (r"\006", ":")
            assert [v, ones + "." + hundredths] == row[j:j+2]
            pos += 5
    print("PDF recheck T7: 20 speeds and 20 LoD magnitudes. All equal.")
    return t


def check_catalog(catalog, inventory):
    raw = checked(catalog, "catalog").decode("utf-8-sig").splitlines()
    header = "Event\tEvent 2\tComment\tContent\tBinary"
    names = [line.split("\t")[-1] for line in raw[raw.index(header)+1:] if line.strip()]
    matches = [re.fullmatch(r"movement_rate_results_poly(\d+)_first_image_time_(\d+)_clipped\.tif", f)
               for f in names if f.startswith("movement_rate_results_")]
    assert matches and all(matches)
    pairs = [(int(m[1]), m[2]) for m in matches]
    assert len(set(pairs)) == len(pairs) and {y for _, y in pairs} == set(YEARS)
    checked(inventory, "inventory")
    with zipfile.ZipFile(inventory) as f:
        [dbf] = [n for n in f.namelist() if n.lower().endswith(".dbf")]
        assert f.getinfo(dbf).file_size < 100000
        data = f.read(dbf)
    n, header, width = struct.unpack_from("<IHH", data, 4)
    fields = [(data[i:i+11].rstrip(b"\0").decode("ascii"), data[i+16])
              for i in range(32, header-1, 32)]
    assert fields == [("Id", 6), ("Type", 50), ("Area_km2", 19), ("OBJECTID_1", 13)]
    assert width == 89
    types, areas = {}, {}
    for i in range(header, header+n*width, width):
        b = data[i:i+width]
        assert b[:1] == b" " and float(b[76:]).is_integer()
        k = int(float(b[76:]))
        assert k not in types
        types[k] = b[7:57].strip().decode("ascii")
        areas[k] = float(b[57:76])
    rg = {k for k, t in types.items() if t in ("RG_active", "RG_inactive")}
    assert rg == set(range(1, 60)) and all(k in types for k, _ in pairs)
    print("Inventory counts", sorted(Counter(types.values()).items()))
    print("Unique matching filenames", len(pairs))
    print("year total RG others missing-RG-IDs")
    sets = []
    for year in YEARS:
        ids = {k for k, y in pairs if y == year}
        print(year, len(ids), len(ids & rg), sorted(ids-rg), sorted(rg-ids))
        assert all(types[k] == "Glacier_DebrisC" for k in ids-rg)
        sets.append(ids)
    every = set.intersection(*sets)
    s2 = {int(r[0][2:]) for r in rows("s2.csv")[1:-1]}
    assert (every & rg) == s2
    print("All periods", len(every), "RG intersection", len(every & rg), "equals S2")
    print("Coverage (#periods, #RG)", sorted(Counter(sum(k in u for u in sets) for k in rg).items()))
    print("RG outside S2", sorted(rg-s2))
    print("Non-TIFF filenames", [f for f in names if not f.lower().endswith(".tif")])
    print("T5 sizes km2", [(k, round(areas[k], 5)) for k in (4,5,9,24,40,50,35,39,44)])
    assert all(areas[k] > .1 for k in (4,5,9)) and all(areas[k] < .1 for k in (24,40,50,35,39,44))


def s5(supp, t):
    # Figure S5, first part, printed p. 5. Coordinates in unscaled PDF image
    # object 79, origin top left, zero based. y2/y0 are the 2 and 0 gridlines.
    im = stream(supp, 79)
    assert len(im) == 825*977*3
    def rgb(x, y):
        i = (y*825 + x)*3
        return tuple(im[i:i+3])
    black, blue, violet = (0,0,0), (0,0,255), (160,32,240)
    # Name, x within segment, grid y2, y0, solid colour, control V & LoD.
    # First four use the third time segment in S5 and the 2023-24 row of T7.
    # ID23 is the second segment, checked against p. 2265, not T7.
    probes = [
        ("ElPaso", 177, 153, 233, blue, t[3][3:5]),
        ("DosLenguas", 768, 28, 112, blue, t[3][5:7]),
        ("ID9", 180, 272, 355, blue, t[3][7:9]),
        ("ID40", 768, 878, 961, violet, t[3][9:11]),
        ("ID23_2022", 345, 636, 719, black, ("1.16", "0.87")),
        ("ID11", 372, 272, 355, black, None),
    ]
    eps = 1.5  # stress test in native pixels on each gridline and each trace
    print("S5: name x y2 y0 yV yL, then V L V-L V/L and conservative intervals")
    for name, x, y2, y0, color, ref in probes:
        assert rgb(x, y2) == rgb(x, y0) == (235,235,235)
        traces = {c: [y for y in range(y2+9, y0) if rgb(x, y) == c]
                  for c in (color, (169,169,169))}
        assert all(1 <= len(ys) <= 2 and max(ys)-min(ys) <= 1 for ys in traces.values())
        yv, yl = (mean(ys) for ys in traces.values())
        # Require the velocity stroke to span a neighbourhood and the LoD to be dashed.
        assert all(rgb(xx, int(yv)) == color for xx in range(x-4, x+5))
        assert 0 < sum(rgb(xx, int(yl)) == (169,169,169) for xx in range(x-4,x+5)) < 9
        span, a, b = y0-y2, y0-yv, y0-yl
        assert span > 2*eps and b > 2*eps
        vals = [2*a/span, 2*b/span, 2*(a-b)/span, a/b]
        # Independent bounds on differences deliberately ignore shared y0.
        bounds = [(2*(d-2*eps)/(span+2*eps), 2*(d+2*eps)/(span-2*eps)) for d in (a,b,a-b)]
        bounds.append(((a-2*eps)/(b+2*eps), (a+2*eps)/(b-2*eps)))
        print(name, x, y2, y0, yv, yl, " ".join(f"{v:.4f}" for v in vals),
              " ".join(f"[{lo:.4f},{hi:.4f}]" for lo, hi in bounds))
        if ref:
            v, l = map(float, ref)
            for (lo, hi), value in zip(bounds, (v, l, v-l, v/l)):
                assert lo <= value <= hi
        else:
            # Compare deliberately conservative bounds with the printed ID40 row.
            assert bounds[0][0] > .565 and bounds[2][0] > .41
            assert bounds[3][0] > .565/.155
    print("S5 controls: 5/5 V and L pairs within stress-test bounds. ID11 clears ID40 on 3 metrics.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O, checks require assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=["residuals", "speeds", "both"])
    p.add_argument("paper", type=Path)
    p.add_argument("supp", type=Path)
    p.add_argument("--catalog", type=Path)
    p.add_argument("--inventory", type=Path)
    args = p.parse_args()
    if bool(args.catalog) != bool(args.inventory):
        p.error("supply --catalog and --inventory together")
    paper = checked(args.paper, "paper")
    supp = checked(args.supp, "supp")
    if args.part != "speeds":
        check_s2_t5(paper, supp)
        if args.catalog:
            check_catalog(args.catalog, args.inventory)
    if args.part != "residuals":
        check_t4(paper)
        s5(supp, check_t7(paper))
