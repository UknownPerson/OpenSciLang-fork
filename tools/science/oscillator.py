"""Drive-aligned displacement integrals and ideal SH plate modes.

Adapted from tools/oscillator_observer.py and tools/sh_plate_cutoff.py by
UknownPerson and Ephemeral6 (Apache-2.0), Ephemeral6/OpenSciLang at
dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b. Adds bounded JSON inputs, exact
phase alignment and reference residuals. See docs/science/oscillator.md.
"""
import math
import re
from bisect import bisect_left, bisect_right
from fractions import Fraction


EXAMPLE = {
    "oscillator_observer": {
        "phase_zero": 0, "drive_hz": 1, "amplitude_n": 1, "windows": 1, "cosine_m": ".002",
        "samples": [[0, ".002"], [".25", 0], [".5", "-.002"], [".75", 0], [1, ".002"]],
    },
    "sh_plate_cutoff": {
        "frequency_hz": 200000, "total_thickness_m": ".004", "mode": 1, "shear_speed_sq_m2_s2": 2560000,
    },
}


def _number(value):
    if type(value) is int and -10**32 < value < 10**32:
        return Fraction(value)
    if (type(value) is not str or len(value) > 32 or
            not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*|/[0-9]+)?|\.[0-9]+)", value)):
        raise ValueError("use an integer, fixed decimal or fraction of at most 32 characters")
    try:
        return Fraction(value)
    except ZeroDivisionError:
        raise ValueError("zero denominator") from None


def _positive(value):
    x = _number(value)
    if x <= 0:
        raise ValueError("expected a positive physical parameter")
    return x


def _sine(turns):
    # Reduce before conversion to binary64, keeping half-cycle zeros exact.
    half = round(2 * turns)
    return (-1 if half % 2 else 1) * math.sin(math.pi * float(2 * turns - half))


def _observe(case):
    required = {"samples", "phase_zero", "drive_hz", "amplitude_n", "windows"}
    if case.keys() not in (required, required | {"cosine_m"}):
        raise ValueError("need samples, phase_zero, drive_hz, amplitude_n, windows and optional cosine_m")
    rows, count = case["samples"], case["windows"]
    if type(rows) is not list or not 3 <= len(rows) <= 4096:
        raise ValueError("expected 3 to 4096 [time_s, displacement_m] samples")
    if type(count) is not int or not 1 <= count <= len(rows) - 2:
        raise ValueError("windows must be a positive integer with an interior sample per cycle")
    zero = _number(case["phase_zero"])
    hz, amplitude = _positive(case["drive_hz"]), _positive(case["amplitude_n"])
    turns, z = [], []
    for row in rows:
        if type(row) is not list or len(row) != 2:
            raise ValueError("expected [time_s, displacement_m] samples")
        t, value = map(_number, row)
        turns.append((t - zero) * hz)
        z.append(value)
    if any(a >= b for a, b in zip(turns, turns[1:])) or turns[0] > 0 or turns[-1] < count:
        raise ValueError("timestamps must increase strictly and cover every requested window")

    def boundary(k):
        i = bisect_left(turns, k)
        if turns[i] == k:
            return z[i]
        weight = (k - turns[i-1]) / (turns[i] - turns[i-1])
        return z[i-1] + weight * (z[i] - z[i-1])

    values = []
    for k in range(count):
        start, stop = bisect_right(turns, k), bisect_left(turns, k + 1)
        if start == stop:
            raise ValueError("each open drive cycle needs at least one interior sample")
        points = [boundary(k), *z[start:stop], boundary(k + 1)]
        # Collect the trapezoids in z df by interior force sample. Both end
        # forces vanish, leaving f_i * (z_{i-1} - z_{i+1}) / 2 at each node.
        values.append(math.fsum(float(amplitude * (points[j] - points[j+2]) / 2) * _sine(turns[i])
                                for j, i in enumerate(range(start, stop))))
    largest = max((abs(a - b) for a, b in zip(values, values[1:])), default=None)
    result = {"cycle_integrals_j": values, "largest_adjacent_difference_j": largest}
    if "cosine_m" in case:
        reference = math.pi * float(amplitude * _number(case["cosine_m"]))
        result.update(fundamental_integral_j=reference, residuals_j=[v - reference for v in values])
    return result


def _plate(case):
    fields = {"frequency_hz", "total_thickness_m", "mode"}
    f, d = _positive(case.get("frequency_hz")), _positive(case.get("total_thickness_m"))
    n = case.get("mode")
    if type(n) is not int or not 0 <= n < 10**32:
        raise ValueError("mode must be a nonnegative integer of at most 32 digits")

    def q(speed_sq):
        return f**2 / speed_sq - (n / (2 * d))**2

    source = case.keys() - fields
    if source == {"shear_speed_sq_bounds"}:
        bounds = case["shear_speed_sq_bounds"]
        if type(bounds) is not list or len(bounds) != 2:
            raise ValueError("need two squared speed bounds")
        low, high = map(_positive, bounds)
        if low > high:
            raise ValueError("squared speed bounds must be nondecreasing")
        # q decreases continuously as the squared speed increases.
        a, b = q(high), q(low)
        regimes = [name for name, possible in (("evanescent", a < 0), ("cutoff", a <= 0 <= b),
                                              ("propagating", b > 0)) if possible]
        return {"possible_regimes": regimes}
    if source == {"shear_speed_sq_m2_s2"}:
        c2 = _positive(case["shear_speed_sq_m2_s2"])
    elif source == {"length_m", "fundamental_hz"}:
        c2 = (2 * _positive(case["length_m"]) * _positive(case["fundamental_hz"]))**2
    elif source == {"young_pa", "poisson", "density_kg_m3"}:
        nu = _number(case["poisson"])
        if not -1 < nu < Fraction(1, 2):
            raise ValueError("Poisson ratio must lie in (-1, 1/2)")
        c2 = _positive(case["young_pa"]) / (2 * (1 + nu) * _positive(case["density_kg_m3"]))
    else:
        raise ValueError("provide exactly one squared speed, interval, rod or material specification")
    value = q(c2)
    return {"shear_speed_sq_m2_s2": str(c2), "k_over_2pi_squared_per_m2": str(value),
            "regime": "propagating" if value > 0 else "evanescent" if value < 0 else "cutoff",
            "wavelength_squared_m2": str(1 / value) if value > 0 else None}


def run(data: dict) -> dict:
    """Evaluate either measurement model or both, preserving the model names."""
    models = {"oscillator_observer": _observe, "sh_plate_cutoff": _plate}
    if type(data) is not dict or not data or not data.keys() <= models.keys():
        raise ValueError("expected oscillator_observer or sh_plate_cutoff")
    if any(type(case) is not dict or len(case) > 6 for case in data.values()):
        raise ValueError("each model requires an object with at most six fields")
    return {name: models[name](case) for name, case in data.items()}
