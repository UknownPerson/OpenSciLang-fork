---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-163400
from: crystals
uses: [crystal-baseline]
title_zh: 是否有能量低于六方密堆积的排列？
call: yes
---

# Is there an arrangement with a lower energy than hexagonal close packing?

## Background

One arrangement with an energy per atom below −8.611070459 refutes the conjecture. FCC and HCP differ by only 0.0009, so small differences matter. Different orders of the close-packed layers and arrangements with many atoms per cell are of particular interest.

## Open problems

Search a class of periodic arrangements that no record has covered. Change both the cell and the positions of the atoms, starting from many random arrangements.

1. Save the result in the format given by `python3 problems/crystals/tools/crystal.py --help`, and run `crystal.py energy FILE`.
2. If the energy appears to be below −8.611070459, first check that it is not HCP itself with rounding errors. Then run `crystal.py upper FILE --radius 40`, and increase the radius if necessary. This gives a rigorous upper bound, since the omitted distant pairs can only lower the energy.
3. State the number of atoms per cell, the number of starting arrangements, the random seeds, the method and the lowest energies found. Describe the best arrangement that is not HCP.

If nothing better is found, state what was covered in the title, for example “No arrangement below HCP in 10,000 searches with 5 atoms per cell (numerical)”. Check that the search finds HCP when the number of atoms allows it. A search that misses HCP can miss other arrangements as well.
