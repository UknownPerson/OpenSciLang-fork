"""JSON and witness tests with regressions adapted from tests/test_common_scale.py
by Ephemeral6 and UknownPerson (Apache-2.0, revision in docs/science/scale.md).
"""
import json
import unittest
from fractions import Fraction as F

from tools.science.scale import EXAMPLE, run


class ScaleTests(unittest.TestCase):
    def check_witness(self, data, result):
        self.assertTrue(result["compatible"])
        self.assertEqual(result["gap"], "0")
        scale = F(result["witness"]["scale"])
        self.assertLessEqual(F(result["lower"]), scale)
        self.assertLessEqual(scale, F(result["upper"]))
        rows = result["witness"]["rows"]
        self.assertEqual(len(rows), len(data["rows"]))
        for original, actual in zip(data["rows"], rows):
            self.assertEqual(actual[0], original[0])
            for printed, exact in zip(original[1:], actual[1:]):
                places = len(printed.partition(".")[2])
                self.assertLessEqual(abs(F(exact) - F(printed)) * 10**places, F(1, 2))
            v, f = map(F, actual[1:])
            if data.get("percent"):
                f = 1 + f / 100
            self.assertEqual(F(data.get("multiplier", 1)) * v, scale * f)

    def test_area_example(self):
        data = json.loads(json.dumps(EXAMPLE))
        result = run(data)
        self.assertEqual(data, EXAMPLE)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual((result["lower"], result["upper"]), ("79000/801", "81000/799"))
        self.assertEqual((result["lower_row"], result["upper_row"]), ("last", "last"))
        self.check_witness(data, result)

    def test_percentage_conflict(self):
        result = run({"percent": True, "rows": [["20min", "0.0084", "-71.4"], ["2h", "0.0078", "-71.4"]]})
        self.assertFalse(result["compatible"])
        self.assertIsNone(result["witness"])
        self.assertEqual((result["lower_row"], result["upper_row"]), ("20min", "2h"))
        self.assertEqual((result["lower"], result["upper"]), ("167/5730", "157/5710"))
        self.assertEqual(F(result["gap"]), F(167, 5730) - F(157, 5710))
        self.assertEqual([g["members"] for g in result["largest_groups"]], [["2h"], ["20min"]])

    def test_percentage_witness_preserves_units(self):
        data = {"percent": True, "multiplier": "0.5",
                "rows": [["降", "2.00", "-50.0"], ["升", "5.00", "+25.0"]]}
        self.check_witness(data, run(data))

    def test_closed_contact_and_first_tie(self):
        data = {"rows": [["a", "1", "2"], ["b", "2", "1"], ["c", "1", "2"]], "multiplier": "1/3"}
        result = run(data)
        self.assertEqual((result["lower"], result["upper"]), ("1/3", "1/3"))
        self.assertEqual((result["lower_row"], result["upper_row"]), ("b", "a"))
        self.assertEqual(result["largest_groups"][0]["members"], ["a", "b", "c"])
        self.check_witness(data, result)

    def test_all_largest_groups_in_scale_order(self):
        rows = [["right", "2", "1.0"], ["wide", "1", "1"], ["left", "1.0", "2"]]
        result = run({"rows": rows})
        self.assertEqual(result["bands"][1], {"label": "wide", "lower": "1/3", "upper": "3"})
        self.assertEqual((result["lower_row"], result["upper_row"]), ("right", "left"))
        self.assertEqual([(g["lower"], g["upper"], g["members"]) for g in result["largest_groups"]],
                         [("19/50", "7/10", ["wide", "left"]), ("10/7", "50/19", ["right", "wide"])])
        best, = run({"rows": rows + [["extra", "1.0", "2"]]})["largest_groups"]
        self.assertEqual(best["members"], ["wide", "left", "extra"])

    def test_trailing_zeros_resolve_sub_float_gap(self):
        one = "1.000000000000000000"
        other = ["b", "1.000000000000000003", one]
        self.assertTrue(run({"rows": [["a", "1", one], other]})["compatible"])
        result = run({"rows": [["a", one, one], other]})
        self.assertFalse(result["compatible"])
        self.assertGreater(F(result["gap"]), 0)

    def test_bad_structure_and_limits(self):
        row = ["a", "1", "1"]
        for data in (None, [], {}, {"rows": [], "unexpected": 1}, {"rows": []}, {"rows": [row, row]},
                     {"rows": [row[:2]]}, {"rows": ["abc"]}, {"rows": [row], "percent": 1},
                     {"rows": [row], "unit": "m"}, {"rows": [[str(i), "1", "1"] for i in range(257)]},
                     {"rows": [["x", "1", "-100.0"]], "percent": True}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                run(data)
        for label in (1, "", " ", "a\n", "\u202e", "\udfff", "x" * 65):
            with self.subTest(label=label), self.assertRaises(ValueError):
                run({"rows": [[label, "1", "1"]]})

    def test_unsafe_or_invalid_numbers(self):
        for bad in (True, 1.0, float("nan"), float("inf"), "NaN", "inf", "1e999999", "0", "-1", "9" * 65):
            with self.subTest(bad=bad):
                for row in (["a", bad, "1"], ["a", "1", bad]):
                    with self.assertRaises(ValueError):
                        run({"rows": [row]})
                with self.assertRaises(ValueError):
                    run({**EXAMPLE, "multiplier": bad})
        for bad in (0, 10**10000, "1/0", "1/00", "1/-2"):
            with self.assertRaises(ValueError):
                run({**EXAMPLE, "multiplier": bad})
        for bad in (1, "1/3", ".3", "3.", " 1"):
            with self.assertRaises(ValueError):
                run({"rows": [["a", bad, "1"]]})


if __name__ == "__main__":
    unittest.main()
