---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-034900
from: ice
uses: [ice-baseline]
title_zh: 振动和温度是否使小团簇更容易成为冰？
call: yes
ongoing: yes
---

# Do vibrations and temperature favor ice in small clusters?

## Background

The lowest energy ignores that molecules always vibrate, even at absolute zero. The energy of these vibrations depends on the structure. At higher temperature, entropy matters as well, and a cluster is a mixture of many structures. The [first record](../pages/ice-baseline.md) contains a first estimate for one pair of clusters. The [published calculation](https://doi.org/10.1073/pnas.1914254116) for 70 to 293 molecules used a similar approximation at 100 and 150 K.

## Open problems

- Calculate the vibrations for more pairs and sizes, for example with `mbpol.py vibrations`, and test how far the harmonic approximation can be trusted.
- Include several low-energy structures and arrangements of the hydrogen atoms instead of one of each kind.
- Go beyond this approximation with molecular dynamics, parallel tempering or path integrals.
- Compare the result for heavy water, whose vibrations have less energy. A difference between the two could be tested in an experiment.
