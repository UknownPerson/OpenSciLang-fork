"""Exact arithmetic checks for independently rounded table entries.

Adapted from Feynman724's tools/table_arithmetic.py (summary) and
UknownPerson and Ephemeral6's tools/factorial_contrast.py (display bounds),
Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b, Apache-2.0.
Adds bounded JSON input, exact counts, ratios and percentages.
"""
import re
from fractions import Fraction
from itertools import product
from math import lcm


EXAMPLE = {"mode": "sum", "values": ["1.2", "2.3"], "reported": "3.8"}
_QUOTIENTS = ("ratio", "percent", "percent_change")


def _bounds(value):
    if type(value) is int and -10**64 < value < 10**64:
        return Fraction(value), Fraction(value)
    if type(value) is not str or len(value) > 64 or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
        raise ValueError("use printed decimal strings (max 64 characters) or exact integers (max 64 digits)")
    center = Fraction(value)
    radius = Fraction(1, 2 * 10 ** len(value.partition(".")[2]))
    return center - radius, center + radius


def _weight(value):
    if type(value) is int and 0 < value < 10**64:
        return Fraction(value)
    if type(value) is str and len(value) <= 64 and re.fullmatch(r"\+?[0-9]+(?:[./][0-9]+)?", value):
        if int(value.partition("/")[2] or "1"):
            weight = Fraction(value)
            if weight > 0:
                return weight
    raise ValueError("weights must be positive exact integers, decimal strings or fractions")


def _summary(mode, bounds, weights):
    lower, upper = zip(*bounds)
    if mode == "weighted_mean":
        if type(weights) is not list or len(weights) != len(bounds):
            raise ValueError("provide one weight per cell")
        weights = [_weight(w) for w in weights]
        if lcm(*(w.denominator for w in weights)).bit_length() > 512:
            raise ValueError("common weight denominator exceeds 512 bits")
        total = sum(weights)
        lo, hi = (sum(w * x for w, x in zip(weights, side)) / total for side in (lower, upper))
    else:
        divisor = len(bounds) if mode == "mean" else 1
        lo, hi = sum(lower) / divisor, sum(upper) / divisor

    def witness(target):
        # Positive coefficients let all cells move together from low to high.
        t = (target - lo) / (hi - lo) if lo != hi else 0
        return [a + t * (b - a) for a, b in bounds]

    return (lo + hi) / 2, lo, hi, witness


def _quotient(mode, bounds):
    if len(bounds) != 2 or bounds[1][0] <= 0 <= bounds[1][1]:
        raise ValueError("expected two cells with a denominator interval excluding zero")
    scale = 1 if mode == "ratio" else 100
    shift = 100 if mode == "percent_change" else 0
    x, y = bounds
    corners = [scale * a / b - shift for a, b in product(x, y)]

    def witness(target):
        # Solve a = r*b inside the rectangle, including negative or zero ratios.
        r = (target + shift) / scale
        if not r:
            return [0, sum(y) / 2]
        low, high = sorted((x[0] / r, x[1] / r))
        b = (max(y[0], low) + min(y[1], high)) / 2
        return [r * b, b]

    return scale * sum(x) / sum(y) - shift, min(corners), max(corners), witness


def run(data: dict) -> dict:
    """Check one reported result. All intervals are closed and display-only."""
    if type(data) is not dict or len(data) > 4:
        raise ValueError("expected an object with mode, values, reported and optional weights")
    mode = data.get("mode")
    if mode not in ("sum", "mean", "weighted_mean") + _QUOTIENTS:
        raise ValueError("expected sum, mean, weighted_mean, ratio, percent or percent_change")
    fields = {"mode", "values", "reported"}
    if mode == "weighted_mean":
        fields.add("weights")
    if data.keys() != fields:
        raise ValueError("expected fields " + ", ".join(sorted(fields)))
    values = data["values"]
    if type(values) is not list or not 1 <= len(values) <= 256:
        raise ValueError("expected a list of 1 to 256 cells")
    reported = _bounds(data["reported"])
    bounds = [_bounds(v) for v in values]
    if mode in _QUOTIENTS:
        center, lo, hi, witness = _quotient(mode, bounds)
    else:
        center, lo, hi, witness = _summary(mode, bounds, data.get("weights"))
    left, right = max(lo, reported[0]), min(hi, reported[1])
    compatible = left <= right
    contact = lo == reported[1] or hi == reported[0]
    return {
        "mode": mode, "count": len(bounds), "center": str(center),
        "reported": list(map(str, reported)), "reachable": [str(lo), str(hi)],
        "compatible": compatible, "gap": str(max(0, left - right)),
        "requires_tie": contact and (lo != hi or reported[0] != reported[1]),
        "overlap": [str(left), str(right)] if compatible else None,
        "witness": list(map(str, witness((left + right) / 2))) if compatible else None,
    }
