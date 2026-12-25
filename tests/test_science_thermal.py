"""Adapted from UknownPerson's test_thermoelectric_balance.py and test_borehole_trt.py
(Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b, Apache-2.0).
Tests the bounded JSON interface and independent numerical controls.
"""
import json
import unittest
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction

from tools.science.thermal import EXAMPLE, run


TE, TRT = "thermoelectric_balance", "borehole_trt"
DIRECT = {"P_W": 4000, "H_m": 100, "k_K_per_ln": "1.216"}


def example(name, **changes):
    return run({name: dict(EXAMPLE[name], **changes)})[name]


class ThermalTests(unittest.TestCase):
    def test_json_and_independent_models(self):
        data = json.loads(json.dumps(EXAMPLE))
        result = run(data)
        self.assertEqual(data, EXAMPLE)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)),
                         {TE: example(TE), TRT: example(TRT)})
        for bad in (None, [], {}, {"other": {}}, {TE: []}, {TE: {}}, {TRT: {}},
                    {TRT: dict(DIRECT, unknown=1)}):
            with self.subTest(data=bad), self.assertRaises(ValueError):
                run(bad)

    def test_balance_and_matched_load(self):
        self.assertEqual(example(TE), {
            "current_A": "2/3", "hot_mW": "31000/9", "cold_mW": "29000/9",
            "power_mW": "2000/9", "efficiency": "2/31", "maximum_power_gap_mW": "250/9",
        })
        matched = example(TE, RL_mOhm="1000")
        self.assertEqual((matched["power_mW"], matched["maximum_power_gap_mW"]), ("250", "0"))
        for load in (1, 499, 1000):
            row = {k: Fraction(v) for k, v in example(TE, RL_mOhm=load, K_mW_per_K=0).items()}
            self.assertEqual(row["hot_mW"] - row["cold_mW"], row["power_mW"])
            self.assertEqual(row["efficiency"], row["power_mW"] / row["hot_mW"])
            self.assertTrue(0 < row["efficiency"] < Fraction(1, 4))
            self.assertEqual(row["maximum_power_gap_mW"], 250 * Fraction(1000-load, 1000+load)**2)

    def test_balance_domain(self):
        for field, value in [("ideal_contact", 1), ("ideal_contact", False), ("scale_tag", "SI"),
                             ("temperature_tag", "C"), ("Th_K", 300), ("Tc_K", 0), ("Th_K", 1001),
                             ("R_mOhm", 0), ("RL_mOhm", 0), ("alpha_mV_per_K", False),
                             ("K_mW_per_K", -1), ("RL_mOhm", "2.5"), ("Th_K", "1" * 10000)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                example(TE, **{field: value})

    def test_direct_and_scaled_coefficient(self):
        scaled = {"P_mW": 4000000, "H_mm": 100000, "k_microK_per_ln": 1216000}
        row = run({TRT: DIRECT})[TRT]
        self.assertEqual(run({TRT: scaled})[TRT], row)
        self.assertEqual(row["four_pi_lambda_W_per_m_K"], "625/19")
        self.assertTrue(Decimal("2.61767998") < Decimal(row["lambda_W_per_m_K"]) < Decimal("2.61767999"))
        for change in ({"P_mW": 0}, {"H_mm": 1000001}, {"k_microK_per_ln": 10**9 + 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                run({TRT: dict(scaled, **change)})

    def test_power_is_mean_of_products(self):
        samples = [[10, ".001", 4000, 1000, 1], [20, ".002", 4000, 1000, 3]]
        result = run({TRT: {"power_samples": samples, "H_m": 100, "k_K_per_ln": 2}})[TRT]
        self.assertEqual(result["P_W"], "14000")  # (4000 + 24000) / 2
        self.assertEqual(result["four_pi_lambda_W_per_m_K"], "70")

    def test_natural_log_and_inclusive_window(self):
        row = example(TRT)
        self.assertEqual((row["P_W"], row["fit_count"]), ("4000", 3))
        with localcontext() as ctx:
            ctx.prec = 55
            self.assertLess(abs(Decimal(row["k_K_per_ln"]) - 2 / Decimal(2).ln()), Decimal("1e-48"))
            self.assertTrue(Decimal("1.10317") < Decimal(row["lambda_W_per_m_K"]) < Decimal("1.10318"))
            # x in log2 steps is [0,1,3]. Fitting all three points gives 3/2 per step.
            irregular = example(TRT, fit_end_s=800, temperature_samples=[[100, 20], [200, 24], [800, 25]])
            self.assertLess(abs(Decimal(irregular["k_K_per_ln"]) * Decimal(2).ln() - Decimal("1.5")),
                            Decimal("1e-48"))
        shifted = [[50, 999], [100, "293.15"], [200, "295.15"], [400, "297.15"], [800, -999]]
        with localcontext() as ctx:
            ctx.prec = 3
            ctx.traps[Inexact] = True
            self.assertEqual(row, example(TRT, t_ref_s=60, temperature_samples=shifted))

    def test_bad_samples_and_window(self):
        a, b = EXAMPLE[TRT]["power_samples"]
        for samples in [[a], [a, a], [a, b, [350, *b[1:]]], [a, b[:4]], [a, [200, 1, 1, 1, -1]],
                        [[1, 1, 1, 1, 0], [2, 1, 1, 1, 0]], [a] * 1025]:
            with self.subTest(size=len(samples)), self.assertRaises(ValueError):
                example(TRT, power_samples=samples)
        for samples in [[[0, 1], [200, 2]], [[200, 1], [100, 2]], [[100, 2], [200, 1]],
                        [[100, 1], [200, 1]], [[100, 1], [200, 2], [400, 1]], [None, None]]:
            with self.subTest(samples=samples), self.assertRaises(ValueError):
                example(TRT, temperature_samples=samples)
        for change in ({"fit_start_s": "99.999"}, {"fit_end_s": 101}, {"radius_m": ".1"},
                       {"diffusivity_m2_s": 0}, {"t_ref_s": 0}, {"P_W": 4000}, {"k_K_per_ln": 2}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                example(TRT, **change)

    def test_reject_invalid_scalars(self):
        for value in (None, [], True, 1.0, float("nan"), float("inf"), "-Infinity", "NaN",
                      "1e999999", "1/0", " 3", "1" * 10000, 10**18, ".0000000000000000001", 0, -1):
            with self.assertRaises(ValueError):
                run({TRT: dict(DIRECT, k_K_per_ln=value)})


if __name__ == "__main__":
    unittest.main()
