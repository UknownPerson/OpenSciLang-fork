"""Independent enumeration and regressions from Ephemeral6's Apache-2.0 examples.

See docs/science/classification.md for the upstream revision and paths.
"""
import json
import unittest
from fractions import Fraction
from itertools import chain, product

from tools.science.classification import EXAMPLE, run


def _scores(matrix):
    sizes = list(map(sum, matrix))
    total = sum(sizes)
    hits = [row[i] for i, row in enumerate(matrix)]
    rows = []
    for hit, n, col in zip(hits, sizes, zip(*matrix)):
        p, r = Fraction(hit, sum(col) or 1), Fraction(hit, n)
        rows.append((p, r, 2*p*r/(p+r) if p+r else Fraction(0)))
    macro = [sum(v)/len(rows) for v in zip(*rows)]
    weighted = [sum(x*n for x, n in zip(v, sizes))/total for v in zip(*rows)]
    return [*rows, [Fraction(sum(hits), total)], macro, weighted]


def _tables(sizes):
    def rows(n):
        return [list(r) for r in product(range(n+1), repeat=len(sizes)) if sum(r) == n]

    for table in product(*map(rows, sizes)):
        yield list(table), _scores(table)


class ClassificationTests(unittest.TestCase):
    def test_example_and_summaries(self):
        report = ("\ufeff precision recall f1-score support\r\n" + EXAMPLE["report"]
                  + "\nmacro avg .88 .88 .87 40\nweighted avg .88 .88 .87 40")
        result = run(EXAMPLE)
        self.assertEqual(result, json.loads(json.dumps(result, allow_nan=False)))
        self.assertEqual(result["best"], [[18, 2], [3, 17]])
        self.assertEqual(result["count"], 1)
        # Accuracy is exactly 0.875, independent of rounding of other fields.
        self.assertEqual(run({"report": report.replace("accuracy 0.88", "accuracy 0.87")}), result)
        for old in ("accuracy 0.88", "macro avg .88", "weighted avg .88"):
            self.assertEqual(run({"report": report.replace(old, old[:-2]+"99")})["count"], 0)

    def test_exhaustive_reports(self):
        for sizes in ((3, 4), (1, 2, 2), (2, 2, 2)):
            tables = list(_tables(sizes))
            labels = list("ABC"[:len(sizes)]) + ["accuracy", "macro avg", "weighted avg"]
            for k, (_, scores) in enumerate(tables):
                scale = 10 if k % 2 else 1
                lines, units = [], []
                for label, values, n in zip(labels, scores, [*sizes, *([sum(sizes)]*3)]):
                    shown = [round(v*scale) for v in values]
                    units.extend(shown)
                    lines.append(" ".join([label, *(f"{s/scale:.{k%2}f}" for s in shown), str(n)]))
                result = run({"report": "\n".join(lines)})
                matches = [m for m, v in tables if all(
                    2*abs(q.numerator*scale-u*q.denominator) <= q.denominator
                    for q, u in zip(chain.from_iterable(v), units)
                )]
                self.assertEqual(result["count"], len(matches))
                for how, bound, example in ((min, "min", "best"), (max, "max", "worst")):
                    def errors(m):
                        return sum(sizes)-sum(row[i] for i, row in enumerate(m))

                    self.assertIn(result[example], matches)
                    self.assertEqual(errors(result[example]), how(map(errors, matches)))
                    self.assertEqual(result[bound+"_errors"], errors(result[example]))
                    for i, j in product(range(len(sizes)), repeat=2):
                        self.assertEqual(result[bound][i][j], how(m[i][j] for m in matches))

    def test_three_and_empty_prediction(self):
        for n, score in ((100, ".9000"), (10**9, ".900000000")):
            result = run({"report": "\n".join(f"{k} {score} {score} {score} {n}" for k in "ABC")})
            self.assertEqual(result["count"], n//10+1)
            self.assertEqual((result["min"][0][1], result["max"][0][1]), (0, n//10))
        text = "A 0.00 0.00 0.00 2\nB .50 1.00 .67 2\nC 1.00 1.00 1.00 1"
        self.assertEqual(run({"report": text})["best"], [[0, 2, 0], [0, 2, 0], [0, 0, 1]])
        self.assertEqual(run({"report": text, "mode": "exact"})["count"], 0)

    def test_contradictions_and_limits(self):
        text = "A .25 .25 .25 4\nB .50 .50 .50 2\nC .50 .50 .50 2"
        large = "A 1 1 1 1000000000\nB 1 1 1 1000000000"
        self.assertEqual(run({"report": large})["count"], 500_000_001**2)
        for report, count in [(text, 0), ("A 0 .1 0 3\nB 1 1 1 2", 0),
                              (large + "\naccuracy .90 2000000000", None),
                              ("A 1 1 1 1000\nB 1 1 1 1000\nC 1 1 1 1000", None)]:
            result = run({"report": report})
            self.assertEqual(result["status"], "unresolved" if count is None else "incompatible")
            self.assertEqual(result["count"], count)
            for key in ("min", "max", "min_errors", "max_errors", "best", "worst"):
                self.assertIsNone(result[key])

    def test_positive_gaps_and_precision(self):
        data = dict(n=100, precision="0.80", recall="80%")
        result = run(dict(data, correct=69))
        self.assertEqual((result["count"], result["distinct"]), (37, 18))
        self.assertEqual((result["min_correct"], result["max_correct"]), (66, 98))
        self.assertIsNone(result["witness"])
        ((tp, fn), (fp, tn)) = run(dict(data, correct=67))["witness"]
        self.assertEqual((tp+tn, fp+fn), (67, 33))
        self.assertEqual(run(dict(data, accuracy="69%"))["status"], "incompatible")
        self.assertEqual(run(dict(data, mode="exact"))["count"], 16)
        self.assertEqual(run(dict(data, precision=".8000", recall="80.00%"))["count"], 16)
        self.assertEqual(run(dict(data, actual="50"))["best"], [[40, 10], [10, 40]])

    def test_python_format_enumeration(self):
        groups = {}
        for n in range(1, 8):
            for matrix, ((p, r, _), _, (acc,), _, _) in _tables((n, 8-n)):
                key = (format(float(p), ".1f"), format(float(r), ".0%"), format(float(acc), ".2f"))
                groups.setdefault(key, []).append(matrix)
        for (p, r, acc), matrices in groups.items():
            result = run(dict(n="8", precision=p, recall=r, accuracy=acc, mode="python"))
            self.assertEqual(result["count"], len(matrices))
            self.assertIn(result["best"], matrices)

    def test_invalid(self):
        data = dict(n=10, precision=".8", recall="90%")
        for item in [None, [], {}, dict(data, mode="floor"), dict(data, extra=0),
                     dict(data, n=True), dict(data, n=10**100), dict(data, n=1_000_001),
                     dict(data, actual=10), dict(data, correct=-1), dict(data, report=""),
                     *(dict(data, recall=x) for x in (".1234567", "9"*5000, "1e1000", "101%",
                                                      float("inf"), float("nan"), 0.5, None)),
                     *({"report": x} for x in (None, "x"*16385, "A .1 .2 .3 1",
                        "A 1 1 1 1\nA 1 1 1 1", "A NaN 1 1 1\nB 1 1 1 2",
                        "A 1 1 1 1\nB 1 1 1 1000000001", EXAMPLE["report"]+"\naccuracy .88 40"))]:
            with self.assertRaises(ValueError):
                run(item)
