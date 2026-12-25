"""JSON and independent exact checks for the adapted mechanics examples.

Cases from UknownPerson and Ephemeral6, OpenSciLang (Apache-2.0).
See docs/science/mechanics.md for the source revision and file credits.
"""
import json
import unittest
from fractions import Fraction as Q

from tools.science.mechanics import EXAMPLE, annulus_numerator, bulk_velocity, coefficients, run


class MechanicsTests(unittest.TestCase):
    def test_example(self):
        data = json.loads(json.dumps(EXAMPLE))
        result = run(data)
        self.assertEqual(data, EXAMPLE)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(result["annular_average"]["bulk_velocity_mm_s"], "-55/48")
        beam = result["beam_compliance"]
        self.assertEqual(beam["midspan_displacement_mm"], "1693/1000000")
        self.assertEqual(beam["midspan_over_edge"], "1693/1404")
        self.assertEqual(beam["three_over_four"], "170368/137133")
        self.assertEqual(beam["distributed_over_four"], "635521/548532")
        self.assertEqual(result["plane_stress"]["equivalent_squared_mpa2"], "6400")

    def test_annuli_by_antiderivative(self):
        for radii, speeds in [([0, 17, 18, 503], [-17, 11, -31, 0]),
                              ([0, 999999, 1000000], [1000000, -1000000, 0])]:
            total = Q(0)
            for a, b, u, v in zip(radii, radii[1:], speeds, speeds[1:]):
                slope = Q(v - u, b - a)
                area = slope * (b**3 - a**3) / 3 + (u - slope*a) * (b**2 - a**2) / 2
                self.assertEqual(annulus_numerator(a, b, u, v), 6 * area)
                total += area
            mean = bulk_velocity(radii, speeds, wall_radius=radii[-1], phase_ids=[5]*len(radii))
            self.assertEqual(mean, 2 * total / radii[-1]**2)

    def test_cancellation_and_refinement(self):
        for middle, expected in [(1, 1), (-1, 0)]:
            self.assertEqual(bulk_velocity([0, 1, 2], [6, middle, 0], wall_radius=2,
                                           phase_ids=[7]*3), expected)
        for inserted, expected in [(-2, Q(-55, 48)), (-1, Q(-17, 24))]:
            self.assertEqual(bulk_velocity([0, 1, 2, 4], [5, -3, inserted, 0],
                                           wall_radius=4, phase_ids=[2]*4), expected)

    def test_beam_by_point_load_influence(self):
        # Green's function at x for a unit load at t on a simply supported span.
        length = Q(44, 5)
        center = length / 2

        def response(x, t):
            left, right = min(x, t), length - max(x, t)
            return left * right * (length**2 - left**2 - right**2) / (6 * length)

        for width in ("0", "1/1000", "3.4", "8.799"):
            a = center - Q(width) / 2
            c = coefficients("8.8", width)
            self.assertEqual(c.three, response(center, center))
            self.assertEqual(c.four, response(center, a))
            self.assertEqual(c.edge, (response(a, a) + response(a, length - a)) / 2)
            # Simpson's average is exact on the cubic half of the contact interval.
            values = [response(center, t) for t in (a, (a + center)/2, center)]
            self.assertEqual(c.distributed, (values[0] + 4*values[1] + values[2]) / 6)

    def test_beam_geometry_only(self):
        result = run({"beam_compliance": {"span_mm": 6, "contact_width_mm": 2}})
        self.assertEqual(result["beam_compliance"]["coefficients_mm3"], {
            "three": "9/2", "four": "23/6", "distributed": "205/48", "edge": "10/3"})
        self.assertNotIn("midspan_displacement_mm", result["beam_compliance"])
        self.assertEqual(coefficients(3, 0), (Q(9, 16),)*4)

    def test_plane_stress_rotation(self):
        for p, q in ((80, -40), (60, -60), (0, -80)):
            pair = dict(kind="principal", first_mpa=p, second_mpa=q)
            expected = {"plane_stress": {"equivalent_squared_mpa2": str((p+q)**2 - 3*p*q)}}
            self.assertEqual(run({"plane_stress": pair}), expected)
            for shear in ((p-q)//2, (q-p)//2):
                mean = (p+q)//2
                rotated = dict(kind="cartesian", first_mpa=mean, second_mpa=mean, shear_mpa=shear)
                self.assertEqual(run({"plane_stress": rotated}), expected)

    def test_invalid_profiles(self):
        for patch in [
            dict(radii_um=[1, 2, 4]), dict(radii_um=[0, 4, 4]), dict(radii_um=[0, 5, 4]),
            dict(radii_um=[0, 1, 1000001], wall_radius_um=1000001), dict(wall_radius_um=5),
            dict(velocities_mm_s=[1, 0, 1]), dict(velocities_mm_s=[1, -1000001, 0]),
            dict(phase_ids=[2, 3, 2]), dict(phase_ids=[2, True, 2]), dict(phase_ids=[2]),
            dict(radii_um="014"), dict(velocities_mm_s=[1, "0.5", 0]), dict(wall_radius_um=4.0),
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                run({"annular_average": {**EXAMPLE["annular_average"], **patch}})
        with self.assertRaises(ValueError):
            bulk_velocity(list(range(4097)), [0]*4097, wall_radius=4096, phase_ids=[0]*4097)

    def test_invalid_geometry_or_numbers(self):
        for value in (0, -1, "3.4", True, 5.0, None, [], {}, float("nan"), float("inf"),
                      "NaN", "-Infinity", "1/0", "1e999999999", "1_0", "9"*65, 10**64):
            with self.subTest(value=value), self.assertRaises(ValueError):
                run({"beam_compliance": dict(EXAMPLE["beam_compliance"], span_mm=value)})
        for patch in (dict(contact_width_mm=-1), dict(edge_displacement_mm=-1), dict(force=1)):
            with self.assertRaises(ValueError):
                run({"beam_compliance": {**EXAMPLE["beam_compliance"], **patch}})

    def test_invalid_shapes_and_stress_labels(self):
        for data in (None, [], {}, {"other": {}}, {"beam_compliance": []}, {"annular_average": {}}):
            with self.assertRaises(ValueError):
                run(data)
        pair = dict(kind="principal", first_mpa=80, second_mpa=0)
        for case in (dict(pair, first_mpa=-1), dict(pair, shear_mpa=0), dict(pair, kind="cartesian"),
                     dict(pair, kind="max_shear"), dict(pair, first_mpa="1e1000000")):
            with self.assertRaises(ValueError):
                run({"plane_stress": case})


if __name__ == "__main__":
    unittest.main()
