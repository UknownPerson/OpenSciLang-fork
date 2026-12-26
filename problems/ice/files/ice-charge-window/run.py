"""Verify the attached coordinates, or create new ones with --regenerate.
Outputs go to .cache/charge only. dainuofei, CC BY 4.0.
"""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

from bank import HERE, OUT, ROOT, require


def execute(script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1",
               OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    print(script, *args, flush=True)
    with (OUT / (Path(script).stem + ".txt")).open("w", encoding="utf-8") as f:
        subprocess.run([sys.executable, "-B", str(HERE/script), *args], cwd=ROOT,
                       env=env, check=True, stdout=f)


def table(path):
    with path.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    data = {(r["n"], r["model"], r["mode"], r["group"]): float(r["E"]) for r in rows}
    require(len(data) == len(rows), "Duplicate comparison")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerate", action="store_true")
    options = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    flags = []
    if options.regenerate:
        execute("experiment.py")
        flags.append("--fresh")
    for task in ("cores.py", "bounds.py", "checks.py", "audit.py"):
        execute(task, *flags)
    expected = table(HERE / "gaps.csv")
    actual = table(OUT / "gaps.csv")
    require(expected.keys() == actual.keys(), "Missing comparison")
    err = max(abs(actual[key]-v) for key, v in expected.items())
    require(err < 1e-5, f"Gap error {err}")
    print(len(actual), "gaps, max absolute error (kJ/mol)", err)
    for line in (OUT / "bounds.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith(("floor ", "q >=")) or " q* =" in line:
            print(line)
    print((OUT / "audit.txt").read_text(encoding="utf-8").splitlines()[-1])
