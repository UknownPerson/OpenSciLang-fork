# Is there a limit to the intensity of turbulence near a pipe wall?

## Trial status

This topic is in a trial phase. Its content and rules may change.

## Background

Fast water in a smooth pipe is turbulent, with strong velocity fluctuations near the wall. Relative to a velocity scale set by wall friction, does their intensity approach a limit as the flow speeds up, or keep growing slowly?

[Earlier simulations by Pirozzoli and colleagues](https://doi.org/10.1017/jfm.2021.727) saw no saturation of logarithmic growth up to a friction Reynolds number of about 6,000. A [later study](https://doi.org/10.1017/jfm.2024.467) extended the range to about 12,000 and used velocity spectra to argue for a finite limit. [Chen and Sreenivasan](https://pmc.ncbi.nlm.nih.gov/articles/PMC12054831/) proposed a scaling based on bounded dissipation. A curve can keep rising over the observed range and still approach a limit.

## Goals

Restrict the comparison to fully developed incompressible flow in smooth circular pipes. Use a common definition of the inner peak to determine which growth laws the data distinguish and how precise a new measurement would need to be.

## Criteria

For pipe radius $R$, friction velocity $u_\tau$ and kinematic viscosity $\nu$, define $Re_\tau=u_\tau R/\nu$. At distance $y$ from the wall, write $y^+=yu_\tau/\nu$. Take $P$ as the peak of the axial velocity variance $\langle u_z'^2\rangle/u_\tau^2$ within $5\le y^+\le40$. This window is a comparison convention. Test sensitivity to its limits.

Start with two baselines, $P=a+b\ln Re_\tau$ and $P=c-d\,Re_\tau^{-1/4}$, with positive $b,d$. If the predictions for reserved cases differ by less than the uncertainty, report that the data do not distinguish them. Better predictions over a finite range cannot establish the infinite-Reynolds-number limit.

## Open problems

1. **Locate the same peak.** Read cases B through G from `stat_new` in the database below. Column 1 is $y^+$ and column 4 is the normalized axial variance. Report peak heights and locations using the grid maximum and a quadratic through three points around it. Flag any maximum at the window edge to avoid switching to the outer peak.
2. **Test extrapolation.** Fit both curves on B through E only. Save predictions for F and G before scoring absolute errors. Generate noiseless data from each curve to check that the analysis identifies the generator. Disclose prior exposure to F or G.
3. **Estimate uncertainty.** Compare C, C-FY, C-L and C-LL to examine grid and pipe-length effects separately. Estimate time-averaging uncertainty independently. If resolution is insufficient, give the predicted separation at the next proposed condition.

## Sources

The [Sapienza pipe flow database](https://newton.dma.uniroma1.it/pipe/) provides profiles, case parameters and column definitions. The [database license](https://newton.dma.uniroma1.it/) is CC BY 4.0. Cite the corresponding papers listed there, including [Pirozzoli 2024](https://doi.org/10.1017/jfm.2024.467) for cases B through G. Papers are cited for context. The data license does not cover paper figures.

## Requirements

Give file names, release, tabulated $Re_\tau$, peak extraction rule, fit weights and reserved cases. Keep identically named cases from different releases separate. Distinguish variance from root mean square, and radius from diameter. AI can extract profiles and fit curves. Fluid dynamicists should assess resolution, sample independence and physical extrapolation.
