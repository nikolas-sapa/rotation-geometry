# Artifact Index

All paths are relative to the repository root. Machine-readable outputs are JSON. The integrity manifest is `artifacts/SHA256SUMS.txt`.

## Core evidence

| Artifact | Role |
|---|---|
| `data/guess_geometry_exhaustive.json` | Exact enumeration for `n=16,h=6,ζ=4,hg=0`; best, worst and mean hit probabilities |
| `data/guess_geometry_comparison.json` | Monte Carlo comparisons for contiguous, random and optimized coordinate geometry |
| `data/inclusion_exclusion_geometry.json` | Validation of exact threshold-zero inclusion-exclusion union counts |
| `data/autocorrelation_counterexamples.json` | Explicit homometric coordinate sets with equal autocorrelation but different hit counts |
| `data/autocorrelation_sufficiency.json` | Aggregate test of whether autocorrelation profiles determine hit counts |
| `data/exhaustive_autocorrelation_analysis.json` | Exhaustive mapping from autocorrelation profiles to hit-count outcomes in toy cases |
| `data/weighted_autocorrelation_designs.json` | Simulated-annealing coordinate designs optimized under exact pair-law weights |
| `data/paired_weighted_evaluation.json` | Paired Monte Carlo evaluation and McNemar statistics for random versus optimized designs |
| `data/geometry_dispersion.json` | Concentration measurements across independent random coordinate sets |
| `data/z128_regime.json` | Additional paired comparison for `n=1024,ζ=128,h=64,hg=1` |
| `data/pairwise_bonferroni_predictions.json` | Pairwise Bonferroni predictions compared with paired measurements |
| `data/production_row_audit.json` | Exact enhanced-hybrid production-row audit: random implementation geometry versus contiguous stress geometry under all-rotation support-hit evaluation |

## Decode-side evidence

| Artifact | Role |
|---|---|
| `data/decode_conditional_v1.json` | First decode-side experiment series; retained for audit |
| `data/decode_conditional_v2.json` | Corrected-orientation decode experiments used in final interpretation |
| `data/decode_conditional_ratio_version_backup.json` | Backup of ratio-orientation implementation output; retained for audit |

## Earlier experiment series

| Artifact | Role |
|---|---|
| `data/rotation_results_v1.json` | Initial combined rotation experiments |
| `data/rotation_results_v2.json` | Unsaturated follow-up experiments |
| `data/guess_geometry_optimization.json` | Early generic low-autocorrelation optimization results |
| `data/low_autocorrelation_designs.json` | Early coordinate designs using maximum-sidelobe objectives |
| `data/guess_geometry_variation.json` | Small-size variation measurements |

Earlier artifacts are retained so the paper's negative results and course corrections remain auditable. Final interpretation is based primarily on exact enumeration, inclusion-exclusion validation, weighted pair-law optimization and paired Monte Carlo evaluation.


## Publication metadata

| Artifact | Role |
|---|---|
| `.zenodo.json` | Zenodo DOI metadata for archiving the release |
| `paper/eprint-abstract.txt` | Plain-text abstract prepared for IACR ePrint submission |
| `paper/SUBMISSION_PACKAGE.md` | Copy/paste submission metadata and remaining account-gated steps |
| `paper/pandoc-style.tex` | PDF table typography configuration used by the release build |

## Verification outputs

| Artifact | Role |
|---|---|
| `artifacts/verify_release.log` | Output of `code/verify_artifacts.py` in this release tree |
| `artifacts/verify_release_packaging.log` | Output of `code/verify_release.py` covering links, syntax, SVG, JSON, PDF and hashes |
| `artifacts/hashcheck_release.log` | Output of `shasum -a 256 -c artifacts/SHA256SUMS.txt` |
| `artifacts/pandoc-tectonic.log` | PDF build warnings; no build failure |
