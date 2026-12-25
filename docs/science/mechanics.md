# Mechanics

[中文](mechanics.zh.md)

```sh
python tools/hub.py science mechanics --example
python tools/hub.py science mechanics --input FILE
```

Pass any nonempty subset of these three keys to [`run(data)`](../../tools/science/mechanics.py) or save it as one JSON object in `FILE`. Results use the same keys and exact integer or reduced fraction strings.

```json
{
  "annular_average": {"radii_um":["0","1","4"],"velocities_mm_s":["5","-3","0"],"wall_radius_um":"4","phase_ids":[2,2,2]},
  "beam_compliance": {"span_mm":"8.8","contact_width_mm":"3.4","edge_displacement_mm":"0.001404"},
  "plane_stress": {"kind":"cartesian","first_mpa":"28.8","second_mpa":"51.2","shear_mpa":"38.4"}
}
```

Use integers (up to 64 digits) or integer strings. Beam and stress inputs also accept fixed decimals and fractions such as `"1/2"` in strings. Numeric strings have a 64-character limit. Floats, booleans, exponents, nonfinite numbers and invalid fields raise `ValueError`.

- **Annular average.** Give 2–4096 synchronized samples of an axisymmetric profile. Radii increase strictly from zero to the independently specified wall radius R ≤ 10⁶ µm. Signed axial speeds have magnitude ≤ 10⁶ mm/s and vanish at the wall. All phase IDs must agree. For piecewise linear interpolation, `bulk_velocity_mm_s` = 2∫₀ᴿ r u(r) dr / R² = −55/48 here. At radii [0,1,2], speeds [6,−1,0] cancel exactly.
- **Beam.** Assume a simply supported Euler–Bernoulli beam, small deflection, constant EI and centered width 0 ≤ p < span. For total force F, deflection is FC/(EI). In `coefficients_mm3`, `three`, `four` and `distributed` give midspan C for a central point, equal edge loads and a uniform patch. `edge` measures the four-point response at a loading point. At p = 0 all equal span³/48. The optional nonnegative synthetic edge reading above gives `midspan_displacement_mm` = 1693/1000000 via `four/edge`. The two load-model ratios cannot detect a common displacement scale error.
- **Plane stress.** Supply signed x, y and shear components in MPa at one point and time in one frame. Alternatively use `"kind":"principal"` with first ≥ second and omit shear. Both the example and the principal pair (80,0) give `equivalent_squared_mpa2` = 6400 MPa². This squared von Mises stress alone cannot establish failure.

## Origin

Adapted the formulas and cases in [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools) for bounded JSON inputs. UknownPerson wrote `annular_average.py` and `beam_compliance.py`. UknownPerson and Ephemeral6 contributed to `plane_stress_invariant.py`. See the [file and test credits](../../archive/files.tsv) and [Apache-2.0 license](../../LICENSE). The [checks](../../tests/test_science_mechanics.py) cover the models only.
