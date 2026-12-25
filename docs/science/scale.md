# Can the printed rows share one positive scale?

[中文](scale.zh.md)

```sh
python tools/hub.py science scale --example
python tools/hub.py science scale --input FILE
```

The example converts load in kN to N and divides by stress in MPa. Both rows allow a common area of **79000/801 to 81000/799 mm²**, inclusive.

```json
{"rows":[["first","10","100"],["last","40","400"]],"multiplier":1000}
```

Supply 1–256 `[label, value, factor]` rows. Labels must be unique, printable and nonblank. Keep both numbers as fixed decimal strings without exponents or units. Each can vary independently by half its last place, including endpoints. Thus `"10"` allows 9.5–10.5 and `"10.0"` allows 9.95–10.05.

With `percent: true` the effective factor is `f = 1 + factor/100`. Otherwise use the printed factor directly. Value and effective factor must stay positive. The exact `multiplier` m defaults to 1 and accepts a positive integer, decimal string or fraction string such as `"1/3"`. Labels and numbers are limited to 64 characters each. Invalid input raises `ValueError`.

## Reading the result

Each row permits every scale B in `[m × v_min / f_max, m × v_max / f_min]`. The result gives these `bands` and the tightest `lower` and `upper` bounds. Ties keep the first row. Numbers are exact integer or fraction strings.

- If `lower <= upper`, `compatible` is true. The `witness` uses the midpoint as `scale`. Its rows satisfy `m × value = B × f` in the original input units, including percentages.
- Otherwise `witness` is null. The two rows `lower_row` and `upper_row` alone rule out a common scale. Their separation is `gap` (zero for compatible rows).
- `largest_groups` lists every compatible subset of maximum size in increasing scale order. Members keep input order and may occur in several groups.

For example, `{"percent":true,"rows":[["20min","0.0084","-71.4"],["2h","0.0078","-71.4"]]}` gives `167/5730 > 157/5710`. This excludes a shared baseline for the printed summaries. Averaging paired changes with different baselines could still yield those summaries.

## Origin

Adapted from `tools/common_scale.py`, `tools/factorial_contrast.py`, `tests/test_common_scale.py` and `docs/common-scale.md` by Ephemeral6 and UknownPerson in [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/docs/common-scale.md). See the [archive index](../../archive/files.tsv) and [Apache-2.0 license](../../LICENSE). This version adds bounded JSON input, per-row witnesses and the exact gap.
