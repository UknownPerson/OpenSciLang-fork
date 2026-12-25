---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-163200
from: crystal-bound
uses: []
title_zh: 加入三个原子之间的条件，能否得到更好的下界？
call: yes
---

# Can conditions on three atoms give a better lower bound?

## Background

If atom A is close to B, and B is close to C, the distance between A and C is restricted. Linear programming on pair distances ignores this. Three-point bounds include it through semidefinite programming. Cohn, de Laat and Salmon used them to [improve bounds for sphere packing](https://arxiv.org/abs/2206.15373) in dimensions 4 to 7 and 9 to 16. No three-point bound for this energy problem in three dimensions was found in the search made for this topic.

## Open problems

1. Formulate a three-point bound for the energy per atom that holds for any finite number of points. Explain how large distances are handled.
2. Calculate it numerically in a small case, and compare it with linear programming at the same degree.
3. Convert a numerical solution into an exact certificate, and write a program that checks it.

Each step can be submitted separately. A geometric condition that excludes a distance distribution allowed by linear programming is also a result. A proof that a formulation gives no improvement is useful as well.
