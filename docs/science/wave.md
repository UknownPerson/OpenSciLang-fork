# Caputo finite memory

[中文](wave.zh.md)

```sh
python tools/hub.py science wave --example
python tools/hub.py science wave --input FILE
```

```json
{"nu":"1.5","h":"0.25","window":4,"d2_history":[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]}
```

Supply 1–10,000 **second derivatives**, oldest first, constant on successive
intervals of width h > 0. Keep the newest M = `window` intervals (integer
1–n). Use 1 < ν < 2. Enter real values as fixed decimal strings (≤64
characters) or integers (≤64 digits). Invalid inputs raise `ValueError`.
With time in seconds and signal in U, inputs have units U/s² and results U/s^ν.

## One step at time nh

Let a = 2−ν, c = h^a / Γ(1+a), bₖ = (k+1)^a − k^a. For lag k with
second derivative dₖ, sum c bₖ dₖ over all lags for `full`, k < M for
`truncated`, and k ≥ M for signed `truncation_error`. Summing the tail
directly preserves errors lost by subtraction. Positive weights telescope,
so `error_bound` = c D (n^a − M^a), where D is the largest discarded |dₖ|
(zero for an empty tail). This excludes quadrature and time propagation errors.

`bound_holds` checks the absolute error in binary64 with 10⁻¹² relative slack.
`relative_error` is null for a zero full value and sensitive to cancellation near zero.
The example gives 4/√π versus 2/√π, losing half the derivative.

## Exact checks at ν = 1.5

Only this order accepts integer `scale` S (1–10⁹, default 100). In `half_order`,
nonzero constant histories give `exact_relative_error` = 1−√(M/n) when rational.
`scaled_tail` estimates S(√n−√M). `exact_scaled_tail` gives its integer value
when available. Otherwise the corresponding exact fields are null.

For M < n, `outward_tail_upper` T = ⌈S√n⌉−⌊S√M⌋, with T = 0 for M = n.
At n = 10000, M = 2500, S = 100, T and the exact scaled tail are 5000,
while `naive_floor_tail_sum` is zero.

Integer roots and rational bounds on π give C = ⌈Sc⌉ and wₖ = ⌊Sbₖ⌋.
`truncation_upper` = CTD/S². For retained lags, `quantized_truncated` =
C Σwₖdₖ/S². Its `quantized_error_upper` against the full discrete sum adds
(CM + Σwₖ) max|dₖ|/S² to the truncation bound for coefficient rounding.
These three outputs are exact rational strings.

## Sources

[Iafrate and Orsingher, Eq. (3)](https://www.mdpi.com/2227-7390/8/6/874) defines the continuous derivative.
The discrete checks adapt [fractional_wave.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/fractional_wave.py)
and [tests](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tests/test_fractional_wave.py)
by ExamineeRedBamboo, Ephemeral6 and UknownPerson ([archive](../../archive/files.tsv), [Apache-2.0](../../LICENSE)).
This version uses one coefficient scale and exact decimal history inputs.
