# Rotation-II verdict: `Ter_1024_26_w9`

## Verdict

**Negative for the implementation-faithful random-column row, with an explicit contiguous-geometry boundary.**

Coordinate geometry is mathematically real and can dominate cost in a contiguous stress implementation. But on the audited real sparse Ring-LWE benchmark row, the implementation-faithful fixed random coordinate set does not reduce the rotation-hit probability relative to the independence model. It is marginally favorable, leaves the integer repetition count unchanged, and therefore leaves end-to-end cost unchanged at the precision relevant to the published row.

This is not a claim about ML-KEM, ML-DSA, deployed encryption, or all sparse-FHE rows. It is one fully accounted benchmark row.

## Baseline reproduced

Exact fixed-cost Sage reproduction passed:

- rop: `2^50.695461851137914`
- red: `2^49.69640587291248`
- probability: `0.27198059209183156`
- repetitions: `15`
- parameters: `n=1024, q=41223389, w=9, beta=54, zeta=809, h'=2, d=428, m=212`

The inferred effective rotation count is `954.4644`, consistent with the estimator's cost-balancing rotation cap rather than all 1024 rotations.

## Geometry-corrected implementation result

Monte Carlo used 100,000 paired secrets, seed `20261215`.

At the estimator-scale rotation count (`R=955`, nearest tabulated point to inferred 954.46):

| model | union hit probability | total success incl. Babai | repetitions | total cost |
|---|---:|---:|---:|---:|
| independence | 0.320124 | 0.272106 | 15 | 2^50.696217 |
| implementation random columns, consecutive rotations | 0.32169 [0.31880, 0.32459] | 0.273437 | 15 | 2^50.696217 |
| implementation random columns, fixed random rotation order | 0.32065 [0.31776, 0.32355] | 0.272553 | 15 | 2^50.696217 |

The signed hit-probability correction is `-0.0070` bits for consecutive rotations and `-0.0024` bits for random rotation order. Negative here means the actual random geometry is slightly better for the attacker than independence, not worse.

At all 1024 rotations:

| model | union hit probability | repetitions | total cost |
|---|---:|---:|---:|
| independence | 0.338816 | 14 | 2^50.647874 |
| implementation random columns | 0.34018 [0.33725, 0.34312] | 14 | 2^50.647874 |

Again the integer repetition count is unchanged. The 95% Monte Carlo intervals are narrow enough that the repetition decision is robust: at R=955 the upper confidence endpoint remains below the 14-repetition threshold; at R=1024 the lower endpoint remains above it.

## Stress boundary

The contiguous coordinate layout remains catastrophic:

| geometry/model | union hit probability at R=1024 | repetitions | total cost |
|---|---:|---:|---:|
| independence assumption | 0.338816 | 14 | 2^50.647874 |
| contiguous stress geometry | 0.01156 [0.01092, 0.01224] | 467 | 2^55.707798 |

This is a **+5.0599 bit end-to-end cost difference** after integer repetitions and marginal rotation-cost accounting. It confirms that support-hit geometry can survive full cost accounting when the coordinate design is adversarially periodic/contiguous. It does not apply to the implementation-faithful random dropped columns audited here.

## Cost-accounting findings

1. Integer repetitions dominate the conversion from probability to cost. Small probability corrections do not move cost unless they cross an integer-repeat boundary.
2. The estimator's effective rotation count is cost-capped near 954 rotations for this row, not 1024. Full-cost reoptimization weakly prefers 1024 rotations because that crosses the 14-repetition threshold: `2^50.647874` versus `2^50.696217`, a 0.0483 bit difference.
3. The correction does not amplify under reoptimization for random columns. Both frozen and reoptimized costs remain unchanged between independence and paired geometry Monte Carlo.
4. Marginal rotation cost was modeled linearly, as in the upstream `bound*|S|*Tbdd` estimator term. A real batched GPU implementation may have lower marginal cost; that would make large rotation counts even more attractive and further weaken any small adverse probability correction.
5. Memory and parallelism penalties were not numerically modeled because the upstream row exposes no memory field. This is a limitation, but there is no evidence in the audited row that geometry changes memory requirements.

## Pair-law and higher-order terms

For the implementation random coordinate set at effective rotation count 954:

- first-order union mass `R p_S = 0.385363`
- exact pair-intersection sum over the rotation-prefix shift multiset = `0.072107`
- Bonferroni second-order lower bound = `0.313256`
- Bonferroni first-order upper bound = `0.385363`
- paired Monte Carlo hit probability at nearby R=955 = `0.32169`

The second-order lower bound is close to the observed union probability but still below it, showing that third- and higher-order terms are nonzero. Bonferroni truncation is useful as a diagnostic but is not a substitute for paired Monte Carlo at this row.

## Publication recommendation

Recommended form: **definitive negative methodological audit with a boundary section**, not an attack-estimator correction paper.

Exact claim boundary:

- Supported: Hou-Jiang-style independence equates distinct random experiments; exact dependence is real; contiguous coordinate geometry can materially change end-to-end cost.
- Supported for this row: implementation-faithful random geometry does not materially change cost after integer repetitions and rotation-count reoptimization.
- Not yet supported: any claim about large sparse-FHE rows, Kyber/ML-KEM production security, Ogilvie's final table, or all random implementations.
- Required before broader publication: at least one large FHE row from Table 5.1 and one Ogilvie lineage row, because those use different estimator bases and rotation-cost accounting.

## Machine-readable evidence

Primary output: `rotation2/data/ter1024_w9_end_to_end.json`

Canonical JSON sha256: `2a0f58d954d96cbb0f8ab9090cc906d9270b106449b2f4fa0e03508ffc7205eb`

Plot: `rotation2/plots/ter1024_cost_vs_rotations.svg`


## Phase 2 update: large sparse-FHE row `c25_param_15`

The phase-1 verdict is strengthened by a large Hou-Jiang FHE row (`n=2^15, q=2^767, h=192`), the regime where the published enhanced-hybrid gaps originate.

- Transparent replica of the enhanced estimator validated against real Sage at the exact optimum (rop log2 `128.8011417` both sides).
- Full optimization: egv `128.801` vs published `128.83`; gv `139.520` vs published `139.60`.
- This row is a pure rotation-union stress test: no Babai dilution, success probability `0.9970` under independence, only `0.007` above the repetition-doubling threshold.
- Paired Monte Carlo (60k secrets): random implementations `0.9969-0.9973`, statistically indistinguishable from independence; repetitions stay 1; frozen and fully reoptimized corrected costs are bit-identical `2^128.8011`, delta `0.0` bits.
- Contiguous stress geometry: union `0.01835`, 249 repetitions, cost `2^136.7611`, **+7.96 bits end-to-end**.

Combined verdict across both rows: **negative for random implementations, with a precisely characterized contiguous/periodic implementation boundary**. The boundary effect grows with ring degree and tail depth. See `rotation2/reports/fhe_row_report.md`.


## Phase 3 update: Ogilvie-lineage row and regime unification

Ogilvie SHIP row (n=8192, h=31) reproduced exactly with her own estimator at the exact pinned submodule commit (ring_no_mitm 2^130.6583941, ring_estimator_mitm 2^117.4797904, ring_square_root_mitm 2^113.0408869 — all matching her published prints). This is the anti-saturated regime: tiny probabilities, continuous cost scaling, no integer-repeat absorption. Exact second-order union analysis shows the independence model is exact to one part in 10^13 for random geometry, because the union is dominated by the geometry-independent first-order term np. Contiguous geometry inflates pair terms by 10^14 and collapses the expansion itself.

**Final verdict across three rows, three regimes, two estimator lineages: negative for random implementations everywhere, with a precisely characterized structured-layout boundary (5-8 bits, growing with ring degree).** The independence assumption is mathematically false everywhere and operationally exact-or-absorbed in every regime where random implementations live: saturated (threshold absorption), near-threshold (measured margin), anti-saturated (first-order domination). See `rotation2/reports/ogilvie_row_report.md` for the unified regime table.

Publication recommendation upgraded: the negative audit now covers both estimator lineages and explains the absorption mechanism, making it a complete methodological paper rather than a note. The strongest remaining optional addition is scanning real hybrid-attack implementations for structured dropped-column usage, which would decide whether the boundary is merely theoretical or actively exploitable in the wild.
