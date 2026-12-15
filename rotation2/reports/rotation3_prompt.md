# Mission: Rotation-III: The Implementation Reality Audit

## Context you must read first

- Repository: https://github.com/nikolas-sapa/rotation-geometry (v2.0.0 release, `rotation2/` directory)
- v1 paper: "Rotations Are Not Independent", https://doi.org/10.5281/zenodo.25014883
- Key files: `rotation2/reports/verdict.md`, `rotation2/reports/ogilvie_row_report.md`, `rotation2/reports/fhe_row_report.md`, `rotation2/reports/venue_strategy.md`

## Established facts you inherit (do not re-prove)

Rotation-II proved across three rows, three regimes, two estimator lineages:

1. Rotation-independence in hybrid-attack cost models is mathematically false but operationally exact-or-absorbed for **random** dropped-column implementations. No published cost number moves.
2. **Structured layouts are dangerous**: contiguous/periodic dropped columns lose 5-8 bits of attack cost end-to-end, and the loss grows with ring degree. The mechanism is pair-correlation inflation (up to 10^14x) collapsing the union expansion.
3. The Hou-Jiang estimator silently caps rotation amplification by cost balancing; Ogilvie's does not.

## The open question that decides everything

**Does any real hybrid-attack implementation, benchmark harness, or parameter-selection artifact actually use structured coordinate geometry?**

If yes: published security estimates for those parameters are wrong in a direction and magnitude nobody has measured, and that is a press-worthy, citation-worthy positive result. If no: the boundary is confirmed as purely theoretical and the negative-audit story is complete. Either outcome is publishable; the first outcome is big.

## Workstream 1: Audit every available implementation

Targets, in priority order:

1. `identitymapping/enhanced_hybrid_attack` — the actual attack code (not just estimator). Read `attack.py` and all coordinate/rotation selection logic. Established clue: around line 435 the code may "pick columns based on the secret"; benchmark logs show nonconsecutive rotation indices (70, 356, 718...). Determine exactly: how are the zeta dropped columns chosen? How are rotations ordered? Is anything secret-dependent, sorted, or sequential?
2. `TabOg/mlwe-hybrids` — the `PrimalHybrid/simulations` code, same questions.
3. The original hybrid attack lineage: Wunderer's thesis code, Murphy-Player, any public GPU solver implementations.
4. FHE library parameter-selection artifacts: OpenFHE, HElib, Lattigo parameter tables and any embedded estimator scripts. Do any of their internal tools enumerate coordinates or rotations structurally?
5. Hardware/optimized implementations: FPGA/GPU lattice attack papers often impose memory-layout-driven coordinate ordering. Check whether any published implementation orders coordinates by index for coalesced memory access.

For each: extract the exact coordinate-selection and rotation-order logic, classify as random/pseudorandom/structured/adaptive, and record file, line, commit hash.

## Workstream 2: Quantify any structured case found

If any implementation uses structured or semi-structured geometry:

- Extract its exact structure (not the contiguous worst-case: the real one).
- Compute the exact or Monte Carlo union-of-rotations probability under that structure.
- Recompute the affected published cost rows end-to-end using the Rotation-II cost model.
- Report bit-level deviations with confidence intervals.
- Determine which published parameter sets (if any) inherit the wrong estimate.

## Workstream 3: The adaptive/secret-dependent frontier

Rotation-II analyzed static geometry only. If dropped columns or rotation order depend on the observed secret or samples (as line 435 of attack.py hints), the independence question becomes harder: the geometry is itself a random variable correlated with the hit events. Formalize this. Either prove absorption still holds or find the regime where adaptivity breaks it.

## Workstream 4: Estimator archaeology

Map every cost estimate in the lattice-estimator and the published tables back to the rotation model used. Produce a public registry: which rows assume independence, which cap rotations, which ignore rotations. This is citable community infrastructure regardless of outcome.

## Integrity requirements

- Same standards as Rotation-II: pinned commits, seeds, hashes, machine-readable outputs, negative controls.
- Do not claim any implementation is insecure without end-to-end recomputation.
- Coordinate with the implementation authors' intent: structured ordering chosen for engineering reasons is not malpractice; the audit measures consequences, not blame.
- No public disclosure of a real affected parameter set before the affected authors have been notified. Prepare the notification drafts as part of the deliverables.

## Deliverables

1. Implementation audit registry (machine-readable + human-readable).
2. Classification of every coordinate/rotation selection logic found.
3. If structured cases exist: end-to-end corrected cost rows and affected-parameter analysis.
4. Adaptive-geometry analysis (formal or computational).
5. Publication decision: positive correction paper, or completion of the negative audit.
6. Author-notification drafts if any real case is found.
