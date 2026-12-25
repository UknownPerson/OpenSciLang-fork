"""只回放工具自带的示例，用独立数值检查论文数据和对照。"""
import sys
import unittest
from fractions import Fraction
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import claims, replay  # noqa: E402
from lib import tr  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "tools" / "examples"


class ScienceExamples(unittest.TestCase):
    def replay_example(self, record):
        doc = claims.loads((EXAMPLES / record / "claim.json").read_bytes())
        report = replay.run(doc, doc["method"])
        rows = report["cases"]
        self.assertTrue(report["passed"], [row for row in rows if not row["passed"]])
        self.assertEqual({row["kind"] for row in rows}, {"example", "positive", "negative", "boundary", "invalid"})
        self.assertEqual(report["summary"]["detected"], len(doc["mutations"]), report["mutations"])
        witnesses = {frozenset(m["detected_by"]) for m in report["mutations"]}
        self.assertGreaterEqual(len(witnesses), 2, tr("需能区分至少两种错误", "Distinguish at least two faults"))
        return {row["name"]: row for row in rows}

    def test_transit_figure_9(self):
        rows = self.replay_example("transit-figure-9")
        figure = rows["figure-9"]
        counts = figure["inputs"]
        self.assertEqual(counts, dict(tn=149310, fp=463, fn=2475, tp=147752))
        accuracy = Fraction(counts["tp"] + counts["tn"], sum(counts.values()))
        self.assertEqual(round(100 * accuracy, 2), Fraction("99.02"))
        score = Fraction(figure["actual"])
        self.assertEqual(score, Fraction(2005427745, 2045449861))
        self.assertTrue(Fraction("0.98") <= score < Fraction("0.985"))
        for name, target in [("same-accuracy-matches-0.97", "0.97"), ("same-accuracy-misses-0.97", "0.9804")]:
            counts = rows[name]["inputs"]
            self.assertEqual(Fraction(counts["tp"] + counts["tn"], sum(counts.values())), Fraction("0.9902"))
            self.assertEqual(Fraction(rows[name]["actual"]), Fraction(target))
        self.assertEqual(rows["inverted"]["actual"], -1)

    def test_five_specimen_average(self):
        rows = self.replay_example("five-specimen-average")
        loads = (130912, 191930, 96843, 120940, 113679)
        full = rows["load-all-five"]
        self.assertEqual(full["inputs"], dict(s=sum(loads), n=5, m=122879))
        self.assertEqual(Fraction(sum(loads), 500), Fraction("1308.608"))
        self.assertIs(full["actual"], False)

        # 31 个非空子集。均值和印数各容许半格，扣除一格后换回 N。
        gaps = {group: (abs(Fraction(sum(group), n) - 122879) - 1) / 100
                for n in range(1, 6) for group in combinations(loads, n)}
        closest = min(gaps, key=gaps.get)
        self.assertEqual(closest, (loads[0], loads[4]))
        self.assertEqual(gaps[closest], Fraction("5.825"))
        self.assertEqual(rows["load-1-and-5"]["inputs"], dict(s=sum(closest), n=2, m=122879))
        self.assertIs(rows["load-1-and-5"]["actual"], False)
        self.assertEqual(rows["thickness-first-four"]["inputs"], dict(s=1105 + 1106 + 1104 + 1106, n=4, m=1105))
        self.assertIs(rows["thickness-first-four"]["actual"], True)
        self.assertEqual(rows["width-2-3"]["inputs"], dict(s=1627 + 1635, n=2, m=1632))
        self.assertIs(rows["width-2-3"]["actual"], True)

    def test_crab_pulses(self):
        rows = self.replay_example("crab-pulses-swapped-columns")
        half = Fraction(1, 200)
        for pulse in ("mp-asc-19", "mp-asc-1804", "mp-asc-26265", "mp-broadband-4777",
                      "mp-broadband-5483", "ip-asc-552", "ip-asc-13863", "ip-broadband-14956"):
            with self.subTest(pulse=pulse):
                printed, swapped = rows[pulse + "-printed"], rows[pulse + "-swapped"]
                p = printed["inputs"]
                self.assertEqual((p["low"], p["high"]), (704, 4032))
                self.assertEqual(swapped["inputs"], dict(p, c=p["b"], b=p["c"]))
                self.assertIs(swapped["actual"], True)
                self.assertIs(printed["actual"], pulse == "mp-asc-1804")
                x, y, r = (Fraction(p[k]) for k in ("c", "b", "r"))
                if not printed["actual"]:
                    # 即使两列 MHz 值也各允许半格，比值区间仍分离。
                    self.assertTrue((y + half) / (x - half) < r - half or (y - half) / (x + half) > r + half)
                if pulse == "mp-asc-19":
                    self.assertEqual(r, Fraction("0.71"))
                    self.assertEqual(x - y / 2, Fraction("299.945"))
                    self.assertEqual((y - x / 2, y + x / 2), (Fraction("905.06"), Fraction("1908.36")))
                if pulse == "mp-asc-26265":
                    self.assertEqual(x + y / 2, Fraction("4047.355"))


if __name__ == "__main__":
    unittest.main()
