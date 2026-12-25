# Vibration measurements and SH plate modes

[中文](oscillator.zh.md)

```sh
python tools/hub.py science oscillator --example
python tools/hub.py science oscillator --input FILE
```

```json
{
  "oscillator_observer": {
    "phase_zero":0, "drive_hz":1, "amplitude_n":1, "windows":1, "cosine_m":".002",
    "samples":[[0,".002"],[".25",0],[".5","-.002"],[".75",0],[1,".002"]]
  },
  "sh_plate_cutoff": {
    "frequency_hz":200000, "total_thickness_m":".004", "mode":1, "shear_speed_sq_m2_s2":2560000
  }
}
```

Pass either key or both to [`run(data)`](../../tools/science/oscillator.py). Results retain those keys. Use integers up to 32 digits or fixed decimal or fraction strings up to 32 characters. Use JSON integers for `windows` and `mode`. Floats, exponents, booleans, nonfinite values and invalid fields raise `ValueError`.

## Drive windows

Supply 3–4096 strictly time-ordered `[seconds, metres]` samples. Drive force is `F = amplitude_n × sin(2π × drive_hz × (t − phase_zero))`. Both amplitude and frequency must be positive. Cover all requested cycles starting at `phase_zero` in seconds, with at least one sample strictly inside each cycle.

`cycle_integrals_j` gives signed ∫z dF in joules. Phase and linear boundary interpolation use exact fractions. The trapezoidal sum uses floating-point sines and compensated summation. With both endpoint forces zero, each interior force contributes `Fᵢ(zᵢ₋₁ − zᵢ₊₁)/2`.

Optional `cosine_m` supplies a drive-periodic response’s cosine coefficient. The continuous reference `fundamental_integral_j` is π × amplitude × coefficient. `residuals_j` subtracts it from each estimate. The coarse example gives 0.004 J versus 0.002π J. `largest_adjacent_difference_j` is null for one window. Equal integrals cannot establish a period. A half-frequency cosine can go undetected.

## Free uniform plate

Use positive frequency f in Hz, **total** thickness d in metres and integer mode n ≥ 0. Set squared shear speed c² in m²/s² directly as above or replace that field with one of these inputs.

- `young_pa`, `poisson`, `density_kg_m3` give c² = E/[2(1+ν)ρ] for an isotropic solid with −1 < ν < ½.
- `length_m`, `fundamental_hz` give c² = (2Lf₁)² from a free-free circular rod’s first nonzero torsional mode. Assume the same material and nondispersive shear speed.
- `shear_speed_sq_bounds` takes a closed positive interval [low, high] and returns all `possible_regimes`, including any interior cutoff.

For a single speed, `k_over_2pi_squared_per_m2` is the exact rational string q = f²/c² − (n/2d)². Its sign gives `regime` as propagating (+), cutoff (zero, as in the example) or evanescent (−). `wavelength_squared_m2` is 1/q only when q > 0 and null otherwise. The calculation does not predict excitation or attenuation.

## Origin

Adapted from UknownPerson and Ephemeral6’s [oscillator_observer.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/oscillator_observer.py) and [sh_plate_cutoff.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/sh_plate_cutoff.py) with their tests under [Apache-2.0](../../LICENSE). See [file credits](../../archive/files.tsv). This version adds bounded JSON input, exact phase alignment and reference residuals.
