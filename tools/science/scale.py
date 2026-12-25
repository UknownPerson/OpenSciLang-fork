"""Exact common-scale checks for independently rounded positive quantities.

Adapted from tools/common_scale.py and tools/factorial_contrast.py by
Ephemeral6 and UknownPerson (Apache-2.0), Ephemeral6/OpenSciLang at
dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b. Adds bounded JSON input,
per-row witnesses and an exact separation gap. See docs/science/scale.md.
"""
import re
from fractions import Fraction
from typing import NamedTuple


EXAMPLE = {"rows": [["first", "10", "100"], ["last", "40", "400"]], "multiplier": 1000}


class _Band(NamedTuple):
    label: str
    lower: Fraction
    upper: Fraction
    value_min: Fraction
    factor_min: Fraction


def _printed(text):
    if type(text) is not str or len(text) > 64 or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", text):
        raise ValueError("use fixed decimal strings of at most 64 characters, keeping trailing zeros")
    center = Fraction(text)
    radius = Fraction(1, 2 * 10 ** len(text.partition(".")[2]))
    return center - radius, center + radius


def _multiplier(value):
    if type(value) is int and 0 < value < 10**64:
        return Fraction(value)
    if type(value) is str and len(value) <= 64 and re.fullmatch(r"\+?[0-9]+(?:[./][0-9]+)?", value):
        try:
            m = Fraction(value)
        except ZeroDivisionError:
            raise ValueError("multiplier denominator must be positive") from None
        if m > 0:
            return m
    raise ValueError("multiplier must be a positive integer, decimal or fraction (up to 64 characters)")


def _bands(rows, percent, m):
    if type(rows) is not list or not 1 <= len(rows) <= 256:
        raise ValueError("expected 1 to 256 rows")
    seen = set()
    for row in rows:
        if type(row) is not list or len(row) != 3:
            raise ValueError("expected [label, value, factor] rows")
        label, value, factor = row
        if (type(label) is not str or len(label) > 64 or not label.isprintable()
                or not label.strip() or label in seen):
            raise ValueError("use unique, printable, nonblank labels of at most 64 characters")
        seen.add(label)
        v0, v1 = _printed(value)
        f0, f1 = _printed(factor)
        if percent:
            f0, f1 = 1 + f0 / 100, 1 + f1 / 100
        if v0 <= 0 or f0 <= 0:
            raise ValueError(f"{label}: value and effective factor must stay positive")
        yield _Band(label, m * v0 / f1, m * v1 / f0, v0, f0)


def _limits(bands):
    # max and min retain the first input row on ties.
    return max(bands, key=lambda b: b.lower), min(bands, key=lambda b: b.upper)


def _bounds(left, right):
    return {"lower": str(left.lower), "lower_row": left.label,
            "upper": str(right.upper), "upper_row": right.label}


def _largest_groups(bands):
    # Start before end at equal coordinates so closed intervals can just touch.
    events = sorted((point, end, i) for i, b in enumerate(bands)
                    for end, point in enumerate((b.lower, b.upper)))
    depth = peak = 0
    for _, end, _ in events:
        depth += -1 if end else 1
        peak = max(peak, depth)

    active = set()
    for _, end, i in events:
        if end:
            active.remove(i)
            continue
        active.add(i)
        if len(active) == peak:
            group = [bands[j] for j in sorted(active)]
            yield {**_bounds(*_limits(group)), "members": [b.label for b in group]}


def _witness(bands, scale, percent, m):
    rows = []
    for b in bands:
        # Smallest f meeting both lower bounds. Membership guarantees both upper bounds.
        f = max(b.factor_min, m * b.value_min / scale)
        v = scale * f / m
        rows.append([b.label, str(v), str(100 * (f - 1) if percent else f)])
    return {"scale": str(scale), "rows": rows}


def run(data: dict) -> dict:
    """Check m * value = B * effective_factor for a single positive B."""
    if type(data) is not dict or len(data) > 3 or data.keys() - {"rows", "percent", "multiplier"}:
        raise ValueError("expected an object with rows and optional percent and multiplier")
    percent = data.get("percent", False)
    if type(percent) is not bool:
        raise ValueError("percent must be a boolean")
    m = _multiplier(data.get("multiplier", 1))
    bands = list(_bands(data.get("rows"), percent, m))
    left, right = _limits(bands)
    lo, hi = left.lower, right.upper
    return {
        **_bounds(left, right),
        "compatible": lo <= hi,
        "bands": [{"label": b.label, "lower": str(b.lower), "upper": str(b.upper)} for b in bands],
        "witness": _witness(bands, (lo + hi) / 2, percent, m) if lo <= hi else None,
        "gap": str(max(0, lo - hi)),
        "largest_groups": list(_largest_groups(bands)),
    }
