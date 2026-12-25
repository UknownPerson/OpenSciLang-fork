# Table arithmetic under rounding

[中文](tables.zh.md)

```sh
python tools/hub.py science tables --example
python tools/hub.py science tables --input FILE
```

Check one row or column per JSON object. The built-in counterexample is

```json
{"mode":"sum","values":["1.2","2.3"],"reported":"3.8"}
```

The largest possible sum is 3.60. The reported interval starts at 3.75,
leaving a gap of 0.15. Changing `reported` to `"3.5"` gives a compatible control.

Keep trailing zeros in `values` and `reported`. Each decimal string varies
independently by half its last place, including both endpoints. Thus `"2"`
allows [1.5, 2.5], `"2.0"` allows [1.95, 2.05] and JSON integer `2` is exact.
Use consistent units and omit the percent sign.

| Mode | Calculation |
|---|---|
| `sum`, `mean` | Sum or arithmetic mean of 1–256 cells |
| `weighted_mean` | Supply matching positive exact `weights`, e.g. `[1,"0.5","1/3"]` |
| `ratio`, `percent` | For `[x,y]`, compute x/y or 100x/y |
| `percent_change` | For `[new,old]`, compute 100(new/old − 1) |

Divisor intervals must exclude zero. Use at most 64 characters per string
or 64 digits per integer. Weight denominators must have an LCM of at most
512 bits. Floats, exponents and invalid inputs raise `ValueError`.

`center` uses printed centers. `reachable` uses the extreme sums or all four
quotient corners. Its intersection with `reported` gives `overlap`. When
`compatible`, `witness` gives one possible input vector. Otherwise both
are null and `gap` measures the separation. Results use exact rational strings.
`requires_tie` flags contact that needs a rounding midpoint. A fixed tie rule
may exclude it. These bounds cover display precision only. They provide no
confidence level, error attribution or guarantee for correlated cells.

## Source

Adapted from Feynman724’s [summary method](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/table_arithmetic.py)
and [tests](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tests/test_table_arithmetic.py),
with [display bounds](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/factorial_contrast.py)
by UknownPerson and Ephemeral6 ([archive](../../archive/files.tsv), [Apache-2.0](../../LICENSE)).
This version adds exact counts, quotient modes and the tie flag.
