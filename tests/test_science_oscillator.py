"""Checks adapted from UknownPerson and Ephemeral6's test_oscillator_observer.py
and test_sh_plate_cutoff.py (Apache-2.0, revision in docs/science/oscillator.md).
"""
import json
import math
import unittest

from tools.science.oscillator import EXAMPLE, run


def observe(samples, **kw):
    case = dict(phase_zero=0, drive_hz=1, amplitude_n=1, windows=1, samples=samples)
    return run({"oscillator_observer": {**case, **kw}})["oscillator_observer"]


def synthetic(response, fs=512):
    samples = [[f"{i}/{fs}", format(response(math.tau * 9 * (i / fs - .017)), ".17f")]
               for i in range(fs // 2 + 1)]
    return observe(samples, phase_zero=".017", drive_hz=9, amplitude_n="1.3", windows=4)


def plate(f, n=1, d=".004", **source):
    case = dict(frequency_hz=f, total_thickness_m=d, mode=n, **source)
    return run({"sh_plate_cutoff": case})["sh_plate_cutoff"]


class ObserverTests(unittest.TestCase):
    def test_example_and_reference(self):
        data = json.loads(json.dumps(EXAMPLE))
        result = run(data)
        self.assertEqual(data, EXAMPLE)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(result["sh_plate_cutoff"]["regime"], "cutoff")
        obs = result["oscillator_observer"]
        self.assertEqual(obs["cycle_integrals_j"], [.004])
        self.assertIsNone(obs["largest_adjacent_difference_j"])
        self.assertAlmostEqual(obs["fundamental_integral_j"], .002 * math.pi)
        self.assertAlmostEqual(obs["residuals_j"][0], .004 - .002 * math.pi)

    def test_signed_open_path_and_zero(self):
        # Direct trapezoids with forces 0, 1, -1, 0 and distinct endpoint displacements.
        for sign in (1, -1, 0):
            rows = [[t, f"{sign*z}/1000"] for t, z in zip([0, ".25", ".75", 1], [3, 1, -2, 1])]
            self.assertAlmostEqual(observe(rows)["cycle_integrals_j"][0], sign * .0025)

    def test_interpolate_both_edges_at_large_offsets(self):
        # Relative times -1/4, 1/4, 3/4, 5/4 give boundary displacements 3 and 0.
        base = 10**20
        rows = [[f"{4*base+i}/4", base+z] for i, z in [(-1, 4), (1, 2), (3, -2), (5, 2)]]
        self.assertEqual(observe(rows, phase_zero=base)["cycle_integrals_j"], [1.5])

    def test_off_grid_refinement(self):
        def signal(x):
            return .002 * math.cos(x) + .001 * math.sin(2*x)
        exact = math.pi * 1.3 * .002
        errors = [max(abs(v - exact) for v in synthetic(signal, fs)["cycle_integrals_j"])
                  for fs in (512, 1024)]
        self.assertLess(errors[0], 3e-5)
        self.assertLess(errors[1], errors[0] / 2)

    def test_half_frequency_can_be_invisible(self):
        a = synthetic(lambda x: .001 * math.sin(x/2))
        b = synthetic(lambda x: .001 * math.cos(x/2))
        for i, v in enumerate(a["cycle_integrals_j"]):
            self.assertAlmostEqual(v, (-1)**(i+1) * 4 * 1.3 * .001 / 3, delta=3e-5)
        self.assertAlmostEqual(a["largest_adjacent_difference_j"], 8 * 1.3 * .001 / 3, delta=6e-5)
        self.assertLess(b["largest_adjacent_difference_j"], 3e-5)

    def test_reject_uncovered_empty_and_malformed_windows(self):
        for rows in ([[0, 0], [".2", 0], [".8", 0]], [[0, 0], [0, 0], [1, 0]],
                     [[0, 0], [2, 0], [1, 0]], [[0, 0], [1], [2, 0]], [[0, 0]] * 4097):
            with self.assertRaises(ValueError):
                observe(rows)
        with self.assertRaises(ValueError):
            observe([[0, 0], [".5", 1], [1, 0], [2, 0]], windows=2)
        for kw in ({"drive_hz": 0}, {"amplitude_n": -1}, {"windows": True}, {"windows": 10**12}):
            with self.assertRaises(ValueError):
                observe([[0, 0], [".5", 0], [1, 0]], **kw)

    def test_invalid_json_fields_and_numbers(self):
        for data in (None, {}, {"unknown": {}}, {"sh_plate_cutoff": []}, {"oscillator_observer": {}}):
            with self.assertRaises(ValueError):
                run(data)
        for bad in (True, 1.0, float("inf"), float("nan"), "nan", "1e999999", "1/0", "9"*33, 10**5000):
            with self.assertRaises(ValueError):
                observe([[0, 0], [".5", bad], [1, 0]])
            with self.assertRaises(ValueError):
                plate(1, shear_speed_sq_m2_s2=bad)


class PlateTests(unittest.TestCase):
    def test_one_hertz_and_thickness_controls(self):
        for f, regime, q in [(199999, "evanescent", "-399999/2560000"), (200000, "cutoff", "0"),
                             (200001, "propagating", "400001/2560000")]:
            result = plate(f, shear_speed_sq_m2_s2=1600**2)
            self.assertEqual((result["regime"], result["k_over_2pi_squared_per_m2"]), (regime, q))
            self.assertEqual(result["wavelength_squared_m2"], "2560000/400001" if f > 200000 else None)
        self.assertEqual(plate(200001, d=".002", shear_speed_sq_m2_s2=1600**2)["regime"], "evanescent")

    def test_rod_and_elastic_inputs(self):
        rod = plate("383588.133", length_m=".73660", fundamental_hz="2083.02")
        self.assertEqual(rod["regime"], "cutoff")
        material = plate(10000, n=0, young_pa=27000000000, poisson="1/4", density_kg_m3=2700)
        self.assertEqual(material["shear_speed_sq_m2_s2"], "4000000")
        self.assertEqual(material["wavelength_squared_m2"], "1/25")

    def test_interval_straddling_cutoff_below_float_resolution(self):
        low, high = "2249999.999999999999", "2250000.000000000001"
        for upper, expected in [(high, ["evanescent", "cutoff", "propagating"]), (2250000, ["cutoff", "propagating"])]:
            result = plate(300000, n=2, d=".005", shear_speed_sq_bounds=[low, upper])
            self.assertEqual(result["possible_regimes"], expected)

    def test_invalid_plate(self):
        for kw in ({"d": 0}, {"n": -1}, {"n": True}, {"unknown": 0}, {"shear_speed_sq_bounds": [1, 2]}):
            with self.assertRaises(ValueError):
                plate(1, shear_speed_sq_m2_s2=1, **kw)
        for bounds in ([2, 1], [0, 1], [1], "12"):
            with self.assertRaises(ValueError):
                plate(1, n=0, shear_speed_sq_bounds=bounds)
        with self.assertRaises(ValueError):
            plate(1, young_pa=1, poisson=".5", density_kg_m3=1)


if __name__ == "__main__":
    unittest.main()
