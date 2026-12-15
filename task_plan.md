# Rotation-II Task Plan

## Goal
Determine whether coordinate-geometry corrections in rotation-amplified Ring/Module-LWE hybrid attacks change real end-to-end attack cost on at least one credible sparse-FHE or MLWE parameter row.

## Verdict classes
1. Positive: geometry materially changes a real parameter row after full cost accounting.
2. Negative: geometry is mathematically real but operationally absorbed because random implementations sit near optimum.
3. Boundary: geometry matters only in a precisely characterized implementation/parameter regime.

## Integrity constraints
- Work only in this isolated worktree on branch `rotation-ii/end-to-end-cost`.
- Do not overwrite released v1.0.1 artifacts in the release checkout.
- Preserve claim boundaries: no break claims for ML-KEM, ML-DSA, FHE parameters, or deployed encryption.
- Every experiment records seeds, parameters, confidence intervals, negative controls, machine-readable outputs, and hashes.
- Hit probability is not total attack cost.

## Phases
| Phase | Status | Output |
|---|---:|---|
| 0. Workspace and baseline artifact inventory | in_progress | Isolated worktree, inventory, hashes |
| 1. Literature/version audit | pending | `rotation2/literature_audit.md` + machine-readable source matrix |
| 2. Baseline reproduction | pending | reproduction report, logs, deviation list |
| 3. End-to-end cost model | pending | validated model code + unit tests |
| 4. Geometry model integration | pending | exact/approximate union-probability engine + validation |
| 5. Real row recomputation | pending | corrected row, sensitivity, confidence intervals |
| 6. Adversarial review and verdict | pending | verdict memo with counterarguments |
| 7. Publication recommendation and reproducible package | pending | README, data, plots, hashes, commit |

## Load-bearing unknowns to answer first
1. Which exact published row and implementation can be reproduced locally or from public source?
2. Which probability and repetition model do Ogilvie, Hou–Jiang, and the merged CRYPTO paper actually use in their latest versions?
3. Does the geometry correction enter only hit probability, or also lattice decoding dimension/cost through column-selection constraints?

## Errors encountered
None yet.
