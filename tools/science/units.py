"""Exact multiplicative unit conversions and SI dimension checks.

Generalizes the scale relations in UknownPerson's prnt_plastic_j.py,
bearing_mist_drag.py, borehole_trt.py and thermoelectric_balance.py
(Ephemeral6/OpenSciLang, dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b,
Apache-2.0). New parser and JSON interface. See docs/science/units.md.
"""
import re
from fractions import Fraction


EXAMPLE = {"value": "2.5", "from": "N/mm", "to": "J/m^2"}

# Prefixes apply once, to the gram for mass. Dimensions use the kilogram.
_PREFIX = {"G": 9, "M": 6, "k": 3, "d": -1, "c": -2, "m": -3,
           "u": -6, "µ": -6, "μ": -6, "n": -9}
_SI = {symbol: {symbol: 1} for symbol in ("m", "s", "A", "K", "mol", "cd")}
_SI.update({
    "g": {"kg": 1}, "L": {"m": 3}, "Hz": {"s": -1},
    "N": {"kg": 1, "m": 1, "s": -2},
    "Pa": {"kg": 1, "m": -1, "s": -2},
    "J": {"kg": 1, "m": 2, "s": -2},
    "W": {"kg": 1, "m": 2, "s": -3},
    "V": {"kg": 1, "m": 2, "s": -3, "A": -1},
    "Ohm": {"kg": 1, "m": 2, "s": -3, "A": -2},
})
_SI["Ω"] = _SI["Ohm"]
_FIXED = {
    "1": (1, {}), "%": (Fraction(1, 100), {}),
    "min": (60, _SI["s"]), "h": (3600, _SI["s"]), "d": (86400, _SI["s"]),
    "bar": (100000, _SI["Pa"]), "atm": (101325, _SI["Pa"]),
    "cSt": (Fraction(1, 10**6), {"m": 2, "s": -1}),
    "deltaK": (1, _SI["K"]), "deltaC": (1, _SI["K"]),
    "deltaF": (Fraction(5, 9), _SI["K"]),
}


def _atom(token):
    if token in _FIXED:
        scale, dimension = _FIXED[token]
        return Fraction(scale), dimension
    exponent, symbol = 0, token
    if token not in _SI and token[0] in _PREFIX:
        exponent, symbol = _PREFIX[token[0]], token[1:]
    if symbol not in _SI:
        raise ValueError(f"unknown unit or prefix in {token!r}")
    if symbol in ("g", "L"):
        exponent -= 3
    return Fraction(10) ** exponent, _SI[symbol]


def _unit(text):
    if type(text) is not str or not 1 <= len(text) <= 96:
        raise ValueError("expected a unit string of 1 to 96 characters")
    numerator, slash, denominator = text.replace("·", "*").partition("/")
    if denominator.startswith("(") and denominator.endswith(")"):
        denominator = denominator[1:-1]
    elif "*" in denominator:
        raise ValueError("parenthesize a product in the denominator")

    scale, dimension, weight = Fraction(1), {}, 0
    sides = [(numerator, 1)]
    if slash:
        sides.append((denominator, -1))
    for product, sign in sides:
        for term in product.split("*"):
            match = re.fullmatch(r"([A-Za-zµμΩ]+|%|1)(?:\^(-?[1-9][0-9]?))?", term)
            if not match:
                raise ValueError("expected a unit symbol optionally raised to an integer power")
            power = sign * int(match[2] or 1)
            weight += abs(power)
            if abs(power) > 12 or weight > 16:
                raise ValueError("absolute powers must be at most 12 each and total at most 16")
            factor, powers = _atom(match[1])
            scale *= factor ** power
            for base, degree in powers.items():
                dimension[base] = dimension.get(base, 0) + power * degree
    return scale, {base: degree for base, degree in dimension.items() if degree}


def _number(value):
    if type(value) is int and -10**64 < value < 10**64:
        return Fraction(value)
    if type(value) is str and len(value) <= 64:
        if re.fullmatch(r"[+-]?[0-9]+/[1-9][0-9]*", value):
            return Fraction(value)
        match = re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?", value)
        # Bound the exponent before Fraction constructs a power of ten.
        if match and abs(int(match[1] or 0)) <= 100:
            return Fraction(value)
    raise ValueError("expected a bounded integer, decimal string or fraction string")


def run(data: dict) -> dict:
    """Compare two dimensions or convert one value between compatible units."""
    if type(data) is dict and data.keys() == {"check"}:
        pair = data["check"]
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("check needs a pair of units")
        dimensions = [_unit(unit)[1] for unit in pair]
        return {"compatible": dimensions[0] == dimensions[1], "dimensions": dimensions}
    if type(data) is not dict or data.keys() != {"value", "from", "to"}:
        raise ValueError("provide check or all of value, from and to")
    source, dimension = _unit(data["from"])
    target, other = _unit(data["to"])
    if dimension != other:
        raise ValueError(f"incompatible dimensions {dimension} and {other}")
    factor = source / target
    return {"value": str(_number(data["value"]) * factor), "unit": data["to"],
            "factor": str(factor), "dimension": dimension}
