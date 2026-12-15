# Rotations Are Not Independent

> **Rotation-II now available (branch `rotation-ii/end-to-end-cost`):** the end-to-end cost audit. Two real parameter rows recomputed with full cost accounting: random implementations absorb the geometry correction exactly (0.0 bits), structured layouts lose 5-8 bits. Start at **[`rotation2/README.md`](rotation2/README.md)**, verdict in **[`rotation2/reports/verdict.md`](rotation2/reports/verdict.md)**, dissemination plan in **[`rotation2/reports/venue_strategy.md`](rotation2/reports/venue_strategy.md)**.


**Coordinate geometry in hybrid attacks on Ring/Module-LWE**

A reproducible research package showing that rotational amplification in sparse Ring/Module-LWE hybrid attacks is not mathematically independent, that guessing-set geometry controls the leading dependence term, and that random coordinate sets are nevertheless already close to optimal at attack-like scale.

> **Short version:** this is not a break of ML-KEM, ML-DSA, or deployed encryption. It is a correction to how rotation-amplified attack probabilities should be modeled and audited.

![Rotation geometry explainer](figures/hero-rotation.svg)

## 30-second answer

Recent hybrid attacks use the algebraic rotations of Ring/Module-LWE secrets. A common estimator approximation is

```text
P(at least one of n rotations hits) ≈ 1 - (1 - p)^n
```

That expression treats rotations as independent lottery tickets. They are not independent: every rotation acts on the same secret and the same guessed coordinates.

We found:

1. **Clustered or periodic guessing coordinates can catastrophically reduce rotational amplification.**
2. **Exact small cases refute exact independence.**
3. **The leading dependence term is controlled by weighted cyclic autocorrelation.**
4. **Autocorrelation does not determine the whole union distribution.**
5. **Random attack-scale coordinate sets are already close to optimal.**
6. **Optimized geometry gives statistically real but tiny gains, roughly 0.01–0.03 bits in tested regimes.**
7. **On exact enhanced-hybrid production rows, the implementation’s random-column geometry matches full-rotation independence within about ±0.05 bits.**

## Visual summary

### Exact toy enumeration

For `n=16`, secret weight `h=6`, guessing-set size `ζ=4`, hit threshold `0`, all `1,820` coordinate sets and all `8,008` secret supports were evaluated.

![Exact toy results](figures/exact-toy-results.svg)

| Geometry | Exact hit probability | Compared with independence |
|---|---:|---:|
| Worst periodic sets | 0.440559 | independence overestimates by 0.964 bits |
| Independence approximation | 0.859372 | baseline |
| Best coordinate sets | 0.965035 | independence underestimates by 0.167 bits |

The important point is not the toy parameters themselves. It is that the search space size is fixed while hit probability changes by more than a factor of two purely because of coordinate geometry.

### Attack-like scale

![Attack-scale comparison](figures/attack-scale-comparison.svg)

| Parameters | Threshold | Random | Optimized | Paired difference | McNemar z | log2 probability ratio |
|---|---:|---:|---:|---:|---:|---:|
| n=256, ζ=64, h=16 | 0 | 0.89130 | 0.90745 | +0.01615 | 12.03 | +0.0259 |
| n=1024, ζ=256, h=64 | 4 | 0.06520 | 0.06532 | +0.00011 | 0.14 | +0.0024 |
| n=1024, ζ=256, h=64 | 5 | 0.26126 | 0.26491 | +0.00365 | 2.62 | +0.0200 |
| n=1024, ζ=128, h=64 | 1 | 0.80037 | 0.80770 | +0.00733 | 5.85 | +0.0132 |

The optimized gains are real but small. The catastrophic case is different: contiguous windows can lose several bits relative to the independence estimate.


### Exact production-row audit

The enhanced hybrid attack implementation chooses dropped columns pseudorandomly and then evaluates all `n` rotation offsets. The new artifact `data/production_row_audit.json` reproduces that geometry model for four published attack rows, using 50,000 paired secrets per design.

| Production row | Random geometry | Full-rotation independence | Bit correction | Contiguous stress loss |
|---|---:|---:|---:|---:|
| `n=256,k=2,ζ=409,h=11,hg=2` | 0.00392 | 0.00393 | +0.004 bits | 2.53 bits |
| `n=256,k=2,ζ=288,h=17,hg=2` | 0.03800 | 0.03930 | +0.049 bits | 3.12 bits |
| `n=1024,k=1,ζ=809,h=9,hg=2` | 0.33928 | 0.33882 | −0.002 bits | 4.78 bits |
| `n=1024,k=1,ζ=789,h=9,hg=2` | 0.52884 | 0.52558 | −0.009 bits | 4.70 bits |

Interpretation: geometry is not irrelevant. A contiguous-per-block stress layout loses 2.5–4.8 bits. But the implementation’s random-column behavior is close to the independence approximation, within about ±0.05 bits on these rows. This strengthens the central negative result: the correction matters mathematically, yet current random implementations are not shown to be materially wrong.

### Mechanism

![Autocorrelation mechanism](figures/autocorrelation-mechanism.svg)

For hit threshold zero, inclusion-exclusion gives an exact union formula. The first-order term is `np`. The second-order term depends on pairwise overlaps, hence cyclic autocorrelation. Third- and higher-order terms depend on more detailed combinatorial structure.

For positive hit thresholds, the exact overlap-dependent pair-hit probability `q(c)` defines a weighted autocorrelation objective. That objective is a better optimization target than maximum sidelobe alone.

## Animated explainer

- [Interactive HTML explainer](figures/rotation-explainer.html)
- [PDF research note](paper/rotation-geometry-note.pdf)
- [Animated SVG](figures/animated-rotation.svg)

The animation is pedagogical, not evidence. The evidence is in `data/` and `paper/RESEARCH_NOTE.md`.

## What this research does show

- Rotational independence is not an exact theorem.
- Hou–Jiang's *Careful with the Ring* explicitly uses a rotational independence assumption validated by simulations; the implementation uses pseudorandom dropped columns, not optimized geometry.
- Exact counterexamples exist even when averaging coordinate choices.
- Coordinate geometry is a required part of a reproducible attack specification.
- Weighted autocorrelation explains the leading pairwise correction.
- Random geometry is concentrated near optimal at tested attack-like scale.

## What this research does not show

- No break of ML-KEM or ML-DSA.
- No attack on deployed infrastructure.
- No revised production security estimate or end-to-end cost model.
- No evidence that current random implementations are catastrophically wrong.
- No large optimized attack speedup.

This distinction matters. A wrong independence assumption does not automatically imply a practical vulnerability.

## Research scorecard

![Research scorecard](figures/research-scorecard.svg)

## Archival DOI

Zenodo DOI: [10.5281/zenodo.25014883](https://doi.org/10.5281/zenodo.25014883). This DOI archives release `v1.0.1`.

## Main artifacts

| Path | Contents |
|---|---|
| `paper/RESEARCH_NOTE.md` | publication-style research note |
| `paper/rotation-geometry-note.pdf` | compiled eight-page PDF version |
| `RESEARCH_DOSSIER.md` | full landscape, literature review, scoring, negative results |
| `code/` | exact enumeration, lattice experiments, optimizers, verification |
| `data/` | JSON experiment outputs |
| `figures/` | SVG infographics and interactive explainer |
| `artifacts/SHA256SUMS.txt` | integrity hashes for dossier, code, data, paper and figures |
| `artifacts/ARTIFACT_INDEX.md` | artifact-by-artifact evidence index |

## Reproduce

Requires a Python environment with:

```text
numpy==2.5.5
fpylll==0.6.4
cysignals==1.12.6
```

Core verification:

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python code/verify_artifacts.py
.venv/bin/python code/verify_release.py
```

Expected final lines:

```text
all verification checks passed
release verification passed
```


PDF rebuild used for this release:

```sh
pandoc paper/RESEARCH_NOTE.md --pdf-engine=tectonic \
  -V mathfont='STIX Two Math' \
  -H paper/pandoc-style.tex \
  -o paper/rotation-geometry-note.pdf
```

`STIX Two Math` is available on macOS. On other systems, substitute an installed OpenType math font such as Latin Modern Math.

Full experiment scripts are listed in `RESEARCH_DOSSIER.md`. Some weighted optimization and paired Monte Carlo runs take longer because they use 100k–200k trials.

## Suggested citation

See `CITATION.cff`. Cite archival release `v1.0.1` using DOI [10.5281/zenodo.25014883](https://doi.org/10.5281/zenodo.25014883).

## Honest bottom line

The panic-worthy headline would be: **“lattice rotation independence is false.”**

The accurate headline is: **“lattice rotation independence is false exactly, sometimes badly wrong for poor coordinate geometry, but already a good approximation for the random geometry used in practice.”**

That is the result.
