# Phase 2 report: large sparse-FHE row `c25_param_15`

## Verdict for this row

**Negative for implementation-faithful random geometry, with a larger contiguous-geometry boundary than the benchmark row.**

Coordinate geometry does not move the end-to-end cost of the Hou–Jiang enhanced hybrid attack on `c25_param_15` (n=2^15, q=2^767, sparse ternary weight 192) when dropped columns are random. Frozen and reoptimized corrected costs are bit-identical to the uncorrected baseline. The contiguous stress layout loses about **+7.96 bits** end-to-end, a larger boundary effect than the +5.06 bits of the small benchmark row.

## Baseline reproduction chain

1. Transparent float64 replica of the enhanced estimator cost model (`rotation2/code/hj_replica.py`), including GSA shape, MATZOV reduction cost, shell accumulation, rotation bound cap, amplified probability, integer repetitions.
2. Fixed-point validation against real Sage (Docker, pinned digest) at five points, all exact to printed precision. Crucially at the row optimum: Sage rop log2 `128.8011416897568` vs replica `128.801142`; beta 328, eta 21, zeta 3627, hw 7, d 58142, repetitions 1, all exact.
3. Full optimization in the replica: egv **128.801** vs published CSV **128.83**; gv **139.520** vs published **139.60**. Deviations: finer refinement grid can only lower cost slightly; float64 vs exact arithmetic; deterministic scan instead of `local_minimum`. Documented in the replica module.

## Why this row is the ideal stress test

At the egv optimum the success probability is a **pure rotation-amplified hit union**: eta=21 means no Babai probability factor enters. Exactly:

- single-rotation shell probability `p_S = 0.00017725713691620342` (exact, hypergeometric, shells 0..7)
- independence union over all 32768 rotations: `0.9969992010530156`
- repetitions: 1, because union >= 0.99

The row sits near the integer-repeat boundary: union below 0.99 would force 2 repetitions and double the cost. A geometry correction of only about 0.7% relative could in principle flip a full bit. If geometry mattered anywhere in random implementations, it would matter here.

## Monte Carlo evidence

60,000 paired secrets, seed 20261216, all 32768 rotations, hit threshold hg=7:

| design | union hit probability | vs independence 0.997000 | repetitions | frozen total cost |
|---|---:|---:|---:|---:|
| random-impl-0 | 0.996950 | -0.00005 | 1 | 2^128.8011 |
| random-dispersion-1 | 0.997283 | +0.00028 | 1 | 2^128.8011 |
| random-dispersion-2 | 0.996883 | -0.00012 | 1 | 2^128.8011 |
| contiguous stress | 0.018350 | -0.97865 | 249 | 2^136.7611 |

Random dispersion straddles the independence prediction in both directions: failure-probability ratios 1.016, 0.905, 1.039. There is no systematic degradation. The margin above the 0.99 threshold (about 0.007) is roughly 30 standard errors of the Monte Carlo noise, so the repetition-count conclusion is statistically robust.

## Reoptimization

Fully reoptimized corrected cost, using failure-ratio transfer across candidates and scanning the optimum neighborhood: bit-identical `2^128.8011` for all three random designs. The optimum does not move (beta 328, zeta 3627, hw 7). Even in the worst dispersion case the union stays above the repetition threshold, and the integer-repeat floor absorbs the entire correction.

## Contiguous boundary

The contiguous layout collapses the union to 0.01835 because cyclic shifts of a contiguous 3627-block overlap almost perfectly. Corrected frozen cost `2^136.7611`: **+7.96 bits end-to-end**. The effect is larger than on the small benchmark row because the rotation count is larger and the hit threshold is deep in the tail. This is a real implementation-dependent boundary, not a property of random implementations.

## What this adds to the Rotation-II verdict

- Two independent rows, two parameter regimes (n=1024 dense-drop, n=32768 sparse-drop), same operational conclusion: random geometry is absorbed, contiguous geometry is catastrophic.
- The large row was explicitly in the worst-case regime for absorption (pure union probability, no Babai dilution, razor-thin repetition margin). Absorption still held.
- The estimator-discovery from phase 1 (effective rotation cap) does not trigger here: bound = 32768 full ring degree, because a single BDD call is far cheaper than BKZ at these sizes.

## Limitations, honestly stated

1. The replica is not the upstream optimizer: fixed points match Sage exactly, but the full-search path differs slightly (documented). Published-row agreement within 0.03-0.08 bits supports the replication.
2. Failure-ratio transfer across reoptimization candidates is an approximation; it is conservative here because the final optimum was verified directly.
3. Ogilvie-lineage rows (different estimator base, no rotation cap, MITM square-root variants) remain unaudited. Her final tables already report small rotation contributions for Kyber/ML-KEM.
4. Memory and parallelism penalties remain qualitative: the rotation batch in the real GPU solver parallelizes across devices, and the estimator already charges linear marginal cost per rotation, which is pessimistic for the attacker. Geometry does not change memory requirements.
5. Monte Carlo measures the support-hit union only. Decoding success dependence across rotations is assumed independent of geometry, matching both upstream models.

## Artifacts

- `rotation2/code/hj_replica.py`, `fhe_row_baseline.py`, `fhe_geometry_mc.py`, `fhe_corrected_cost.py`
- `rotation2/data/fhe_baseline_replica.json`, `fhe_geometry_mc.json`, `fhe_corrected_cost.json`, `fhe_reopt_refined.json`
- `rotation2/logs/sage-fhe-fixedpoint.log`, `sage-fixedpoints.log`, `fhe-geometry-mc.log`
