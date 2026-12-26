"""Compare Unteraar annual stakes in GLAMOS r2020–r2026 with Bauder (2001), Table A.1.

dainuofei / OpenAI Codex (GPT-6), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Python >=3.9, standard library + Poppler pdftotext; --fetch also needs curl.
No data redistributed.
Run: python3 unteraar.py .cache/unteraar --fetch  (download missing inputs)
     python3 unteraar.py .cache/unteraar          (offline)
Use only the pinned ETH Zürich PDF and GLAMOS ZIP archives below. GLAMOS: CC BY 4.0.
The table's unit is read visually from PDF p. 157. Text extraction drops the c in cm.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from math import hypot, isqrt
from pathlib import Path
import re
from statistics import mean, median
import subprocess
from zipfile import ZipFile


BAUDER = ("https://ethz.ch/content/dam/ethz/special-interest/baug/vaw/vaw-dam/"
          "documents/das-institut/mitteilungen/2000-2009/169.pdf")
PDF_HASH = "ff26224eac5e918ff5485e0df55c389baa4b31d0a0b43831c83531f4e5490478"
GLAMOS = "https://doi.glamos.ch/data/massbalance_point/"
ZIP_HASH = {
    2020: "6bc59c83b465b26d8743052af45b220e71e4d020b7a47f0c1650b7d6db9a0e2e",
    2021: "8c7d271b812a3d25c411a214e0a9b441801cedfb2fc3ae09820bd62879adfeeb",
    2022: "076f65895fb92eb3e70723d6fd525c34922504994f89f8cc9aae6342e6a9d3da",
    2023: "863506bad327a937b34fad676387ffce85d3cdbd214769225f65a37e2cb93735",
    2024: "2bcc46117fd534d46781023ac19f1abdcfb1efc6d3e46465e927a82be81d7782",
    2025: "59c59b56728a69c54179552d8807688af28a959d1986253961cb5b45e26c25f2",
    2026: "daa450162a6324301e852651869eb96277ac8e810b4d4ddbec4124a69d0bac11",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source(args, name, url, digest):
    path = args.directory / name
    if path.is_file():
        data = path.read_bytes()
    elif args.fetch:
        data = subprocess.check_output([
            "curl", "--disable", "--fail", "--silent", "--show-error", "--location",
            "--proto", "=https", "--max-filesize", "16777216", "--max-time", "120", url,
        ])
    else:
        raise FileNotFoundError(f"{path} missing. Supply from {url} or use --fetch.")
    require(sha256(data).hexdigest() == digest, f"SHA-256 mismatch: {name}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            output.write(data)
    return path


@dataclass(frozen=True)
class Stake:
    ice: int       # signed cm of ice
    spread: int    # printed +/- in cm of ice
    start: str     # MMDD, no inferred start year for short spans
    end: str       # MMDD


def table_a1(pdf):
    """Use word positions, including empty year columns, not GLAMOS values."""
    out = subprocess.check_output(["pdftotext", "-f", "157", "-l", "158", "-bbox",
                                   str(pdf.resolve()), "-"]).decode("utf-8")
    # Type 3 glyphs: Poppler can give U+0006 for +/- and { for a dash.
    # U+0006 is invalid XML, so read word tags directly.
    pages = out.split("<page ")[1:]
    require(len(pages) == 2, "Expected both pages of Table A.1")
    result = {}
    for page, left, nrows in zip(pages, (102, 80), (25, 39)):
        words = [(float(x), float(y), s) for x, y, s in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" [^>]*>([^<]+)</word>', page)]
        labels = [(x, y, s) for x, y, s in words if abs(x - left) < 2
                  and re.fullmatch(r"\d{3}|GPS[A-Z]", s)]
        require(len(labels) == nrows, "Check pdftotext and the stake column")
        for x0, y0, name in labels:
            # Three pairs of columns spaced ~137 PDF points apart; rows ~14.4 pt.
            row = sorted((x - x0, s) for x, y, s in words if abs(y - y0) < 2)
            for i in range(3):
                lo = 32 + i * 137
                cell = " ".join(s for dx, s in row if lo <= dx < lo + 137)
                if not cell:
                    continue
                m = re.fullmatch(r"(-\d+)\s*[\x06±]?\s*(\d+)\s+"
                                 r"(\d+)/(\d+)[{–-](\d+)/(\d+)", cell)
                key = (name, i + 1997)
                require(m and key not in result, f"Check Table A.1 at {key}")
                ice, spread, d0, m0, d1, m1 = map(int, m.groups())
                result[key] = Stake(ice, spread, f"{m0:02}{d0:02}", f"{m1:02}{d1:02}")
    require(Counter(year for _, year in result) == {1997: 43, 1998: 42, 1999: 46},
            "Incomplete extraction of A.1")
    return result


@dataclass(frozen=True)
class Observation:
    date0: str
    date1: str
    days: float
    meta: tuple    # times, coordinates, quality flags, density and reading error
    raw: int       # nominal cm
    we: int        # signed mm w.e.
    density_error: int
    error: int


def annual(path):
    """Keep the 11-byte first field (sometimes blank); ignore source columns."""
    headers = ("name date0 time0 date1 time1 period date_quality x_pos y_pos z_pos "
               "position_quality mb_raw density density_quality mb_we measurement_quality "
               "measurement_type mb_error reading_error density_error").split()
    ua, controls, stamp = {}, {}, None
    with ZipFile(path) as archive:
        for member in archive.namelist():
            if not member.endswith("_annual.dat"):
                continue
            glacier = Path(member).name.removesuffix("_annual.dat")
            lines = archive.read(member).decode("latin-1").splitlines()
            names, units = ([c.strip() for c in line.lstrip("# ").split(";")]
                            for line in lines[1:3])
            require(names[:20] == headers and units[11:13] == ["(cm)", "(kg m-3)"]
                    and all(units[i] == "(mm w.e.)" for i in (14, 17, 18, 19)),
                    f"Unexpected header in {member}")
            if glacier == "unteraar":
                stamp = re.search(r"production-date\s+(\d{8})", lines[3]).group(1)
            for number, line in enumerate(lines[4:], 5):
                f = [line[:11].strip()] + line[11:].split(maxsplit=19)[:19]
                require(len(f) == 20 and re.fullmatch(r"\d{8}", f[3]),
                        f"Bad fields in {member} line {number}")
                year = int(f[3][:4])
                if glacier != "unteraar" and year not in (1997, 1998, 1999):
                    continue
                # Date quality, density, density quality, measurement quality/type.
                codes = tuple(int(f[i]) for i in (6, 12, 13, 15, 16))
                if codes != (1, 900, 1, 1, 1) or int(f[14]) >= 0:
                    require(glacier != "unteraar", "Unexpected Unteraar observation")
                    continue
                raw, we = int(f[11]), int(f[14])
                if glacier != "unteraar":
                    # Deduplicate by site and date pair for control counts.
                    control = (glacier, f[0], f[1], f[3], f[7], f[8])
                    require(controls.setdefault(control, (raw, we)) == (raw, we),
                            "Conflicting values at a control site")
                    continue
                key = (f[0], year)
                dates = [datetime.strptime(f[i], "%Y%m%d") for i in (1, 3)]
                require(key not in ua and dates[0].year == year - 1
                        and (dates[1] - dates[0]).days == float(f[5])
                        and f[18] == "45", f"Check key, period or reading error: {key}")
                meta = tuple(f[i] for i in (2, 4, 6, 7, 8, 9, 10, 12, 13, 15, 16, 18))
                ua[key] = Observation(f[1], f[3], float(f[5]), meta,
                                      raw, we, int(f[19]), int(f[17]))
    require(stamp and len(ua) == 109 and controls, "Unexpected sample")
    return stamp, ua, controls


def intermediate_control(path, table, annual_keys):
    """Look for the unmatched A.1 keys in r2021 only, with no identifier recoding."""
    with ZipFile(path) as archive:
        rows = archive.read("intermediate/unteraar_intermediate.dat").decode("latin-1").splitlines()
    matches, distinct = 0, set()
    for line in rows[4:]:
        f = line.split(maxsplit=15)
        key = (f[0], int(f[3][:4]))
        if key not in table or key in annual_keys:
            continue
        ref = table[key]
        if (f[1][4:], f[3][4:]) != (ref.start, ref.end):
            continue
        require(key not in distinct, "Duplicate intermediate key")
        distinct.add(key)
        matches += tuple(map(int, f[11:15])) == (ref.ice, 1000, 5, 10 * ref.ice)
    print(f"r2021 intermediate: {len(rows)-4} rows, {len(distinct)} A.1 matches, "
          f"{matches} with R=B, rho=1000, density quality 5, W=10B")
    require(matches == len(distinct) == 18, "Check the intermediate control")


def trunc(n, d):
    """Truncation towards zero for d > 0, without binary rounding."""
    return (1 if n >= 0 else -1) * (abs(n) // d)


def predicted_pair(y, b):
    """Empirical transformation of the published integer B, never fitted per stake."""
    h = trunc(100 * b, 9)
    if y <= 2021:
        return h, 10 * b
    if y <= 2023:
        return h, 9 * h
    return trunc(h, 10), trunc(9 * h, 10)


def release_stats(y, stamp, ua, controls, table, strict):
    """Count exact row predictions. No tolerance for the proposed integer identities."""
    matches = n_total = n_density = 0
    for key, row in ua.items():
        matches += (row.raw, row.we) == predicted_pair(y, table[key].ice)
        # Empirical test of an integer total using the *reported* water equivalent.
        # 0.20 = 10 x 2%, 0.015 = 1.5%; neither formula identifies the source code.
        d1000 = (200 if y <= 2021 else 15) * abs(row.we)
        n_total += row.error == isqrt(45000**2 + d1000**2) // 1000
        n_density += abs(1000 * row.density_error - d1000) <= 1000
    delta = [abs(9 * v.raw - v.we) for v in ua.values()]
    ctrl = [abs(9 * raw - we) for raw, we in controls.values()]
    w = [ua[key].we for key in strict]
    diff = [v - 9 * table[k].ice for v, k in zip(w, strict)]
    vs10 = Counter(v - 10 * table[k].ice for v, k in zip(w, strict))
    print(f"r{y} {stamp}  pair/E/D={matches}/{n_total}/{n_density}  "
          f"max|9R-W|={max(delta)} (<=10: {sum(x <= 10 for x in delta)})  "
          f"controls={len(controls)}, max={max(ctrl)}")
    print(f"  all: mean E={mean(r.error for r in ua.values()):.4f}   "
          f"same dates: mean W={mean(w):.4f}, mean(W-9B)={mean(diff):.4f}, "
          f"range=[{min(diff)}, {max(diff)}], W-10B in 0/+1: {vs10[0]}/{vs10[1]}")
    require(matches == n_total == n_density == len(ua), "Failed release identities")
    require(max(ctrl) <= 10, "Unexpected control residual")
    if y >= 2022:
        # Strict lower integer for 3|W|/200, testing equality separately.
        exact = [v for v in ua.values() if 3 * abs(v.we) % 200 == 0]
        n_strict = sum(v.density_error == (3 * abs(v.we) - 1) // 200 for v in ua.values())
        print(f"  D strictly below 0.015|W|, nearest integer: {n_strict}, "
              f"integer targets={len(exact)}")
        require(n_strict == len(ua), "Check strict lower-integer rule")


def sensitivity(table, strict, latest):
    """Compare measurement-period balances, not rates. All limits are deterministic."""
    expected = [9 * table[k].ice for k in strict]
    excess = 100 * (sum(latest[k].we for k in strict) / sum(expected) - 1)
    cross = [k for k in strict if table[k].start > table[k].end]
    diff = [latest[k].we - 9 * table[k].ice for k in cross]
    print(f"  mean magnitude excess={excess:.4f}% (ratio of means)")
    print(f"  start MMDD > end MMDD: n={len(cross)}, mean(W-9B)={mean(diff):.4f}, "
          f"range=[{min(diff)}, {max(diff)}]")
    for rho in (900, 917, 1000):
        # Work in hundredths of a mm w.e. for comparisons at an endpoint.
        residual = {k: abs(100 * latest[k].we - rho * table[k].ice) for k in strict}
        within = [k for k in strict if residual[k] <= rho * table[k].spread + 100]
        both = sum(residual[k] <= rho * table[k].spread + 100 * (latest[k].error + 1)
                   for k in strict)
        print(f"  rho={rho}: mean expected W={mean(table[k].ice*rho for k in strict)/100:.4f}, "
              f"min |difference|={min(residual.values())/100:.2f}, "
              f"within 10 mm={sum(d <= 1000 for d in residual.values())}, "
              f"within A.1 spread + 1 mm={len(within)}, also allowing E={both}")
        if rho == 900:
            print("  Within A.1 spread + 1 mm:", sorted(within))
    for year_length in (365, 365.25, 366):
        delta = [abs(latest[k].we - 9 * table[k].ice * year_length / latest[k].days)
                 for k in strict]
        print(f"  annualizing to {year_length} days: minimum |difference|={min(delta):.4f}")


def compare_errors(original):
    # Conditional comparison using r2021 W, without treating it as the true balance.
    est = [hypot(45, 0.02 * row.we) for row in original.values()]
    reported = [row.error for row in original.values()]
    factors = [x / y for x, y in zip(reported, est)]
    print(f"r2021, 109 rows: mean hypot(45, 0.02 W)={mean(est):.4f}, "
          f"ratio of means={mean(reported)/mean(est):.4f}, "
          f"row min/median/max={min(factors):.4f}/{median(factors):.4f}/{max(factors):.4f}")
    residual = Counter(v.density_error - (18 * abs(v.raw) // 100) for v in original.values())
    print("  D - trunc(0.02 * 9 * |R|) frequencies:", dict(sorted(residual.items())))
    ex = original["211", 1997]
    print(f"  211/1997: R={ex.raw}, 0.02 * 9 * |R|={18*abs(ex.raw)/100:.2f}, "
          f"D={ex.density_error}")


def precision_test(original):
    """Is the printed integer R necessary for predicting D? Test alternative precision.

    Work in nonnegative magnitudes. For x = 10 |W| / 9, nearest x with k decimal
    places is n / 10**k. Denominator 9 excludes ties. D* = 0.18 n / 10**k.
    """
    for k in range(5):
        scale = 10**k
        den = 100 * scale
        misses_e, misses_d = [], []
        for key, row in original.items():
            n = (10 * abs(row.we) * scale + 4) // 9
            d_num = 18 * n
            if d_num // den != row.density_error:
                misses_d.append(key)
            if isqrt((45 * den)**2 + d_num**2) // den != row.error:
                misses_e.append(key)
        print(f"  round x to {k} decimal places: D misses={len(misses_d)}, "
              f"E misses={misses_e}")
        require(not misses_d and misses_e == ([("211", 1999)] if k < 2 else []),
                "Check precision counterexample")

    # Bound distance of hypot(45, 0.2|W|) to an integer from below in 1e-4 mm.
    margins = []
    for key, row in original.items():
        require(row.we % 5 == 0, "Requires integer 0.2 W")
        t = isqrt((45**2 + (row.we // 5)**2) * 10**8) % 10000
        margins.append((min(t, 9999 - t), key))
    print("  Lower bound for gap to an integer (0.0001 mm), limiting key:", min(margins))
    require(min(margins)[0] >= 19, "Smaller integer gap than expected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download only missing inputs")
    args = parser.parse_args()
    table = table_a1(source(args, "bauder.pdf", BAUDER, PDF_HASH))
    archives = {}
    for y, digest in ZIP_HASH.items():
        name = f"massbalance_point_{y}_r{y}.zip"
        path = source(args, name, GLAMOS + name, digest)
        archives[y] = annual(path)
        if y == 2021:
            intermediate_control(path, table, archives[y][1].keys())

    _, base, ctrl = archives[2021]
    require(base.keys() <= table.keys(), "Missing stake/year in Table A.1")
    strict = [k for k, row in base.items() if
              (row.date0[4:], row.date1[4:]) == (table[k].start, table[k].end)]
    other = sorted(base.keys() - set(strict))
    mismatch = Counter((base[k].date0, table[k].start, base[k].date1, table[k].end)
                       for k in other)
    print("A.1 cells, matched, unmatched:", len(table), len(base), len(table) - len(base))
    print("Matched by end year:", sorted(Counter(y for _, y in base).items()))
    print("Same dates by end year:", sorted(Counter(y for _, y in strict).items()))
    print("Other stake/year keys:", other)
    print("Max|9R/10-W| in r2021, 109 rows:", max(abs(9*v.raw-10*v.we) for v in base.values())/10)
    print("Other dates (GLAMOS, A.1 MMDD, GLAMOS, A.1 MMDD):", dict(mismatch))
    print("Distinct control keys:", dict(sorted(Counter(k[0] for k in ctrl).items())))
    require(len(strict) == 98 and len(ctrl) == 49, "Check dates or control selection")

    def stable(row):
        return row.date0, row.date1, row.days, row.meta

    for y, (stamp, ua, controls) in archives.items():
        require(ua.keys() == base.keys() and all(stable(ua[k]) == stable(base[k]) for k in base),
                f"Changed key or metadata in r{y}")
        require(controls.keys() == ctrl.keys(), f"Control sample changed in r{y}")
        release_stats(y, stamp, ua, controls, table, strict)
    for group in [(2020, 2021), (2022, 2023), (2024, 2025, 2026)]:
        require(all(archives[y][1] == archives[group[0]][1] for y in group),
                f"Difference within group {group}")
    key = ("100", 1998)
    print("Example 100/1998:", table[key], "9B =", 9 * table[key].ice)
    for y in (2021, 2022, 2024):
        r = archives[y][1][key]
        print(f"  r{y} R,W,D,E: {r.raw}, {r.we}, {r.density_error}, {r.error}")
    # Constructed counterexample: preserve internal closure and change both fields.
    v = archives[2022][1][key]
    shifted = v.raw + 1, v.we + 9
    require(9 * shifted[0] == shifted[1] and shifted != predicted_pair(2022, table[key].ice),
            "External comparison missed a consistent synthetic shift")
    print(f"  synthetic shift {shifted}: 9R=W, rejected by A.1 prediction")
    print("r2024–r2026, same dates:")
    sensitivity(table, strict, archives[2024][1])
    compare_errors(base)
    precision_test(base)


if __name__ == "__main__":
    main()
