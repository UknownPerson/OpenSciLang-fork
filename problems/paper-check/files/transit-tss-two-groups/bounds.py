"""Check the equal-size splits from the JSON output of a strict TSS replay."""
import json
import sys
from fractions import Fraction


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def hundredths(value):
    # Round nonnegative scores half up, once, with no intermediate floats.
    return (200 * value.numerator + value.denominator) // (2 * value.denominator)


def main(report):
    require(report["id"] == "transit-tss-two-groups" and report["strict_passed"],
            "Expected a successful strict replay of transit-tss-two-groups")
    rows = {row["name"]: row for row in report["cases"]}

    def check_table(name):
        row = rows[name]
        counts = tuple(row["inputs"][key] for key in ("tn", "fp", "fn", "tp"))
        tn, fp, fn, tp = counts
        require(min(counts) >= 0 and tn + fp > 0 and fn + tp > 0, name)
        # Cross-product form, independent of the replay's two divisions.
        score = Fraction(tp * tn - fn * fp, (tp + fn) * (tn + fp))
        require(score == Fraction(row["actual"]), f"Score mismatch for {name}")
        return counts, score

    total, pooled = check_table("pooled")
    require(total == (149310, 463, 2475, 147752), "Figure 9 counts changed")
    require(hundredths(pooled) == 98, "Pooled TSS mismatch")
    size = sum(total) // 2
    positives = total[2] + total[3]
    offset = positives - size
    print(f"pooled: {pooled} = {float(pooled):.10f}")

    # At fixed p, put all FN in the smaller positive class and all FP
    # in the smaller negative class. Both placements fit for p >= 2475.
    def minimum(p):
        return 1 - (Fraction(total[2], p) + Fraction(total[1], p - offset)) / 2

    for name, p, target in (("near-097", 49000, 97), ("last-hit", 58795, 97),
                            ("first-miss", 58796, 98), ("swap-errors", 58795, 98)):
        a, left = check_table(name + "-a")
        b, right = check_table(name + "-b")
        require(sum(a) == sum(b) == size, f"Unequal sizes for {name}")
        require(tuple(x + y for x, y in zip(a, b)) == total, f"Wrong totals for {name}")
        require(a[2] + a[3] == p and p <= positives // 2, f"Wrong split for {name}")
        mean = (left + right) / 2
        require(hundredths(mean) == target, f"Unexpected display for {name}")
        if name == "swap-errors":
            require(mean > minimum(p), "Reallocating errors should increase the mean")
        else:
            require(mean == minimum(p), f"Minimum not attained for {name}")
        print(f"{name}: p={p}, mean={mean} = {float(mean):.10f}, rounded={target}/100")

    # Smaller p cannot affect maximality. Test every larger integer p.
    upper = positives // 2
    for p in range(58796, upper + 1):
        require(minimum(p) >= Fraction(39, 40), f"Lower bound failed at {p}")
    print(f"PASS: maximum p = 58795, excluded {58796}..{upper} ({upper - 58795} values)")


if __name__ == "__main__":
    main(json.load(sys.stdin.buffer))
