# Units and dimensions

[中文](units.zh.md)

```sh
python tools/hub.py science units --example
python tools/hub.py science units --input FILE
```

Supply one JSON object per file.

- `{"value":"2.5","from":"N/mm","to":"J/m^2"}` gives `value: "2500"`, `unit: "J/m^2"`, `factor: "1000"` and `dimension: {"kg":1,"s":-2}`. The factor is the source SI scale divided by the target scale. Both numbers are exact integer or reduced fraction strings.
- `{"check":["cSt","Pa*s"]}` returns `compatible: false` and both SI exponent maps in `dimensions`. Converting between them requires density. Equal dimensions alone cannot establish physical equivalence.

Use decimal strings (up to 64 characters, optional scientific exponent from −100 to 100), fraction strings such as `"5/18"` (same length limit), or integers of up to 64 digits. Invalid input, floats and incompatible conversions raise `ValueError`.

Use explicit products (`*` or `·`), at most one slash and parentheses around denominator products, as in `W/(m*K)`. No spaces. Each unit has up to 96 characters. Use nonzero integer powers such as `s^-2`. Absolute powers including implicit ones are limited to 12 each and 16 in total.

- `m g s A K mol cd L Hz N Pa J W V Ohm Ω` take one optional prefix from `G M k d c m u µ μ n`. Case matters.
- `1 % min h d bar atm cSt deltaK deltaC deltaF` take no prefix. Temperature differences only. [One deltaF equals 5/9 K](https://www.nist.gov/pml/owm/si-units-temperature), and one deltaC equals 1 K. Absolute Celsius and Fahrenheit readings are unsupported.

## Origin

New parser and interface based on scale relations in UknownPerson’s `prnt_plastic_j.py`, `bearing_mist_drag.py`, `borehole_trt.py` and `thermoelectric_balance.py` in [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools). The [archive index](../../archive/files.tsv) lists the original files under [Apache-2.0](../../LICENSE). The module covers their unit conversions only.
