"""Inputs and naming for ice-charge-window. dainuofei, CC BY 4.0."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ICE = HERE.parents[1]
ROOT = ICE.parents[1]
OUT = ROOT / ".cache" / "charge"
sys.path.insert(0, str(ICE / "tools"))
import water

NAMES = dict(T="tip4p", V="tip4p-2005", I="tip4p-ice")
SIZES = (90, 123, 150, 175, 200, 293)
BASE = ICE / "files" / "ice-baseline"
CROSS = ICE / "files" / "ice-baseline-tip4p-check"


def require(cond, message):
    if not cond:
        raise ValueError(message)


def sources():
    """Order within a class: target T,V,I, then second lineage if available."""
    files = {}
    for n in SIZES:
        for family in (("A", "B") if n in (150, 175) else ("",)):
            for key, model in NAMES.items():
                for state in ("u", "i"):
                    stem = f"{model}-n{n}" + ("-ice" if state == "i" else "")
                    if family and ((family == "B") != (key == "I")):
                        source = NAMES["I" if family == "B" else "T"]
                        path = CROSS / f"{stem}-from-{source}.xyz"
                    else:
                        path = BASE / f"{stem}.xyz"
                    files[f"{n}-{family}{key}-{state}"] = path
    files["90-E-u"] = BASE / "tip4p-n90-earlier.xyz"
    files["200-X-u"] = CROSS / "tip4p-n200-from-tip4p-2005.xyz"
    require(len(files) == 50 and set(files.values()) ==
            set(BASE.glob("tip4p*.xyz")) | set(CROSS.glob("tip4p*.xyz")),
            "Unexpected source list. See the snapshot in xyz/inputs.xyz.")
    return files


def probes():
    """No change to water.py on disk. Register charge substitutions in memory."""
    for code in ("520", "518", "513", "51378", "51379", "51380"):
        water.MODELS["I" + code] = (float("0." + code), *water.MODELS["tip4p-ice"][1:])
    water.MODELS["T5897"] = (0.5897, *water.MODELS["tip4p"][1:])


def frames(text):
    """Read decimal strings for certification (no floating-point conversion)."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        count = int(lines[i])
        header = dict(x.split("=", 1) for x in lines[i+1].split() if "=" in x)
        atoms = [line.split() for line in lines[i+2:i+2+count]]
        require(count % 3 == 0 and [a[0] for a in atoms] == list("OHH") * (count // 3)
                and all(len(a) == 4 for a in atoms), "Bad XYZ frame")
        yield header, [a[1:] for a in atoms]
        i += count + 2


def snapshot():
    parts = []
    for label, path in sources().items():
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[1] += f" label={label} input={path.relative_to(ICE / 'files')}"
        parts.append("\n".join(lines) + "\n")
    return "".join(parts)


def fixed_cases():
    for code in ("520", "518", "51380", "51379", "51378", "513"):
        yield "I"+code, [k for k in sources() if k.startswith("200-")]
    for model, n, geom in (("T5897", 150, "T"), ("I520", 175, "I")):
        yield model, [f"{n}-{f}{geom}-{s}" for f in ("A", "B") for s in ("u", "i")]


if __name__ == "__main__":
    # This is the stock check CLI with additional in-memory parameter names.
    probes()
    water.main()
