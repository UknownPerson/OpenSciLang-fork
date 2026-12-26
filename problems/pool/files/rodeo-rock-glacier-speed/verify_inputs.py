"""Read-only identity check for the exact 51 source files, no downloading."""
import argparse
import csv
import hashlib
from pathlib import Path, PurePosixPath
import re

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=HERE)
    parser.add_argument("--speed-dir", type=Path)
    args = parser.parse_args()
    folder = args.speed_dir or (args.root / "speed")
    with (HERE / "inputs.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    with (HERE / "s2.csv").open(encoding="utf8", newline="") as f:
        ids = {int(r["id"][2:]) for r in csv.DictReader(f) if r["id"] != "Median"}
    expect = {f"speed/movement_rate_results_poly{i}_first_image_time_2023_clipped.tif" for i in ids}
    expect.update(["stam-2026.pdf","stam-2026s.pdf","pan988303.tab","IANIGLA_Inventory_OBJECTID_final.zip"])
    if len(rows) != 51 or len(ids) != 47 or {r["relative_name"] for r in rows} != expect:
        raise ValueError("Input list must match the 47 S2 IDs and four reference files")
    total = 0
    for rec in rows:
        rel = PurePosixPath(rec["relative_name"])
        tif = rel.parts[0] == "speed"
        file = (folder if tif else args.root) / rel.name
        if not file.is_file() or file.stat().st_size != int(rec["bytes"]):
            raise ValueError("Missing file or size mismatch: " + str(rel))
        if not re.fullmatch("[a-f0-9]{64}",rec["sha256"]) or hashlib.sha256(file.read_bytes()).hexdigest() != rec["sha256"]:
            raise ValueError("SHA-256 mismatch: " + str(rel))
        if tif:
            total += file.stat().st_size
    print("51/51 exact SHA-256: 2 PDFs, catalog, inventory and 47 TIFFs; TIFF bytes",total)


if __name__ == "__main__":
    main()
