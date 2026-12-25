"""Controls adapted from tests/test_fractional_wave.py by ExamineeRedBamboo,
Ephemeral6 and UknownPerson in Ephemeral6/OpenSciLang (Apache-2.0),
dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b.
"""
import json
import math
import unittest
from fractions import Fraction

from tools.science.wave import EXAMPLE, run


class WaveTests(unittest.TestCase):
    def test_quadratic_at_nonunit_step(self):
        result = run(json.loads(json.dumps(EXAMPLE)))
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertAlmostEqual(result["full"], 4 / math.sqrt(math.pi), places=14)
        self.assertAlmostEqual(result["truncated"], 2 / math.sqrt(math.pi), places=14)
        self.assertAlmostEqual(result["error_bound"], result["abs_error"], places=14)
        self.assertTrue(result["bound_holds"])
        self.assertEqual(result["half_order"]["exact_relative_error"], "1/2")
        self.assertEqual(result["half_order"]["truncation_upper"], "57/50")
        other = run(dict(EXAMPLE, nu="1.75"))
        self.assertNotIn("half_order", other)
        self.assertAlmostEqual(other["relative_error"], 1 - 1/math.sqrt(2), places=14)

    def test_signed_dropped_impulse_and_zero_full(self):
        result = run(dict(EXAMPLE, h=1, d2_history=[-1, 0, 0, 0, 0]))
        self.assertEqual(result["truncated"], 0)
        self.assertAlmostEqual(result["truncation_error"], -2*(math.sqrt(5)-2)/math.sqrt(math.pi))
        self.assertEqual(result["relative_error"], 1)
        self.assertIsNone(result["half_order"]["exact_relative_error"])
        zero = run(dict(EXAMPLE, window=1, d2_history=[0, "0.00"]))
        self.assertIsNone(zero["relative_error"])
        self.assertIsNone(zero["half_order"]["exact_relative_error"])
        self.assertEqual(zero["half_order"]["quantized_error_upper"], "0")

    def test_tail_survives_cancellation_and_order_near_two(self):
        result = run(dict(EXAMPLE, window=1, h=1, d2_history=["2.7", 10**20]))
        self.assertEqual(result["full"], result["truncated"])
        self.assertAlmostEqual(result["abs_error"], 5.4 / (math.sqrt(math.pi)*(1+math.sqrt(2))), places=14)
        near = run(dict(EXAMPLE, window=2, nu="1.99999999999999999999", d2_history=[10**20, 0, 0]))
        for field in ("truncation_error", "error_bound"):
            self.assertAlmostEqual(near[field], math.log(1.5), places=14)

    def test_full_window_does_not_remove_quadrature_error(self):
        # g(t) = t³/6, right endpoint g''(j) = j. Compare to the continuous integral.
        result = run(dict(EXAMPLE, h=1, d2_history=[1, 2, 3, 4]))
        self.assertEqual(result["abs_error"], 0)
        self.assertGreater(result["full"], 32 / (3 * math.sqrt(math.pi)))
        for n in (1, 3, 5):
            result = run(dict(EXAMPLE, window=n, d2_history=[1]*n))
            self.assertEqual(result["half_order"]["outward_tail_upper"], 0)
            self.assertEqual(result["half_order"]["exact_scaled_tail"], 0)

    def test_integer_rounding_collapse(self):
        result = run(dict(EXAMPLE, h=1, window=2500, d2_history=[1]*10000))
        half = result["half_order"]
        self.assertEqual(half["naive_floor_tail_sum"], 0)
        self.assertEqual(half["exact_scaled_tail"], 5000)
        self.assertEqual(half["outward_tail_upper"], 5000)
        self.assertAlmostEqual(result["abs_error"], 100 / math.sqrt(math.pi), places=11)

    def test_prefactor_across_pi_over_four(self):
        # These decimals straddle pi/4 but have the same binary64 representation.
        prefix = "0.78539816339744830961566084581987572104929234984377"
        for digit, expected in [("6", 1), ("7", 2)]:
            case = dict(EXAMPLE, window=1, scale=1, d2_history=[1], h=prefix+digit)
            self.assertEqual(run(case)["half_order"]["prefactor_ceiling"], expected)

    def test_prefactor_rounding_matters_even_with_full_memory(self):
        half = run(dict(EXAMPLE, window=1, h="0.000001", d2_history=[1]))["half_order"]
        self.assertEqual(half["truncation_upper"], "0")
        self.assertEqual(half["quantized_truncated"], "1/100")
        self.assertEqual(half["quantized_error_upper"], "101/10000")
        error = 0.01 - 0.002 / math.sqrt(math.pi)
        self.assertGreater(error, 1/10000)  # The weight rounding allowance alone fails.
        self.assertLess(error, 101/10000)

    def test_mixed_sign_quantization(self):
        history = [5, -3, 7, 2, -4, 6]
        for scale in (1, 7, 1000, 10**9):
            result = run(dict(EXAMPLE, window=3, scale=scale, d2_history=history))
            half = result["half_order"]
            exact = scale * (math.sqrt(6) - math.sqrt(3))
            self.assertAlmostEqual(half["scaled_tail"]/scale, exact/scale)
            self.assertTrue(0 <= half["outward_tail_upper"] - exact < 2)
            self.assertIsNone(half["exact_scaled_tail"])
            self.assertLess(result["abs_error"], result["error_bound"])
            self.assertLessEqual(result["abs_error"], Fraction(half["truncation_upper"]))
            error = abs(result["full"] - Fraction(half["quantized_truncated"]))
            self.assertLessEqual(error, Fraction(half["quantized_error_upper"]))

    def test_reject_invalid_inputs(self):
        for field, values in {
            "nu": [1, "2", "0.1", 1.5, "NaN", True, None, "1e300"],
            "h": [-1, "0", float("inf"), "1"*65, " 2", 10**64],
            "window": [0, -1, 17, True, "4"],
            "scale": [0, 10**9+1, False, "1"],
            "d2_history": [[], "1234", [1]*10001, [0]*3+[True], [float("nan")]*4, ["1e9999"]*4],
        }.items():
            for value in values:
                with self.subTest(field=field), self.assertRaises(ValueError):
                    run({**EXAMPLE, field: value})
        for case in (None, [], {}, dict(EXAMPLE, x=1), dict(EXAMPLE, nu="1.25", scale=1)):
            with self.assertRaises(ValueError):
                run(case)


if __name__ == "__main__":
    unittest.main()
