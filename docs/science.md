# Scientific calculators

[中文](science.zh.md) · [Paper checks](../problems/paper-check/README.md) · [Claim replay](replay.md)

Pick one quantity from a paper. Run the commands from the repository root with Python 3.9 or later. All calculations run offline with the standard library.

```sh
python tools/hub.py science
python tools/hub.py science units --example
python tools/hub.py science units --input data.json
```

Save just the `input` object from the example as `data.json` and replace its values. For example, test whether 2.5 N/mm and 2500 J/m² agree.

```json
{"value": "2.5", "from": "N/mm", "to": "J/m^2"}
```

1 J = 1 N·m, so 1 J/m² = 1 N/m. Converting millimetres to metres gives 2500 J/m². Try J/m as a negative control. The units have different dimensions and the conversion should fail.

| Calculation | Method and input format |
|---|---|
| `units` | [Unit conversion and dimensions](science/units.md) |
| `classification` | [Classification and matrix reconstruction](science/classification.md) |
| `tables` | [Table arithmetic and rounding](science/tables.md) |
| `scale` | [Common scale and interval intersection](science/scale.md) |
| `mechanics` | [Annular averages and beam compliance](science/mechanics.md) |
| `thermal` | [Thermoelectric balance and borehole thermal response](science/thermal.md) |
| `wave` | [Memory truncation in the Caputo fractional derivative](science/wave.md) |
| `oscillator` | [Driven oscillations and shear-horizontal plate modes](science/oscillator.md) |

Supply a UTF-8 JSON object of at most 64 KiB. Use strings for decimals and keep trailing zeros. Every method accepts `--example`. Output includes the method, input and result. Check the assumptions and result fields in the guide. Record source locations, decision criteria and controls.

These calculators only evaluate the supplied inputs. They never run submitted programs or change verification status. For independent checks, use the original paper and record your results before comparing them with existing work. Identify reused methods and independent steps. Each guide credits the original sources and describes its scope.
