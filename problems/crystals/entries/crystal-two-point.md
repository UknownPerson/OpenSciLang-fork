---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-163100
from: crystal-bound
uses: [crystal-baseline]
title_zh: 线性规划方法最多能给出多好的下界？
call: yes
---

# What is the best lower bound that linear programming can give?

## Background

The present method uses only distances between pairs of atoms. A set of distances can satisfy all its conditions even if no real arrangement of atoms has them. The method may therefore stop before it reaches the energy of HCP, and no better choice of the function would help.

## Open problems

Find the limit of the method, and prove a value that it cannot exceed.

- **Numerical:** increase the degree of p and vary s, and report how the optimum converges. State the precision of the solver.
- **Proof:** use the dual problem. Construct a distribution of pair distances ρ on r > 0, not negative, such that the point at the origin together with ρ has a non-negative Fourier transform. The sum of V over ρ, divided by 2, is then an upper limit for every bound of this kind. Verify both conditions rigorously for all frequencies, not only on a grid.

A limit clearly below −8.611070 shows that a complete proof needs further conditions, such as [conditions on three atoms](../pages/crystal-three-point.md). Every arrangement of atoms gives such a distribution, so −8.611070 is a limit already. A useful result is lower.
