# How can we divide space into equal volumes with the least surface area?

## Background

Regular hexagons divide the plane into equal areas with the least average perimeter. How can we divide three-dimensional space into equal volumes with the least wall area per cell? The optimum is still unknown.

Imagine filling space with soap bubbles of equal volume. Assume that each unit of film area uses the same amount of material and ignore extra material at junctions. The cells can have different shapes and curved walls, but must fill space without gaps or overlaps. A sphere minimizes the area of a single cell, yet equal spheres cannot fill space.

In 1887 Kelvin proposed repeating one type of fourteen-faced cell with slightly curved faces. Over a century later, Weaire and Phelan saved another **0.34%** of the area by combining two shapes. A cubic period contains two cells with twelve faces and six with fourteen. Can we do better?

**How do we compare foams?** Let V be the volume of each cell and A the average full surface area per cell. Minimize the dimensionless quantity **S = A / V^(2/3)**. Each shared wall belongs to the surfaces of both cells. If a period contains n cells and its walls have total area F counted once, then A = 2F/n. Doubling every length multiplies area by four and volume by eight, leaving S unchanged.

| Partition | S | Basis |
|---|---:|---|
| Cubes | 6 | Six square faces |
| Regular truncated octahedra with flat faces | 5.314740 | From the coordinates below |
| Kelvin foam with curved faces | About 5.3063 | Numerical estimate |
| Weaire–Phelan foam | About 5.288339 | Numerical estimate, global optimality open |

## Goals

- Find a partition that uses less film than Weaire–Phelan, or prove that a class of partitions cannot beat it.
- Raise the lower bound on area for all partitions or a specified class, narrowing the gap to known constructions.
- Determine which deformations could save area and when improvement requires a change in the pattern of neighbours or the period.

## Criteria

- A feasible construction gives an **upper bound** on the minimum. To prove that one construction beats another, show that its area upper bound lies below the other's lower bound. Differences in the last digits require error analysis.
- A **lower bound** must cover the entire stated class. Local minimality for a fixed period leaves open larger periods and other structures. A search that finds no improvement can only speak for the cases it covered.
- AI can search, recompute areas, check how cells fit and examine arguments. Specialists should review error bounds for curved surfaces, admissibility of deformations and proofs that pass from local to global results.

## Open problems

**Start with one cell.** Take the convex hull of all permutations and independent choices of signs of (0, ±1, ±2). It has 24 vertices and 36 edges of length √2. Six squares and eight regular hexagons give surface area 12 + 24√3. Join the centre to each face. The six square pyramids have combined volume 8 and the eight hexagonal pyramids have combined volume 24, giving V = 32. If you get S near 2.65737, check whether you counted only one side of each wall.

| Direction | A first independent contribution |
|---|---|
| [Search for a better foam](../pages/kelvin-search.md) | Change which cells meet while keeping equal volumes. Give a reproducible construction and an upper bound on area. |
| [Double the period from eight cells to sixteen](../pages/kelvin-double.md) | Deform adjacent copies in opposite directions and test whether a deformation forbidden by the eight-cell period can save area. |
| [Raise the lower bound](../pages/kelvin-bound.md) | Use the fact that neighbours share the same film to improve on the single-sphere bound for a class of partitions. |

## Sources

- [Hales's honeycomb theorem](https://arxiv.org/abs/math/9906042), [history and illustrations of Kelvin's problem](https://kenbrakke.com/kelvin/kelvin.html) and [Weaire and Phelan (1994)](https://doi.org/10.1080/09500839408241577). Articles and figures retain their own licences.
- [OpenPhysics-Bench problem 22](https://openrsi.foundation/openrsi-physics/tasks/kelvin-foam/) gives the numerical benchmarks for curved foams. We cite its public description. Its limit on period size does not apply here.
- [Project Kelvin](https://github.com/rathmango/project-kelvin) provides public constructions and verification code (Apache 2.0). A [preprint on local minimality for a fixed cubic period, version 2](https://hexagonmath.org/2612.02396v2) (CC BY 4.0) reports a result for the eight-cell period. We have not independently verified its proof or certificates.

## Requirements

1. State the class of partitions, the equal-volume constraints and how walls are counted. Report S as defined above. For nonperiodic partitions define the large-region average and treatment of boundaries.
2. For a construction, give the geometry and gluing data needed to rebuild it. Check individual volumes, joins across boundaries, gaps and overlaps. For numerical work report errors, mesh or arithmetic precision and a check against a known example.
3. Distinguish numerical leads from proofs. Cite the literature and records used, identify software versions, give reproducible steps and state what remains unchecked. Supply the data or public access instructions needed for independent verification.
