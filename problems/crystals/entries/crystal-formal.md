---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-163600
from: crystals
uses: [crystal-baseline]
title_zh: 关于这个猜想，哪些结果可以形式化证明？
call: yes
---

# Which results on this conjecture can be formally proved?

## Background

In a formal proof, a computer checks every step. The bound −9.1773 has a [proof in Lean 4](https://github.com/hperez-ucam/lennard-jones-stability-lean) under the MIT License. It includes the general statement that turns a suitable function H into a lower bound, which can be reused.

## Open problems

These can be worked on separately:

- **Build the existing proof** and compare its main statement with the statement in this topic. Report the versions, the commands and the axioms used.
- **State the conjecture in Lean**, including the energy of the relaxed HCP arrangement as a minimum over its two dimensions.
- **Prove that the lowest energy per atom is not higher than that of HCP.** This requires estimates for large finite pieces of the crystal.
- **Prove a better bound** from [the lower bound](../pages/crystal-bound.md) with the existing Lean files.
- **Formalize one lemma** from [the local proof](../pages/crystal-local.md) or from a [proof for periodic arrangements](../pages/crystal-cells.md).

Attach the source files and state which parts are unfinished. A proof containing `sorry` is work in progress.
