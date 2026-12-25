"""One-step Caputo memory truncation on a uniform time grid.

Adapted from tools/fractional_wave.py by ExamineeRedBamboo, Ephemeral6
and UknownPerson, Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b
(Apache-2.0). Uses bounded JSON inputs and one shared coefficient scale.
"""
import math
import re
from fractions import Fraction
from functools import lru_cache


EXAMPLE = {"nu": "1.5", "h": "0.25", "window": 4, "d2_history": [1] * 16}


def _number(value):
    if type(value) is int and -10**64 < value < 10**64:
        return Fraction(value)
    if type(value) is str and len(value) <= 64 and re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
        return Fraction(value)
    raise ValueError("use integers up to 64 digits or fixed decimal strings up to 64 characters")


def _gap(hi, lo, alpha):
    """hi**alpha - lo**alpha, stable for adjacent indices or small alpha."""
    if lo == 0:
        return hi**alpha
    return lo**alpha * math.expm1(alpha * math.log1p((hi - lo) / lo))


@lru_cache(maxsize=2)
def _pi_bounds(terms):
    # Machin's identity. Even alternating partial sums lie below atan(1/q).
    def atan(q):
        lo = sum(Fraction((-1)**j, (2*j + 1) * q**(2*j + 1)) for j in range(terms))
        return lo, lo + Fraction(1, (2*terms + 1) * q**(2*terms + 1))

    a, b = atan(5)
    c, d = atan(239)
    return 16*a - 4*d, 16*b - 4*c


def _prefactor_ceiling(h, scale):
    """Separate 2*scale*sqrt(h/pi) from its adjacent integers."""
    numerator = 4 * h * scale**2
    for count in (32, 96):
        low, high = _pi_bounds(count)
        floor = math.isqrt(numerator // high)
        if math.isqrt(numerator // low) == floor:
            return floor + 1
    raise ValueError("cannot resolve scaled prefactor at this precision")


def _floor_weight(k, scale):
    # (S*b_k)^2 = (2k+1)S² - sqrt(4k(k+1)S⁴). Floor before isqrt.
    if not k:
        return scale
    s2 = scale**2
    ceil_root = math.isqrt(4*k*(k+1)*s2*s2 - 1) + 1
    return math.isqrt((2*k + 1)*s2 - ceil_root)


def _half(history, h, m, scale, dropped_max):
    """Exact comparisons for order 3/2. History is in increasing lag order."""
    n = len(history)
    s2 = scale**2
    tail_hi = math.isqrt(n*s2 - 1) + 1 - math.isqrt(m*s2) if m < n else 0
    c_hi = _prefactor_ceiling(h, scale)
    weights = [_floor_weight(k, scale) for k in range(n)]
    kept = weights[:m]
    estimate = c_hi * sum(w*d for w, d in zip(kept, history)) / s2
    tail_bound = c_hi * tail_hi * dropped_max / s2
    # At most one scaled unit per retained weight and one for the prefactor.
    rounding = (c_hi*m + sum(kept)) * max(map(abs, history[:m])) / s2

    ratio = Fraction(m, n)
    root = Fraction(math.isqrt(ratio.numerator), math.isqrt(ratio.denominator))
    constant = history[0] != 0 and all(d == history[0] for d in history)
    rn, rm = math.isqrt(n), math.isqrt(m)
    return {
        "scale": scale, "prefactor_ceiling": c_hi,
        "exact_relative_error": str(1 - root) if constant and root**2 == ratio else None,
        "naive_floor_tail_sum": sum(weights[m:]), "outward_tail_upper": tail_hi,
        "scaled_tail": scale * (n - m) / (math.sqrt(n) + math.sqrt(m)),
        "exact_scaled_tail": scale*(rn-rm) if n == m or (rn*rn == n and rm*rm == m) else None,
        "truncation_upper": str(tail_bound),
        "quantized_truncated": str(estimate), "quantized_error_upper": str(tail_bound + rounding),
    }


def run(data: dict) -> dict:
    """Compare full and recent-window discrete derivatives at the final step."""
    fields = {"nu", "h", "d2_history", "window"}
    if type(data) is not dict or not fields <= data.keys() <= fields | {"scale"}:
        raise ValueError("expected nu, h, d2_history, window and optional scale")
    nu, h = _number(data["nu"]), _number(data["h"])
    if not 1 < nu < 2 or h <= 0:
        raise ValueError("require 1 < nu < 2 and h > 0")
    values, m = data["d2_history"], data["window"]
    if type(values) is not list or not 1 <= len(values) <= 10000:
        raise ValueError("provide 1 to 10000 second derivatives, oldest first")
    n = len(values)
    if type(m) is not int or not 1 <= m <= n:
        raise ValueError("window must be an integer from 1 through the history length")
    scale = data.get("scale", 100)
    half_order = nu == Fraction(3, 2)
    if type(scale) is not int or not 1 <= scale <= 10**9 or ("scale" in data and not half_order):
        raise ValueError("scale is an integer from 1 to 10^9 for nu = 1.5 only")

    history = [_number(x) for x in reversed(values)]
    dropped_max = max(map(abs, history[m:]), default=Fraction())
    alpha = float(2 - nu)
    c = float(h)**alpha / math.gamma(1 + alpha)
    terms = [_gap(k+1, k, alpha) * float(d) for k, d in enumerate(history)]
    full = c * math.fsum(terms)
    truncated = c * math.fsum(terms[:m])
    error = c * math.fsum(terms[m:])  # Subtracting the two results can erase the tail.
    bound = c * float(dropped_max) * _gap(n, m, alpha)
    result = {
        "n": n, "window": m, "full": full, "truncated": truncated,
        "truncation_error": error, "abs_error": abs(error), "error_bound": bound,
        "relative_error": abs(error / full) if full else None,
        "bound_holds": abs(error) <= bound * (1 + 1e-12),
    }
    if half_order:
        result["half_order"] = _half(history, h, m, scale, dropped_max)
    return result
