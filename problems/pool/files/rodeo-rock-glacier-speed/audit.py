"""Independent checks of Stammler et al. (2026), TC 20, 2257-2277.
Python 3.9+ standard library. See the accompanying text for data credit.
The input CSVs are transcriptions, not unrounded tracking measurements.
"""
import argparse
import csv
from decimal import Decimal as D, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
YEARS = ("2019-2022", "2022-2023", "2023-2024", "2024-2025")
LIMIT, HALF, CENT = D("0.50"), D("0.005"), D("0.01")
NAMES = ("ElPaso", "DosLenguas", "ID9", "ID40")


def table(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as src:
        head, *rows = csv.reader(src)
    assert len({r[0] for r in rows}) == len(rows)
    assert all(len(r) == len(head) for r in rows)
    return head[1:], {r[0]: [D(x) if x else None for x in r[1:]] for r in rows}


def medians(rows):
    return [median(col) for col in zip(*rows)]


def fmt(values):
    return " ".join(map(str, values))


def high(values):
    return sum(v > LIMIT for v in values)


def count_stats(values):
    return [len(values), sum(x < LIMIT for x in values), values.count(LIMIT),
            high(values), sum(x >= D(".7") for x in values), median(values)]


def residuals():
    head, s = table("s2.csv")
    footer = s.pop("Median")
    assert head == list(YEARS) + ["Median"] and len(s) == 47
    assert all(0 <= v <= 1 for row in s.values() for v in row)
    t_head, t = table("t5.csv")
    ids = t_head[:-1]
    assert list(t) == list(YEARS) + ["Median"] and len(ids) == 9
    assert len(set(ids)) == 9 and set(ids) <= set(s)
    for j, col in enumerate(t.values()):
        assert col[:-1] == [s[k][j] for k in ids]
    sel = [s[k] for k in ids]
    assert medians(sel)[:4] == [t[y][-1] for y in YEARS]
    assert medians(s.values())[:4] == footer[:4]
    print("T5-S2 matching cells: 36 period + 9 temporal medians. Period checks: 8/8.")
    print("S2 gaps up to max ID:", fmt(k for k in range(1, 58) if f"ID{k}" not in s))
    print("scope period n <.5 =.5 >.5 >=.7 median")
    for label, records in [("T5", dict(zip(ids, sel))), ("S2", s)]:
        for name, col in zip(head, zip(*records.values())):
            print(label, name, fmt(count_stats(list(col))))
        low = min(records, key=lambda k: records[k][-1])
        top = max(records, key=lambda k: records[k][-1])
        print(label, "row range", low, records[low][-1], top, records[top][-1])
        seq = medians(records.values())[:4]
        print(label, "period medians", fmt(seq), "n above", high(seq))
        print(label, "printed >.50", fmt(k for k, v in records.items() if v[-1] > LIMIT))
        for shift, label2 in [(HALF, "nearest"), (CENT, "truncate")]:
            # Conservatively allow a full last place on the upper side for truncation.
            lo = 0 if shift == CENT else -HALF
            for group in (seq, [a[-1] for a in records.values()]):
                assert all(v + lo > LIMIT or v + shift <= LIMIT for v in group)
                assert max(group) + shift < D(".7")
            print(label, label2, "row/period high counts stable")
    diffs = {k: v[-1] - median(v[:4]) for k, v in s.items()}
    assert set(diffs.values()) <= {-HALF, D(0), HALF}
    print("printed minus recomputed row medians")
    for gap in (-HALF, D(0), HALF):
        keys = [k for k in s if diffs[k] == gap]
        print(gap, len(keys), fmt(keys))
    for rounding in [ROUND_HALF_UP, ROUND_FLOOR]:
        # One synthetic construction per display model. All four values in
        # a row move together. Keep a zero coefficient nonnegative.
        show = lambda x: x.quantize(CENT, rounding=rounding)
        witness = {}
        for k, v in s.items():
            d = diffs[k]
            if rounding == ROUND_HALF_UP:
                delta = D(".001") * ((d > 0) - (d < 0))
            else:
                delta = D(".006") if d > 0 else D(".001")
            w = [max(D(0), x + delta) for x in v[:4]]
            assert list(map(show, w)) == v[:4] and show(median(w)) == v[-1]
            witness[k] = w
        assert list(map(show, medians(witness.values()))) == footer[:4]
        assert list(map(show, medians([witness[k] for k in ids]))) == [t[y][-1] for y in YEARS]
        assert show(median(medians(witness.values()))) == footer[4]
        assert high([median(v) for v in witness.values()]) == 12
        print(rounding, "synthetic witness matches S2 and T5 (corner by periods)")
    rows = [v[:4] for v in s.values()]
    rowm = list(map(median, rows))
    print("row medians from four cells: >.5", high(rowm),
          "max low", max(x for x in rowm if x <= LIMIT),
          "min high", min(x for x in rowm if x > LIMIT))
    print("S2 corner printed", footer[-1], "period-first", median(footer[:4]),
          "ID-first printed", medians(s.values())[-1], "ID-first recomputed", median(rowm),
          "pooled", median([x for v in rows for x in v]))
    print("pooled cells n <.5 =.5 >.5 >=.7 median", fmt(count_stats([x for v in rows for x in v])))
    print("alternate row counts >.5 (mean, max, min, lower middle, upper middle)",
          fmt(high([fn(v) for v in rows]) for fn in
              (lambda a: sum(a) / 4, max, min, lambda a: sorted(a)[1], lambda a: sorted(a)[2])))
    print("T5 medians of three group medians",
          fmt(median(median(t[y][i:i+3]) for i in (0, 3, 6)) for y in YEARS))
    print("T5 period means", fmt(f"{sum(t[y][:-1]) / 9:.4f}" for y in YEARS))
    print("S2 period means", fmt(f"{sum(c) / len(c):.4f}" for c in zip(*rows)))
    # 57 is a hypothetical larger set, not a reclassification of missing rows.
    assert 57 - len(s) == 10 and high(rowm) == 12
    print("57 superset to reach 45/12: all 10 extra must be low")
    print("controls: 0.50 low by > rule, 0.51 high; T5 last period has five values >.50")
    assert high([D('.49'), D('.50'), D('.51')]) == 1
    assert high(t[YEARS[-1]][:-1]) == 5 and median(t[YEARS[-1]][:-1]) == D(".51")


def metrics(v, l):
    assert l > 0
    return v, v - l, v / l


def candidates(data, index, lower, upper):
    """Extrema by monotonicity in speed and positive LoD. Closed conservative box."""
    bounds = {k: (metrics(v + lower, l + upper)[index],
                  metrics(v + upper, l + lower)[index]) for k, (v, l) in data.items()}
    best_lower = max(a for a, b in bounds.values())
    return [k for k, (a, b) in bounds.items() if b >= best_lower], bounds


def speeds():
    head, t = table("t7.csv")
    assert list(t) == list(YEARS)
    assert head == [n + "_" + x for n in ("All",) + NAMES for x in ("HCh", "LoD")]
    # Independent control: Table 4, Rock Glaciers, HVe / LoD (magnitudes).
    ref = [("0.28", "0.16"), ("0.64", "0.52"), ("0.46", "0.17"), ("0.82", "0.61")]
    assert [t[y][:2] for y in YEARS] == [[D(v), D(l)] for v, l in ref]
    print("All RG T4 vs T7 8/8. V-L by period:", fmt(t[y][0] - t[y][1] for y in YEARS))
    for y, row in t.items():
        data = {k: tuple(row[2+i*2:4+i*2]) for i, k in enumerate(NAMES)}
        print(y, "V L V-L V/L")
        for k, (v, l) in data.items():
            a, delta, ratio = metrics(v, l)
            print(k, a, l, delta, f"{ratio:.6f}")
        for i, title in enumerate(["V", "V-L", "V/L"]):
            for name, lo, hi in [("nearest", -HALF, HALF), ("truncate", D(0), CENT)]:
                winners, b = candidates(data, i, lo, hi)
                print(title, name, "possible first:", fmt(winners))
                if y == "2023-2024" and name == "nearest":
                    print(" bounds", fmt(f"{k}[{p:.6f},{q:.6f}]" for k, (p, q) in b.items()))
                if y == "2023-2024":
                    assert set(winners) == [{"ID9"}, {"ID9", "DosLenguas"}, {"ID40"}][i]
                    if i < 2:
                        assert b["ID40"][1] < min(b[k][0] for k in NAMES if k != "ID40")
                if y == "2022-2023":
                    extended = dict(data, ID23=(D("1.16"), D("0.87")))  # p. 2265, prose only
                    ex, _ = candidates(extended, i, lo, hi)
                    print(" incl. ID23 from prose:", fmt(ex))
    # Negative control: higher speed need not imply higher excess or ratio.
    assert metrics(D("1.00"), D(".80"))[1:] < metrics(D(".80"), D(".20"))[1:]
    assert metrics(D(".80"), D(".20")) == (D(".80"), D(".60"), D(4))
    assert metrics(D("1.00"), D(".80"))[2] == D("1.25")
    print("control V/L: 1.00/0.80=1.25 < 0.80/0.20=4")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O, checks require assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("residuals", "speeds", "both"), nargs="?", default="both")
    part = parser.parse_args().part
    if part in ("residuals", "both"):
        residuals()
    if part in ("speeds", "both"):
        speeds()
