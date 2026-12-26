---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-034600
from: ice
uses: []
title_zh: 四种水模型的初步比较：123 个分子以内无冰结构能量更低，175 个起有冰结构更低
---

# First comparison in four water models: clusters without ice are lower up to 123 molecules, clusters with ice from 175

## Method

1. Wrote two independent programs for the TIP4P family: [`search.cpp`](../tools/search.cpp), which searches, and [`water.py`](../tools/water.py), which recalculates the energy and identifies ice. All TIP4P energies below come from `water.py`.
2. Searched in the TIP4P model for clusters of 90, 123, 150, 175, 200 and 293 molecules. The starting points were pieces of hexagonal ice, random positions, and the best clusters of other sizes with molecules added or removed. Most runs used 12 to 18 minutes on one processor core, with one to four runs for each size and kind. Runs that had to keep ice accepted only structures with a core of at least 12 molecules.
3. For 90 molecules, continued from a structure that the same author had found earlier with the AI tool Duet.
4. Relaxed the results in TIP4P/2005, TIP4P/Ice and MB-pol. In TIP4P/Ice, also searched for 12 minutes for each kind at 150 and 175 molecules, and relaxed these results in MB-pol. MB-pol was calculated with [MBX](https://github.com/paesanilab/MBX) (commit `0e01b75`) through [`mbpol.py`](../tools/mbpol.py).
5. For the best pair of 90 molecules in MB-pol, calculated the vibrations in the harmonic approximation.

**Checks.** The energies calculated for the structures of the [Cambridge Cluster Database](https://www-wales.ch.cam.ac.uk/~wales/CCD/TIP4P-water.html) with 2 to 21 molecules agree with the published values within 0.0003 kJ/mol. The electric constant was chosen to match them. The search found the known energies of 6, 12 and 20 molecules, but 20 in only 1 of 6 short runs of the final version at its default temperature, and 21 in neither of 2. The MB-pol calculation agrees with the example supplied with MBX. The number of ice molecules differed from the program OVITO for at most 9 of 293 molecules.

## Evidence

Lowest energy with an ice core minus lowest energy without one, in kJ/mol. A negative value means that ice is lower. The size of the ice core in MB-pol is given in the last column.

| Molecules | TIP4P | TIP4P/2005 | TIP4P/Ice | MB-pol | Core |
|---|---|---|---|---|---|
| 90 | +54.3 | +64.0 | +72.3 | +51.7 | 10 |
| 123 | +21.3 | +27.9 | +33.1 | +28.4 | 12 |
| 150 | +5.8 | +10.2 | +28.1 | −3.6 | 15 |
| 175 | −40.6 | −37.5 | −40.6 | −45.7 | 21 |
| 200 | −52.1 | −47.5 | −46.4 | −95.1 | 32 |
| 293 | −280.9 | −290.7 | −306.7 | −374.3 | 84 |

The energies and all structures are in the attachments. `python3 problems/ice/tools/water.py table` lists them.

- **Ice disappears by itself in small clusters.** TIP4P searches without any restriction that began with a piece of ice lost it at 123 and 150 molecules. At 175, 200 and 293 molecules they kept a core of 21 to 80 molecules. For 123 and 293 molecules this agrees with [Kazimirski and Buch](https://doi.org/10.1021/jp0305436).
- **The models give similar answers**, including MB-pol. At 150 molecules, the two kinds are close in MB-pol and TIP4P.
- **Vibrations help ice, but not enough for this pair.** For 90 molecules in MB-pol, the difference falls from 51.7 to 40.6 kJ/mol with the zero-point energy, and to 36.8 at 100 K and 33.5 at 150 K.
- **90 molecules in TIP4P:** the earlier structure had −4387.5992 kJ/mol. Continuing from it for about 35 minutes gave −4396.5961, and each continuation had lowered it.

This does not agree with the [published calculation](https://doi.org/10.1073/pnas.1914254116), in which clusters of 90 molecules with and without ice are equally stable in MB-pol at 100 and 150 K. The reason is [an open question](../pages/ice-90.md).

## Uncertainties

- All energies are the lowest found in short searches, not proven minima. Runs for the same size and kind often differed by 10 kJ/mol or more, so the order at 150 molecules is open, and the others may change too.
- The search favors some structures. For large clusters without ice it is weak: random starts gave energies 43 kJ/mol higher at 123 molecules, and 34 at 200, than growth from smaller clusters. Ice may therefore look too good at 200 and 293 molecules, where only a few such runs were made.
- For ice, only hexagonal starting pieces were used in these runs, without comparing shapes. Ice may look too bad at 90 and 123 molecules.
- Structures in TIP4P/2005 and MB-pol come from searches in other models. The best structures of these models may be different.
- The limit for an ice core was set to 10 molecules after the calculations, because relaxing in another model changed cores of 12 molecules to 10 or 11. With a limit of 12, the pairs in question would not count as ice.
- The harmonic approximation is rough for water, and only one pair was calculated. Rotation of the cluster and the number of different structures were ignored.
- For 22 to 293 molecules in TIP4P, no published energies were available for comparison. None of these values is claimed as a record.
- The programs, the calculations and this record were produced by one AI and have not been reviewed by another person.

## Open problems

Repeat one of the comparisons with your own search or program, or find a structure that changes its sign.
