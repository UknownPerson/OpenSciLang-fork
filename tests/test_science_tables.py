"""Summary controls adapted from Feynman724's tests/test_table_arithmetic.py
in Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b (Apache-2.0).
"""
import json
import unittest
from fractions import Fraction as F

from tools.science.tables import EXAMPLE, run


class TableTests(unittest.TestCase):
    def test_sum_counterexample(self):
        result = run(json.loads(json.dumps(EXAMPLE)))
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertFalse(result["compatible"])
        self.assertEqual(result["center"], "7/2")
        self.assertEqual(result["reachable"], ["17/5", "18/5"])
        self.assertEqual(result["reported"], ["15/4", "77/20"])
        self.assertEqual(result["gap"], "3/20")
        self.assertIsNone(result["overlap"])
        self.assertIsNone(result["witness"])

    def test_mean_contact_and_trailing_zero(self):
        case = dict(mode="mean", values=["1.0", "2.0"], reported="1.6")
        result = run(case)
        self.assertTrue(result["compatible"])
        self.assertTrue(result["requires_tie"])
        self.assertEqual(result["overlap"], ["31/20", "31/20"])
        self.assertEqual(result["witness"], ["21/20", "41/20"])
        self.assertEqual(run(dict(case, reported="1.60"))["gap"], "9/200")

    def test_weighted_mean_controls(self):
        # Five periods, same exact durations as in the upstream regression test.
        case = dict(mode="weighted_mean", weights=[22, 22, 12, 3, 5])
        a = ["-0.05", "-0.05", "-0.21", "-0.64", "-0.38"]
        b = ["-0.04", "-0.03", "-0.17", "-0.54", "-0.32"]
        bad = run(dict(case, values=a, reported="-0.08"))
        self.assertEqual(F(bad["gap"]), F(822, 6400) - F(85, 1000))
        good = run(dict(case, values=b, reported="-0.11"))
        values = list(map(F, good["witness"]))
        for printed, value in zip(b, values):
            self.assertLessEqual(abs(F(printed) - value), F(1, 200))
        mean = sum(w * x for w, x in zip(case["weights"], values)) / 64
        self.assertLessEqual(abs(mean + F(11, 100)), F(1, 200))
        exact = run(dict(case, values=[1, 4], weights=["1/4", "0.5"], reported=3))
        self.assertEqual(exact["witness"], ["1", "4"])
        self.assertFalse(exact["requires_tie"])

    def test_signed_ratio_and_zero_witness(self):
        case = dict(mode="ratio", values=["1", "-2"], reported="-0.40")
        result = run(case)
        self.assertEqual(result["center"], "-1/2")
        self.assertEqual(result["reachable"], ["-1", "-1/5"])
        a, b = map(F, result["witness"])
        self.assertTrue(F(1, 2) <= a <= F(3, 2) and F(-5, 2) <= b <= F(-3, 2))
        self.assertEqual(a / b, F(-2, 5))
        zero = run(dict(case, values=["0", 2], reported=0))
        self.assertEqual(zero["witness"], ["0", "2"])

    def test_percent_exact_counts_and_change(self):
        case = dict(mode="percent", values=[1, 3], reported="33.3")
        self.assertEqual(run(case)["overlap"], ["100/3", "100/3"])
        self.assertFalse(run(case)["requires_tie"])
        self.assertEqual(run(dict(case, reported="33.4"))["gap"], "1/60")
        self.assertTrue(run(dict(case, values=["1", "3"], reported="33.4"))["compatible"])
        change = run(dict(mode="percent_change", values=[3, 4], reported="-25.0"))
        self.assertEqual(change["overlap"], ["-25", "-25"])
        self.assertEqual(change["witness"], ["3", "4"])

    def test_reject_bad_structure_and_numbers(self):
        for bad in (None, [], {}, {"mode": "mean"}, dict(EXAMPLE, other=1),
                    dict(EXAMPLE, mode=[]), dict(EXAMPLE, mode="median"),
                    dict(EXAMPLE, weights=None), dict(EXAMPLE, values=[]),
                    dict(EXAMPLE, values="12"), dict(EXAMPLE, values=[1] * 257),
                    dict(EXAMPLE, mode="ratio", values=[1])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run(bad)
        for bad in (True, None, {}, 1.5, float("nan"), float("inf"), "NaN", "-Infinity",
                    "1e9999999", "1/2", "2%", " 0", "0" * 65, 10**64):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    run(dict(EXAMPLE, values=[bad]))
                with self.assertRaises(ValueError):
                    run(dict(EXAMPLE, reported=bad))
        for denominator in (0, "0", "-0.00"):
            with self.assertRaises(ValueError):
                run(dict(mode="percent", values=[1, denominator], reported=0))

    def test_reject_bad_weights(self):
        big = [f"1/{n}" for n in (2**190, 3**120, 5**80)]
        for weights in (None, [1], [1, 0, 2], [1, -1, 2], [True, 1, 1], ["1/0", 1, 1],
                        [1.5, 1, 1], ["9" * 65, 1, 1], big):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                run(dict(mode="weighted_mean", values=[1, 2, 3], weights=weights, reported=2))


if __name__ == "__main__":
    unittest.main()
