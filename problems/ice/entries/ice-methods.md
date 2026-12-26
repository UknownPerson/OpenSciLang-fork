---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-034900
from: ice
uses: [ice-baseline]
title_zh: 哪种搜索方法能最快找到低能量结构？
call: yes
ongoing: yes
---

# Which search method finds low energies fastest?

## Background

All comparisons in this topic depend on the quality of the searches. The program [`search.cpp`](../tools/search.cpp) moves surface molecules, rearranges hydrogen bonds and relaxes the result. It is a simple first version. In short tests it found the known structure of 20 molecules only in some of the runs.

## Open problems

Improve this program, or write another one. The energies of the [Cambridge Cluster Database](https://www-wales.ch.cam.ac.uk/~wales/CCD/TIP4P-water.html) for up to 21 molecules in the TIP4P model are a good test, since 20 and 21 molecules are difficult.

For a fair comparison, give every method the same computing time and at least 20 random seeds, and report all runs instead of only the best. Attach the program so that others can use it. Methods that did not help are useful results as well.
