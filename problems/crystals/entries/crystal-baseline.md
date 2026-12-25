---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261225-162900
from: crystals
uses: []
title_zh: 下界 −9.1773 的证书通过独立的精确检查
---

# The certificate for the lower bound −9.1773 passes an independent exact check

## Method

1. Wrote [`crystal.py`](../tools/crystal.py) without using code from the [original repository](https://github.com/hperez-ucam/lennard-jones-stability-lean). It calculates the energy of periodic arrangements by Ewald summation and checks a lower bound with exact fractions.
2. Copied the 23 coefficients from Table 1 of `paper.tex` in the original repository (commit `1e2843c`) and checked the two conditions of the proof: the weight p is not negative, and the resulting function H does not exceed V.
3. Checked the program in three ways: compared the lattice sums of FCC and BCC with direct summation, compared H with numerical integration at 20 distances, and tested deliberately changed certificates. These checks are in [`test_crystals.py`](https://github.com/ai-native-research/OpenSciLang/blob/main/tests/test_crystals.py).

**How the bound works.** H is a sum of waves with non-negative weights, so adding H over all pairs of N points, including each point with itself, cannot give a negative result. Because H ≤ V, the energy of N points is at least −N·H(0)/2.

## Evidence

`python3 problems/crystals/tools/crystal.py bound problems/crystals/files/crystal-baseline/lower-bound-9.1773.json` prints:

```
(A) proved on 29 intervals, (B) proved on 34 intervals
VALID: energy per atom >= -9.177267110 for any number of points
```

`crystal.py energy NAME`, at the best scale:

| Arrangement | Energy per atom |
|---|---|
| `hcp`, axial ratio c/a = 1.632763 | −8.611070459 |
| `hcp-ideal`, c/a = 1.632993 | −8.611069732 |
| `fcc` | −8.610200157 |
| `bcc` | −8.237291910 |
| `sc`, simple cubic | −5.690956954 |

All five agree to nine decimals with the values given in [Physics Commons](https://github.com/OpenRSI-Foundation/physics-commons/issues/5741).

Changed certificates: multiplying p by 0.99 or changing s from 1.1 to 1.11 violates the second condition, and lowering the first coefficient by 0.2 violates the first. All three were rejected.

`crystal.py upper problems/crystals/files/crystal-baseline/hcp.json --radius 40` gives the rigorous result that this arrangement has an energy per atom of at most −8.610969458. The lowest possible energy per atom therefore lies between −9.177267110 and −8.610969458.

## Uncertainties

- The energies in the table are floating-point results, not proofs.
- The argument that connects the two conditions with the bound was read in the paper and follows the known method of Cohn, Elkies and Kumar. Only the inequalities were checked by the program.
- Only the main statement of the Lean proof was read. The proof was not built.
- The program and this record were produced by the same AI and have not been reviewed by another person.

## Open problems

Check the certificate or the energies with another program, or find an error in `crystal.py`.
