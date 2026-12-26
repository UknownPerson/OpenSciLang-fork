# Can an equal-volume partition use less film than the Weaire–Phelan foam?

## Background

Weaire–Phelan uses two cell shapes and has a mean normalized surface area near 5.288339. More shapes might work together, or cells might meet different neighbours. One feasible repeating partition with provably smaller area would refute its proposed optimality.

## Open problems

Choose a periodic arrangement. Keep individual volumes fixed and compare areas at the same resolution before and after changing which cells meet. Then vary the period box to see whether the improvement depends on its shape. Independently checking a proposed construction is also useful.

Calibrate the calculation on regular truncated octahedra. Use the 24 vertices given in the topic with translation vectors (4, 0, 0), (0, 4, 0) and (2, 2, 2). The fundamental region has volume 32, exactly one cell volume. Rescaling coordinates and translation vectors together must preserve the normalized area.

## Requirements

Give the calculation of every cell volume and the total area. Match the faces across periodic boundaries. A total-volume check alone can miss gaps and overlaps that cancel. If an estimate falls just below the reference value, rebuild the geometry independently and bound the errors before claiming an improvement. Document the structures and precision tried in unsuccessful searches.
