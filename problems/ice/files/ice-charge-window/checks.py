"""Run the repository checker in original and charge-only models, CC BY 4.0.
Standard library only. The rows of check.txt follow the order of energies.csv.
"""
import subprocess
import sys

from bank import (BASE, HERE, ICE, NAMES, OUT, ROOT, fixed_cases, frames,
                  require, snapshot, sources)


def batches(origin):
    xyz = origin / "xyz"
    require((xyz / "inputs.xyz").read_text(encoding="utf-8") == snapshot(), "Source mismatch")
    require((xyz / "n20.xyz").read_bytes() == (BASE / "n20.xyz").read_bytes(), "n20 mismatch")
    yield "", [xyz / "n20.xyz"]
    for model in NAMES.values():
        yield model, [xyz / "inputs.xyz"]
    files = sources()
    for model, keys in fixed_cases():
        yield model, [files[key] for key in keys]
    yield "", [xyz / "relaxed.xyz", xyz / "controls.xyz"]
    # Hold the two selected new geometries still when changing q a second time.
    lines = []
    for meta, rows in frames((xyz / "relaxed.xyz").read_text(encoding="utf-8")):
        if meta["model"] == "I518" and meta["source"].startswith("200-I-"):
            lines += [str(len(rows)), f"model=I518 source={meta['source']} mode=reused"]
            lines += ["OHH"[i % 3]+" "+" ".join(r) for i, r in enumerate(rows)]
    require(len(lines) == 1204, "Expected exactly two 200-water frames")
    pair = OUT / "pair.xyz"
    pair.write_text("\n".join(lines)+"\n", encoding="utf-8")
    for model in ("I520", "I51380", "I51378", "I513"):
        yield model, [pair]


def run(origin):
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "check.txt").open("w", encoding="utf-8") as log:
        for i, (model, paths) in enumerate(batches(origin)):
            stock = i < 4
            tool = ICE / "tools/water.py" if stock else HERE / "bank.py"
            args = [str(tool.relative_to(ROOT)), "check"]
            if model:
                args += ["--model", model]
            args += [str(path.relative_to(ROOT)) for path in paths]
            line = "python3 " + " ".join(args)
            print(i, line[:100], flush=True)
            print("$ " + line, file=log, flush=True)
            subprocess.run([sys.executable, *args], cwd=ROOT, stdout=log, check=True)


if __name__ == "__main__":
    run(OUT if "--fresh" in sys.argv else HERE)
