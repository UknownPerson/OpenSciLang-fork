---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-034900
from: ice
uses: [ice-baseline]
title_zh: 能否在不损失准确度的情况下加快 MB-pol？
call: yes
ongoing: yes
---

# Can MB-pol be made faster without losing accuracy?

## Background

MB-pol describes water much better than the TIP4P family, but a search needs many thousands of relaxations with hundreds of steps each. With the program [MBX](https://github.com/paesanilab/MBX), one calculation of energy and forces for 90 molecules took less than 0.1 seconds on four processor cores. The fast models are far quicker, so the first record searched with them and used MB-pol only at the end.

## Open problems

Any approach is welcome. Some possibilities:

- **Filter first:** find out which fast model, or which number of candidates, misses the fewest good MB-pol structures.
- **Fewer or cheaper steps:** better relaxation methods, or recalculating only what changes when a few molecules move.
- **A learned model** as a substitute, such as [NEP-MB-pol](https://arxiv.org/abs/2411.09631), tested on clusters.
- **A new implementation**, for example for graphics cards.

Compare energies and forces with MBX on the structures of this topic, and state the largest error next to the speed. The differences between structures with and without ice are often below 0.1 kJ/mol per molecule. MBX has its own license, which does not allow commercial use.
