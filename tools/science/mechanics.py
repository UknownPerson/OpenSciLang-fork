"""Exact mechanics calculations with bounded JSON inputs and rational outputs.

Adapted from UknownPerson's tools/annular_average.py and beam_compliance.py
and UknownPerson and Ephemeral6's tools/plane_stress_invariant.py (Apache-2.0).
Source: Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b.
See docs/science/mechanics.md for units and changes.
"""
import re
from fractions import Fraction
from typing import NamedTuple


EXAMPLE = {
    "annular_average": {"radii_um": ["0", "1", "4"], "velocities_mm_s": ["5", "-3", "0"],
                        "wall_radius_um": "4", "phase_ids": [2, 2, 2]},
    "beam_compliance": {"span_mm": "8.8", "contact_width_mm": "3.4",
                        "edge_displacement_mm": "0.001404"},
    "plane_stress": {"kind": "cartesian", "first_mpa": "28.8", "second_mpa": "51.2",
                     "shear_mpa": "38.4"},
}


def _number(value):
    if type(value) is int and -10**64 < value < 10**64:
        return Fraction(value)
    if (type(value) is not str or len(value) > 64 or
            not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*|/[0-9]+)?|\.[0-9]+)", value)):
        raise ValueError("use an integer, fixed decimal or fraction (up to 64 characters)")
    try:
        return Fraction(value)
    except ZeroDivisionError:
        raise ValueError("zero denominator") from None


def _integer(value):
    if type(value) is str and len(value) <= 64 and re.fullmatch(r"[+-]?[0-9]+", value):
        return int(value)
    if type(value) is int and -10**64 < value < 10**64:
        return value
    raise ValueError("expected a bounded integer or integer string")


def annulus_numerator(r0, r1, u0, u1):
    """Six times the integral of r*u(r) over one linear segment."""
    r0, r1, u0, u1 = map(_integer, (r0, r1, u0, u1))
    if not 0 <= r0 < r1 <= 10**6 or max(abs(u0), abs(u1)) > 10**6:
        raise ValueError("require 0 <= r0 < r1 <= 1000000 µm and |u| <= 1000000 mm/s")
    return (r1 - r0) * ((2*r0 + r1)*u0 + (r0 + 2*r1)*u1)


def bulk_velocity(radii, velocities, *, wall_radius, phase_ids):
    """Signed area mean in mm/s for one axisymmetric no-slip profile."""
    if not all(type(seq) is list for seq in (radii, velocities, phase_ids)) or not (
            2 <= len(radii) == len(velocities) == len(phase_ids) <= 4096):
        raise ValueError("provide matching lists of 2 to 4096 radii, velocities and phase IDs")
    phase = _integer(phase_ids[0])
    if any(_integer(p) != phase for p in phase_ids):
        raise ValueError("all samples must share one phase")
    wall = _integer(wall_radius)
    if _integer(radii[0]) != 0 or _integer(radii[-1]) != wall or _integer(velocities[-1]) != 0:
        raise ValueError("require center and no-slip samples at the specified wall radius")
    total = sum(annulus_numerator(radii[i-1], radii[i], velocities[i-1], velocities[i])
                for i in range(1, len(radii)))
    return Fraction(total, 3 * wall**2)


class Coefficients(NamedTuple):
    three: Fraction
    four: Fraction
    distributed: Fraction
    edge: Fraction


def coefficients(span, contact_width):
    """Simply supported beam geometry factors C in mm³ for w = F*C/(E*I)."""
    length, width = _number(span), _number(contact_width)
    if not 0 <= width < length:
        raise ValueError("require 0 <= contact_width_mm < span_mm")
    a = (length - width) / 2
    three = length**3 / 48
    return Coefficients(
        three=three,
        four=a * (3 * length**2 - 4 * a**2) / 48,
        distributed=three - width**2 * (4 * length - width) / 384,
        edge=a**2 * (3 * length - 4 * a) / 12,
    )


def _annular(data):
    if data.keys() != {"radii_um", "velocities_mm_s", "wall_radius_um", "phase_ids"}:
        raise ValueError("expected radii_um, velocities_mm_s, wall_radius_um and phase_ids")
    mean = bulk_velocity(data["radii_um"], data["velocities_mm_s"],
                         wall_radius=data["wall_radius_um"], phase_ids=data["phase_ids"])
    return {"bulk_velocity_mm_s": str(mean)}


def _beam(data):
    if data.keys() - {"span_mm", "contact_width_mm", "edge_displacement_mm"}:
        raise ValueError("unexpected beam field")
    c = coefficients(data.get("span_mm"), data.get("contact_width_mm"))
    result = {"coefficients_mm3": {k: str(v) for k, v in c._asdict().items()},
              "three_over_four": str(c.three / c.four),
              "distributed_over_four": str(c.distributed / c.four),
              "midspan_over_edge": str(c.four / c.edge)}
    if "edge_displacement_mm" in data:
        edge = _number(data["edge_displacement_mm"])
        if edge < 0:
            raise ValueError("edge displacement magnitude must be nonnegative")
        result["midspan_displacement_mm"] = str(edge * c.four / c.edge)
    return result


def _stress(data):
    fields = {"kind", "first_mpa", "second_mpa"}
    x, y = _number(data.get("first_mpa")), _number(data.get("second_mpa"))
    if data.get("kind") == "principal" and data.keys() == fields and x >= y:
        shear = 0
    elif data.get("kind") == "cartesian" and data.keys() == fields | {"shear_mpa"}:
        shear = _number(data["shear_mpa"])
    else:
        raise ValueError("use ordered principal stresses or cartesian components with shear_mpa")
    return {"equivalent_squared_mpa2": str(x*x - x*y + y*y + 3*shear**2)}


def run(data: dict) -> dict:
    """Evaluate any nonempty subset of the three independent examples."""
    methods = {"annular_average": _annular, "beam_compliance": _beam, "plane_stress": _stress}
    if type(data) is not dict or not data or not data.keys() <= methods.keys():
        raise ValueError("expected annular_average, beam_compliance or plane_stress")
    if any(type(case) is not dict or len(case) > 4 for case in data.values()):
        raise ValueError("each calculation needs an object with at most four fields")
    return {name: methods[name](case) for name, case in data.items()}
