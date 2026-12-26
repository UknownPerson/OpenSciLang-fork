"""Post-computation comparison to legacy-0293bd5ad897. Read only data, never run the old code.
Python 3.9+. Usage: python -B legacy_check.py original.json pan988303.tab IANIGLA_Inventory_OBJECTID_final.zip
"""
import argparse
import hashlib
import json
import re
import struct
import zipfile
from collections import Counter
from decimal import Decimal as D, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path
from statistics import median
from sources import checked, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("catalog", type=Path)
    p.add_argument("inventory", type=Path)
    a = p.parse_args()
    old = a.original.read_bytes()
    digest = hashlib.sha256(old).hexdigest()
    print("original.json", digest)
    assert digest == "77b9cc7cb608d99c58cf74423eafbb37ad109ebda46cfcc5a7b6dc74e19bcebb"
    draft = json.loads(old)["draft"]["artifact"]
    # Parse decimal integers and selected literal data only. No code execution.
    data = draft.split("TAB_S2 = [", 1)[1].split("]", 1)[0]
    saved = [tuple(map(int, t.split(","))) for t in re.findall(r"\(([0-9, ]+)\)", data)]
    ours = [(int(r[0][2:]), *(int(D(x)*100) for x in r[1:])) for r in rows("s2.csv")[1:-1]]
    assert saved == ours and len(ours) == 47
    print("Old C4 vs independent S2 transcription: same 47 IDs, 235 coefficient/median cells.")
    c4 = draft.split("### C4.", 1)[1].split("### C5.", 1)[0]
    h = re.findall(r"([01]\.\d\d) ± (0\.\d\d) m yr", c4)
    t7 = rows("t7.csv")
    # C4 prints ID9, Dos Lenguas, El Paso, ID40, in descending speed order.
    assert h == [tuple(t7[3][j:j+2]) for j in (7, 5, 3, 9)]
    print("C4 vs T7: 4 speed/LoD pairs agree, ID9 > DosLenguas > ElPaso > ID40.")
    catalog = checked(a.catalog,"catalog").decode("utf-8-sig").splitlines()
    index = catalog.index("Event\tEvent 2\tComment\tContent\tBinary")
    records = [s.split("\t") for s in catalog[index+1:] if s]
    assert all(len(r) == 5 for r in records)
    files = [r[-1] for r in records]
    print("catalog header line", index+1, "metadata", next(s for s in catalog if s.startswith("Size:")))
    print("data rows", len(records), "distinct Binary names", len(set(files)),
          "suffix counts", sorted(Counter(f.rsplit(".",1)[-1] for f in files).items()))
    assert len(records) == len(set(files)) == 1222
    checked(a.inventory, "inventory")
    with zipfile.ZipFile(a.inventory) as z:
        [f] = [k for k in z.namelist() if k.endswith(".dbf")]
        assert z.getinfo(f).file_size < 100000
        buf = z.read(f)
    n, start, w = struct.unpack_from("<IHH",buf,4)
    assert n == 81 and w == 89
    fields = [buf[i:i+11].rstrip(b"\0") for i in range(32, start-1, 32)]
    assert fields == [b"Id", b"Type", b"Area_km2", b"OBJECTID_1"]
    rg = {}
    for i in range(start,start+n*w,w):
        b = buf[i:i+w]
        if b[7:57].strip() in (b"RG_active",b"RG_inactive"):
            rg[int(D(b[76:].decode()))] = D(b[57:76].decode())
    assert set(rg) == set(range(1,60))
    # File labels for vertical DEM differences, not the velocity dataset.
    pairs = [(r[0],int(m[1])) for r in records if
             (m:=re.match(r"^24[BRT]_poly(\d+)_23[BRT]_poly\1_nuth.*_align_diff\.tif$", r[-1]))]
    missing = set(rg)-{k for _,k in pairs}
    print("2023-24 DoD filenames (all types)", len(pairs), "distinct RG",
          len(rg)-len(missing), "missing RG", sorted(missing),
          "event prefix 23R", sum(event.startswith("23R") for event,_ in pairs))
    assert missing == {18}
    actual = {row[0] for row in ours}
    prefix = set(range(1,48))
    for title, ids in [("actual",actual), ("all RG",set(rg)), ("prefix",prefix)]:
        ordered = sorted((rg[i],i) for i in ids)
        med, mid = ordered[len(ids)//2]
        print("Area", title, len(ids), "middle (value, ID)", med, mid)
    print("prefix excess", sorted(prefix-actual), "missing", sorted(actual-prefix))
    assert median(rg[i] for i in actual) == median(rg.values()) == D(".0405593932339")
    assert median(rg[i] for i in prefix) == D(".0500298376504")
    dec = D(".01")
    print("areas km2 (DBF): S2 median", median(rg[r[0]] for r in ours),
          "IDs 5,4,9,40", *[rg[k] for k in (5,4,9,40)])
    print("ID40 area rounded/truncated", rg[40].quantize(dec,rounding=ROUND_HALF_UP),
          rg[40].quantize(dec,rounding=ROUND_FLOOR))
    section = draft.split("velocity rasters (including below-LoD",1)[1].split("\n",1)[0]
    reported = {int(k):D(v) for k,v in re.findall(r"poly(\d+) = (\d\.\d{4})",section)}
    assert set(reported) == {5,9,40}
    print("Reported values ONLY, no TIFFs read. ID legacy median table difference round truncate")
    for k,j in [(5,3),(9,7),(40,9)]:
        value, printed = reported[k], D(t7[3][j])
        print(k,value,printed,value-printed,value.quantize(dec,rounding=ROUND_HALF_UP),
              value.quantize(dec,rounding=ROUND_FLOOR))
        assert value.quantize(dec,rounding=ROUND_FLOOR) == printed
    assert sum(v.quantize(dec,rounding=ROUND_HALF_UP) == D(t7[3][{5:3,9:7,40:9}[k]])
               for k,v in reported.items()) == 1
    with (Path(__file__).resolve().parent / "rank.csv").open(encoding="utf8") as src:
        import csv
        measured = {int(r["id"]):r for r in csv.DictReader(src)}
    for k,v in reported.items():
        center, touch = [D(measured[k][key]) for key in ("center_median","touched_median")]
        print(k, "center and touched to four decimals",center.quantize(D(".0001")),touch.quantize(D(".0001")))
        assert center.quantize(D(".0001"), rounding=ROUND_HALF_UP) == v
    print("Old medians -> printed table: nearest 1/3; truncate 3/3. No inference on actual pipeline.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O, checks require assertions")
    main()
