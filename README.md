# Rotation Geometry in Lattice Hybrid Attacks

**Do cyclic rotations really give independent chances to break Ring/Module-LWE? No. Does it cost anything? We recomputed real attack rows end-to-end to find out.**

[![paper v1](https://img.shields.io/badge/paper%20v1-Zenodo%2010.5281%2Fzenodo.25014883-006bff)](https://doi.org/10.5281/zenodo.25014883)
[![audit](https://img.shields.io/badge/rows%20audited-3%20rows%20%C2%B7%202%20estimator%20lineages-2e7d4f)](#what-rotation-ii-found)
[![reproduction](https://img.shields.io/badge/baseline%20reproduction-exact-2e7d4f)](#reproduce-it)
[![license](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

> **Short version:** this is not a break of ML-KEM, ML-DSA, FHE, or any deployed encryption. It is a careful audit of a silent statistical assumption inside the cost models used to *set* cryptographic parameters, plus a precisely measured boundary where that assumption becomes dangerous.

![Three regimes, one verdict](rotation2/figures/three-regimes.svg)

## The question

Hybrid attacks on sparse Ring/Module-LWE rotate the secret and try again, up to `n` times. Estimators price this amplification with:

```
P(at least one of n rotations hits)  =  1 - (1 - p)^n
```

That formula treats rotations as independent lottery tickets. They are not: every rotation acts on the **same secret** and the **same guessed coordinates**. Version 1 of this project ([paper](https://doi.org/10.5281/zenodo.25014883)) proved independence is mathematically false. What it left open is the only question practitioners care about:

> **Does the error survive full attack-cost accounting on a real parameter row?**

## What Rotation-II found

We reproduced published estimator rows exactly, then recomputed them with geometry-corrected hit probabilities, integer repetition counts, and full cost accounting, across **three rows in three different regimes, from two independent estimator implementations** (Hou–Jiang enhanced hybrid attack, Ogilvie mlwe-hybrids):

| row | regime | ring size | random implementation | contiguous stress layout |
|---|---|---:|---:|---:|
| Ter_1024 benchmark | saturated | 1024 | **0.0 bits** | **+5.06 bits** |
| Ogilvie SHIP (`logn 13`) | anti-saturated | 8192 | **exact to 1 in 10^13** | expansion collapses |
| c25_param_15 FHE | near-threshold | 32768 | **0.0 bits** (frozen **and** reoptimized) | **+7.96 bits** |

![End-to-end cost shifts](rotation2/figures/results-chart.svg)

**The verdict has three parts:**

1. **Negative for random implementations.** Random dropped-column layouts match or slightly beat the independence model in every regime. No published cost number moves. Nothing deployed is weaker than believed.
2. **Boundary for structured layouts.** Contiguous/periodic dropped columns lose **5–8 bits end-to-end**, and the loss *grows with ring degree*. Independence is a silent implementation assumption, not a theorem.
3. **The mechanism is now explained.** In the anti-saturated regime the union is dominated by the first-order term `np`, which is geometry-independent, so independence is not approximate but *exact*. In the saturated regime integer repetitions absorb deviations. Structured layouts inflate pair correlations by up to **10^14x**, collapsing the union expansion itself.

## Why it matters

Parameter sets for lattice cryptography are chosen using these estimators. This work shows the rotation-independence assumption is safe for the random implementations everyone uses, but only as a fact about implementations, not mathematics. Any implementation that drops or enumerates coordinates in a structured order, today or in future optimized hardware, can silently sit in the bad regime. The audit also discovered that the Hou–Jiang estimator internally **caps rotation amplification by cost balancing**, an unaudited modeling decision that determines which rotations are even counted.

## Inside the audit

- **Exact baseline reproduction.** Published rows reproduced in the authors' own pinned Sage code (Docker, linux/amd64): Hou–Jiang `egv 128.801` vs published `128.83`; Ogilvie SHIP `130.6583941` vs published `130.7`, at the exact submodule commit her paper cites.
- **Exact arithmetic where Monte Carlo cannot go.** Hit events of order 2^-40 are unreachable by simulation, so the union expansion was computed exactly: first-order term plus all pairwise rotation intersections via cyclic autocorrelation and the positive-threshold pair law.
- **160,000 paired Monte Carlo trials** across rows where events are observable, with Wilson confidence intervals.
- **Full cost accounting.** Decoding, meet-in-the-middle enumeration, sign assignments, lattice reduction (BKZ/SVP), integer repetition counts, and reoptimization over `(beta, zeta, hw)`, not frozen parameters.
- **Adversarial controls.** Exact small-parameter negative controls, contiguous stress geometry, multiple independent random seeds.

## What Rotation-III found

Rotation-II left one implementation question open: does any real attack actually use the structured coordinate geometry that makes rotations dangerous? Rotation-III audits the public implementation ecosystem and answers **no for production rotation-exploiting attacks**.

- The Hou–Jiang enhanced GPU attack uses fresh random dropped columns per iteration and exhaustively scans all rotations. Its secret-dependent column chooser is only a `--correct` oracle validation harness, not an attack capability.
- Two real structured layouts do exist: `g6k_hybrid` guesses a contiguous terminal suffix, and the coded dual-attack verification harness uses a contiguous FFT/lattice split. Neither implements rotation amplification, so no published rotation-amplified cost row is affected.
- Estimator archaeology is now machine-readable: Hou–Jiang silently caps rotations by cost balancing; Ogilvie and the Pulles MLWE lineage use all rotations without a cap; OpenFHE's parameter generator excludes hybrid attacks entirely.
- Adaptive geometry remains a theoretical frontier. No production implementation uses it; the only secret-conditioned implementation path found is explicitly an oracle test harness.

Start with [`rotation3/reports/implementation_audit_report.md`](rotation3/reports/implementation_audit_report.md). Machine-readable registries live in [`rotation3/data/`](rotation3/data/), with pinned upstream commits in `rotation3/data/audit_targets.json` and output hashes in `rotation3/data/verification_manifest.json`.

## Papers and writing

- **Rotation-III ePrint paper** (drafted, submission pending): source and compiled PDF in [`rotation3/eprint/`](rotation3/eprint/), with a copy-paste submission guide.
- **Rotation-II ePrint paper** (submitted, in editorial review): [`rotation2/eprint/`](rotation2/eprint/).
- **Plain-language blog post** covering the full arc: [`BLOG.md`](BLOG.md).
- Outreach package (author notifications, lattice-estimator issue): [`rotation3/eprint/OUTREACH_PACKAGE.md`](rotation3/eprint/OUTREACH_PACKAGE.md).

## Reproduce it

Everything is pinned, hashed, and scripted:

```
rotation2/
  code/      transparent cost model, estimator replica, exact pair analysis, Monte Carlo
  data/      machine-readable outputs (JSON)
  reports/   verdict, baseline reproduction, literature audit, venue strategy
  figures/   the diagrams above
  hashes/    rotation2-manifest.json — SHA-256 of every artifact
  logs/      raw Sage/Docker reproduction logs
```

Start with [`rotation2/README.md`](rotation2/README.md) and the verdict in [`rotation2/reports/verdict.md`](rotation2/reports/verdict.md). Upstream estimator commits are pinned in `rotation2/reports/literature_audit.md`.

## Version 1: the foundation

The original package (v1.0.1, [Zenodo](https://doi.org/10.5281/zenodo.25014883)) contains the proof that rotations are not independent: exact small-parameter counterexamples, the autocorrelation pair law, optimized coordinate search, and the first production-row audit. See `paper/RESEARCH_NOTE.md`, `code/`, and `data/` at tag `v1.0.1`.

## Citation

```
Rotation-II/III: End-to-End Cost Truth and Implementation Reality for
Rotation-Amplified Hybrid Attacks (2025–2026). Reproducible audit package,
https://github.com/nikolas-sapa/rotation-geometry
```

Rotation-II archival DOI: [10.5281/zenodo.25238476](https://doi.org/10.5281/zenodo.25238476). Rotation-III archival DOI: [10.5281/zenodo.25238770](https://doi.org/10.5281/zenodo.25238770) (concept DOI [10.5281/zenodo.25238769](https://doi.org/10.5281/zenodo.25238769)). For v1: `Rotations Are Not Independent`, DOI [10.5281/zenodo.25014883](https://doi.org/10.5281/zenodo.25014883).

## License

MIT for this package's original code and text. Upstream estimator code in `rotation2/upstream/` remains under its own licenses and is not redistributed here.
