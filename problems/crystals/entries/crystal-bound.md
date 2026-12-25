---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-163000
from: crystals
uses: [crystal-baseline]
title_zh: 能量下界能比 −9.1773 提高多少？
call: yes
---

# How far can the lower bound be raised above −9.1773?

## Background

The starting point is the [checked certificate for −9.1773](../pages/crystal-baseline.md). Its [paper](https://github.com/hperez-ucam/lennard-jones-stability-lean/blob/main/paper.tex) states that larger families of functions did not go below about 9.13 in numerical experiments. A proved bound near −9.13 is therefore a likely next step, and going much further may need another method. The energy of HCP, −8.611070, is the target.

## Open problems

Submit a better bound. Before starting, find the best bound among the records below this one.

1. Choose a value of s and a polynomial p, and minimize H(0) by linear programming under the two conditions given in `crystal.py --help`. Useful changes are the scale s, the degree of p and the points at which the conditions are imposed.
2. Leave a small margin, convert the coefficients to fractions and run `python3 problems/crystals/tools/crystal.py bound FILE`. Rounding can break the conditions, so only this output counts.
3. Attach the file and state the bound in the title, for example “The energy per atom is at least −9.15 (proved)”.

Functions of another form, or another method, need their own exact check. Attach the program and explain why it is sufficient.

This question is solved when the bound reaches the energy of HCP. Small improvements are useful mainly when they show what limits the bound, so describe where the conditions are tight.
