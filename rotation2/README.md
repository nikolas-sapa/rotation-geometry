# Rotation-II reproducibility package

This directory contains the Rotation-II end-to-end cost audit for the sparse Ring-LWE benchmark row `Ter_1024_26_w9`.

## Main result

Verdict: negative for implementation-faithful random columns on this row, with an explicit contiguous-geometry boundary.

- Exact upstream fixed-cost reproduction passed: rop `2^50.695461851137914`, probability `0.27198059209183156`, repetitions `15`.
- Implementation random columns at estimator scale: union hit probability `0.32169` versus independence `0.320124`; both require 15 repetitions and cost `2^50.696217` in the frozen anchored model.
- Full 1024-rotation reoptimization: implementation random geometry `0.34018` versus independence `0.338816`; both require 14 repetitions and cost `2^50.647874`.
- Contiguous stress geometry: `0.01156`, 467 repetitions, `2^55.707798`, about +5.06 bits end-to-end.

No production security claim is made.

## Layout

- `code/rotation2_cost_model.py`: transparent paired Monte Carlo and integer-repeat cost model.
- `data/ter1024_w9_end_to_end.json`: machine-readable experiment output.
- `plots/ter1024_cost_vs_rotations.svg`: cost versus effective rotation count.
- `reports/literature_audit.md`: versioned literature and implementation audit.
- `reports/baseline_reproduction.md`: exact baseline reproduction report.
- `reports/verdict.md`: verdict, uncertainty, boundaries, publication recommendation.
- `logs/`: cost-model, Docker pull, and Sage fixed-cost logs.
- `upstream/`: pinned upstream clones.
- `papers/`: pinned paper copies/provenance where available.

## Reproduce

From the isolated worktree root:

```sh
python3.11 -m venv .venv
.venv/bin/pip install numpy==2.4.6
.venv/bin/python rotation2/code/rotation2_cost_model.py --trials 100000 --seed 20261215
```

Exact upstream fixed-cost validation used the redownloadable x86_64 Docker image `sagemath/sagemath:latest`, digest `sha256:310dfe23fc786f3a5a06a7b0387c60201ec79b32c0db941b7624505ee5edb565`; see `rotation2/reports/baseline_reproduction.md` for the exact call.

## Integrity

Primary output canonical JSON sha256:

`2a0f58d954d96cbb0f8ab9090cc906d9270b106449b2f4fa0e03508ffc7205eb`

The exact-small control reproduces the v1.0.1 toy periodic hit probability `0.4405594405594406`.

## Phase 2: large FHE row

`c25_param_15` (n=2^15) audited end-to-end with a validated fast estimator replica: random geometry absorbed exactly (delta 0.0 bits frozen and reoptimized), contiguous boundary +7.96 bits. See `rotation2/reports/fhe_row_report.md`.

## Phase 3: Ogilvie lineage and mechanism

Ogilvie SHIP row reproduced exactly; exact second-order analysis shows independence is exact to 13 digits in the anti-saturated regime (first-order domination). Unified three-regime picture in `rotation2/reports/ogilvie_row_report.md`. Venue strategy in `rotation2/reports/venue_strategy.md`.

## Known limitations

- The transparent replica freezes lattice reduction, Babai decoding, beta, zeta, d, and search-space optimization at the exact reproduced baseline row.
- Memory and parallelization penalties are not numerically modeled because the upstream row does not expose memory fields.
- One benchmark row is not evidence about all sparse-FHE rows. Large FHE rows and Ogilvie-lineage rows remain follow-up work.
- ePrint PDFs were obtained through Open Cryptology mirrors because direct ePrint access returned 403. Hashes are recorded in the literature audit.
