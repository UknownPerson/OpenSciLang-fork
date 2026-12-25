# Thermal models

[中文](thermal.zh.md)

Pass either key or both to [`run(data)`](../../tools/science/thermal.py). Each result keeps its model key. Missing, extra or conflicting fields, floats, nonfinite values and out-of-range inputs raise `ValueError`.

```json
{
  "thermoelectric_balance": {
    "Th_K": 400, "Tc_K": 300, "alpha_mV_per_K": 10,
    "R_mOhm": 1000, "RL_mOhm": 500, "K_mW_per_K": 10,
    "temperature_tag": "K", "scale_tag": "milli-SI", "ideal_contact": true
  },
  "borehole_trt": {"P_W": 4000, "H_m": 100, "k_K_per_ln": "1.216"}
}
```

## Ideal-contact generator

Use fixed module face temperatures in kelvin. Keep all three declarations as shown. The six parameters are integers from 0 to 1000 with Th > Tc > 0 and positive Seebeck coefficient, internal resistance and load resistance. Thermal conductance may be zero. Integer fields also accept strings of 1–10 digits.

I = α(Th − Tc)/(R + RL). The hot input minus the cold output equals I²RL. Results are exact integer or fraction strings. Here the load receives 2000/9 mW at efficiency 2/31. Matching RL to R at the same temperatures adds 250/9 mW (`maximum_power_gap_mW`).

## Borehole thermal response test

Use positive fluid power P, borehole length H and natural-log slope k. The example gives 4πλ = P/(Hk) = 625/19 and λ ≈ 2.61768 W/(m·K). SI inputs take integers or fixed decimal strings with up to 18 digits on each side of the point. Alternatively supply only positive integers `P_mW`, `H_mm`, `k_microK_per_ln` capped at 10⁹, 10⁶, 10⁹ respectively.

[`EXAMPLE`](../../tools/science/thermal.py) demonstrates two independent substitutions. Each series needs 2–1024 rows with strictly increasing positive elapsed seconds.

- Replace `P_W` with equally spaced `power_samples` rows `[s, m³/s, J/(kg·K), kg/m³, ΔT in K]`. Flow, specific heat and density must be positive and ΔT nonnegative. Average the products of the last four fields.
- Replace `k_K_per_ln` with `temperature_samples` rows `[s, mean temperature]` in one scale (K or °C), plus `t_ref_s`, `fit_start_s`, `fit_end_s`, `radius_m` and `diffusivity_m2_s`, all positive. Fit temperature against ln(t/t_ref) by unweighted least squares over the inclusive window. Start at or after 20r²/diffusivity. At least two points and a resolvable positive slope are required.

The fitted slope uses 50 significant digits. The coefficient is exact for the returned slope. Conductivity uses 40-digit decimal arithmetic. These calculations do not validate field conditions.

## Origin

Adapted UknownPerson’s [thermoelectric_balance.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/thermoelectric_balance.py) and [borehole_trt.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/borehole_trt.py) for bounded JSON inputs. See [source and test credits](../../archive/files.tsv) and [Apache-2.0](../../LICENSE).
