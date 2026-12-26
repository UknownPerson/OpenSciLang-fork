# Does Newton's law of gravity still hold where gravity is extremely weak?

## Trial status

This topic is in a trial phase. Its content and rules may change.

## Background

Some orbiting pairs of stars are over ten thousand Earth–Sun distances apart, so gravity between them is extremely weak. If they move faster than expected, does gravity behave differently there, or does one star have a hidden companion?

Using Gaia measurements at low accelerations, [Chae](https://arxiv.org/abs/2402.05720) reported an anomaly in normalized velocities, while [Banik and colleagues](https://arxiv.org/abs/2311.03436) found support for Newtonian predictions. [Pittordis and colleagues](https://arxiv.org/abs/2504.07569) modeled triples, flybys and chance alignments together. The samples and statistics differ. Changing one choice at a time on a common set of candidates can reveal where the estimates diverge.

## Goals

Measure how much selection, mass estimates, unresolved companions and measurement error can shift inferred relative speeds. Identify observables that still distinguish gravity models, or bound the effects that remain indistinguishable.

## Criteria

For projected separation $s$, total mass $M$ and sky-plane relative speed $v_\perp$, compare distributions of $u=v_\perp/\sqrt{GM/s}$. The denominator is the Newtonian circular speed at the projected separation. Eccentricity and projection both affect $u$. A single system with $u>1$ cannot establish an anomaly.

Fix separation bins, velocity statistics and a test sample before fitting. Apply the same projection, error and selection procedures to each model. If a Newtonian model with an independently constrained companion fraction predicts both the median and the fast tail in the test sample, those observations require no extra attraction. Report any persistent residual with its uncertainty. Specialists should assess the orbit distribution, the Galactic external field and instrumental systematics.

## Open problems

1. **Check the projection.** Generate a circular orbit in the plane of the sky. Without noise, expect $u=1$. Quadrupling only the estimated mass should halve the result. Vary inclination and phase to isolate the effects of projection.
2. **Measure chance alignments.** Apply identical astrometric cuts to the main and shifted catalogs below. Tabulate counts by bin before and after selection. Check how the catalogs were constructed and normalized before estimating contamination. The shifted catalog does not simulate unresolved close companions.
3. **Cross the methods.** Apply two selections and two velocity statistics in all four combinations to one parent sample. Calibrate on the higher-acceleration subset before examining the low-acceleration results. Record the systems lost at each step and why.

## Sources

- [El-Badry, Rix and Heintz's Gaia eDR3 binary catalog](https://zenodo.org/records/4435257) is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use `all_columns_catalog.fits.gz` and the control `all_columns_catalog_shift.fits.gz`. See the [catalog construction paper](https://academic.oup.com/mnras/article/506/2/2269/6131876).
- This catalog supports a methods test. To reproduce a DR3 study, match its release, additional observations and selection rules. Papers are cited for context. Third-party materials retain their own licenses.

## Requirements

Specify the catalog version, pair IDs, mass source, distance and velocity units, coordinate projection and error propagation. Preserve denominators and report the order of cuts, code or calculation steps. Give seeds and injected parameters for simulations. AI can repeat calculations and check controls. Interpreting the physics requires expertise in astrometry and dynamics.
