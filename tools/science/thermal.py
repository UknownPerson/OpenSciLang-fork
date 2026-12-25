"""Ideal-contact thermoelectric balance and borehole thermal response tests.

Adapted from UknownPerson's tools/thermoelectric_balance.py and tools/borehole_trt.py
in Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b (Apache-2.0).
Adds bounded JSON inputs and guard digits for the fit. See docs/science/thermal.md.
"""
import re
from decimal import Context, Decimal, localcontext
from fractions import Fraction


EXAMPLE = {
    "thermoelectric_balance": {
        "Th_K": 400, "Tc_K": 300, "alpha_mV_per_K": 10,
        "R_mOhm": 1000, "RL_mOhm": 500, "K_mW_per_K": 10,
        "temperature_tag": "K", "scale_tag": "milli-SI", "ideal_contact": True,
    },
    "borehole_trt": {
        "H_m": 100, "power_samples": [[100, ".001", 4000, 1000, 1], [200, ".001", 4000, 1000, 1]],
        "temperature_samples": [[100, 20], [200, 22], [400, 24]],
        "t_ref_s": 1, "fit_start_s": 100, "fit_end_s": 400,
        "radius_m": ".05", "diffusivity_m2_s": ".0005",
    },
}

_PI = Decimal("3.1415926535897932384626433832795028841971693993751")
_WINDOW = ("t_ref_s", "fit_start_s", "fit_end_s", "radius_m", "diffusivity_m2_s")


def _integer(value, limit):
    if type(value) is str and re.fullmatch(r"[0-9]{1,10}", value):
        value = int(value)
    if type(value) is not int or not 0 <= value <= limit:
        raise ValueError(f"expected an integer from 0 to {limit}")
    return value


def _balance(case):
    fields = ("Th_K", "Tc_K", "alpha_mV_per_K", "R_mOhm", "RL_mOhm", "K_mW_per_K")
    if case.keys() != set(fields) | {"temperature_tag", "scale_tag", "ideal_contact"}:
        raise ValueError("expected six module parameters and three contact and unit declarations")
    if case["temperature_tag"] != "K" or case["scale_tag"] != "milli-SI" or case["ideal_contact"] is not True:
        raise ValueError("requires absolute kelvin, milli-SI and ideal contact")
    th, tc, alpha, r, load, conductance = (_integer(case[f], 1000) for f in fields)
    if not 0 < tc < th or min(alpha, r, load) == 0:
        raise ValueError("require Th > Tc > 0 and positive alpha, R and RL")

    voltage = alpha * (th - tc)
    current = Fraction(voltage, r + load)
    conduction = conductance * (th - tc)
    half_joule = r * current**2 / 2
    hot = alpha * current * th + conduction - half_joule
    cold = alpha * current * tc + conduction + half_joule
    power = load * current**2
    gap = Fraction(voltage**2, 4 * r) - power
    return {"current_A": str(current), "hot_mW": str(hot), "cold_mW": str(cold),
            "power_mW": str(power), "efficiency": str(power / hot), "maximum_power_gap_mW": str(gap)}


def _number(value):
    if type(value) is int and -10**18 < value < 10**18:
        return Fraction(value)
    if type(value) is str and re.fullmatch(r"[+-]?(?:[0-9]{1,18}|[0-9]{0,18}\.[0-9]{1,18})", value):
        return Fraction(value)
    raise ValueError("expected an integer or fixed decimal string with at most 18 digits per part")


def _rows(samples, width):
    if type(samples) is not list or not 2 <= len(samples) <= 1024:
        raise ValueError("expected 2 to 1024 samples")
    rows = []
    for row in samples:
        if type(row) is not list or len(row) != width:
            raise ValueError(f"expected {width} fields per sample")
        values = tuple(map(_number, row))
        if values[0] <= (rows[-1][0] if rows else 0):
            raise ValueError("elapsed seconds must be positive and strictly increasing")
        rows.append(values)
    return rows


def _mean_power(samples):
    rows = _rows(samples, 5)
    step = rows[1][0] - rows[0][0]
    total = 0
    for i, (time, flow, cp, rho, delta) in enumerate(rows):
        if time != rows[0][0] + i * step or min(flow, cp, rho) <= 0 or delta < 0:
            raise ValueError("need equally spaced heating samples with positive flow, cp and density")
        total += flow * cp * rho * delta
    return total / len(rows)


def _decimal(value):
    return Decimal(value.numerator) / Decimal(value.denominator)


def _fit(case):
    ref, start, end, radius, diffusivity = (_number(case[f]) for f in _WINDOW)
    if min(ref, radius, diffusivity) <= 0 or not 0 < start < end or start < 20 * radius**2 / diffusivity:
        raise ValueError("invalid fit window or start earlier than 20 r² / diffusivity")
    rows = [(t, y) for t, y in _rows(case["temperature_samples"], 2) if start <= t <= end]
    if len(rows) < 2:
        raise ValueError("need at least two points in the inclusive fit window")

    # Center before regression. Guard digits cover closely spaced times and large offsets.
    with localcontext(Context(prec=96)) as ctx:
        x = [_decimal(t / ref).ln() for t, _ in rows]
        y = [_decimal(v - rows[0][1]) for _, v in rows]
        xm, ym = sum(x) / len(x), sum(y) / len(y)
        variance = sum((v - xm)**2 for v in x)
        covariance = sum((a - xm) * (b - ym) for a, b in zip(x, y))
        scale = (x[-1] - x[0]) * sum(abs(v - ym) for v in y)
        if variance <= 0 or covariance <= scale * Decimal("1e-48"):
            raise ValueError("need a resolvable positive log-time slope")
        ctx.prec = 50
        return covariance / variance, len(rows)


def _trt(case):
    extra = {}
    if case.keys() == {"P_mW", "H_mm", "k_microK_per_ln"}:
        power = Fraction(_integer(case["P_mW"], 10**9), 1000)
        depth = Fraction(_integer(case["H_mm"], 10**6), 1000)
        slope = Fraction(_integer(case["k_microK_per_ln"], 10**9), 10**6)
    else:
        sampled = "power_samples" in case
        fitted = "temperature_samples" in case
        fields = {"H_m", "power_samples" if sampled else "P_W"}
        fields.update(("temperature_samples", *_WINDOW) if fitted else ("k_K_per_ln",))
        if case.keys() != fields:
            raise ValueError("supply H_m and exactly one source each for power and slope")
        depth = _number(case["H_m"])
        power = _mean_power(case["power_samples"]) if sampled else _number(case["P_W"])
        if fitted:
            slope, extra["fit_count"] = _fit(case)
        else:
            slope = _number(case["k_K_per_ln"])
    if min(power, depth, slope) <= 0:
        raise ValueError("power, borehole length and heating slope must be positive")
    coefficient = power / (depth * Fraction(slope))
    with localcontext(Context(prec=40)):
        conductivity = _decimal(coefficient) / (4 * _PI)
    return {"P_W": str(power), "k_K_per_ln": str(slope),
            "four_pi_lambda_W_per_m_K": str(coefficient),
            "lambda_W_per_m_K": str(conductivity), **extra}


def run(data: dict) -> dict:
    """Evaluate either model or both, retaining the input model names."""
    models = {"thermoelectric_balance": _balance, "borehole_trt": _trt}
    if type(data) is not dict or not data or not data.keys() <= models.keys():
        raise ValueError("expected thermoelectric_balance or borehole_trt")
    if any(type(case) is not dict for case in data.values()):
        raise ValueError("each model requires a JSON object")
    return {name: models[name](case) for name, case in data.items()}
