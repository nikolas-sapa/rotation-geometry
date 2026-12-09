# Rotation Geometry in Hybrid Attacks on Ring/Module-LWE

**Exact counterexamples, autocorrelation diagnostics, and the limited upside of optimized guessing sets**

Status: research note draft, 9 December 2026  
Author: Nikolas Sapalidis  
Affiliation: Independent researcher  
Contact: nikolas.sapalidis@gmail.com  
Artifacts: `code/`, `data/`, `RESEARCH_DOSSIER.md`

## Abstract

Rotation-amplified hybrid attacks against Ring/Module-LWE use the fact that multiplication by a monomial in a power-of-two cyclotomic ring rotates secret coefficients while preserving the attack instance. Estimators commonly approximate the probability that at least one of `n` rotations succeeds as `1-(1-p)^n`. We show that this expression is not an exact theorem: rotational hit events share the same secret and their joint distribution depends on the cyclic geometry of the guessed coordinates. For one exactly enumerable sparse-secret model, exhaustive evaluation shows hit probabilities from `0.4406` to `0.9650` at fixed search-space size, while the independence approximation is `0.8594`. We derive an exact inclusion-exclusion formula for hit threshold zero and an exact overlap-dependent pair law for positive thresholds. This yields a weighted-autocorrelation objective for optimizing coordinate sets. We also exhibit explicit homometric coordinate sets with identical cyclic autocorrelation but different hit counts, proving that autocorrelation is not a complete invariant. Paired attack-scale experiments then give the central negative result: random coordinate sets are already close to optimal. Pair-law optimized sets improve hit probability by statistically detectable but small amounts, at most approximately `0.02` bits of repeat-cost proxy in tested attack-like regimes. A production-row audit of the located enhanced-hybrid implementation sharpens that conclusion: under its actual all-rotation random-column behavior, independence matches within about `0.05` bits on four published rows, while contiguous stress geometry loses `2.5–4.8` bits. The correct interpretation is therefore methodological rather than operational: coordinate geometry must be specified and audited, but current random implementations are not catastrophically wrong.

## 1. Introduction

Sparse-secret Ring/Module-LWE hybrid attacks split a secret into a lattice-recovered part and a guessed part. In a power-of-two cyclotomic ring, multiplication by `X` negacyclically rotates coefficients. If one rotation of the secret has a sufficiently small Hamming weight in the guessed positions, the attacker can solve the corresponding decoding instance. Since rotations share algebraic structure, lattice preprocessing can be reused.

This creates a union-of-events problem. Let `p` be the hit probability for one rotation and let there be `n` rotations. A convenient approximation is

```text
P(any rotation hits) ≈ 1 - (1 - p)^n.
```

The approximation is exact only if the rotation events are independent. They are not independent. They are determined by one fixed secret support and one fixed coordinate set. The question is not whether independence is literally true. It is how large the error is, in which direction, and whether it affects concrete security estimates.

Recent work by Ogilvie and by Hou and Jiang uses rotational amplification in hybrid attack analyses. Hou and Jiang explicitly formulate an assumption equating rotational trials with independent random coordinate trials and support it using large-scale simulations. Their implementation uses pseudorandom dropped columns. This paper does not dispute their broader attack records. It isolates and analyzes the statistical assumption underneath the rotational amplification step.

## 2. Model

Let positions be indexed by `Z_n`. Let `H` be a uniformly random secret support of size `h`, and let `G` be a fixed guessed coordinate set of size `ζ`. For rotation `j`, write `G+j` for the cyclic shift of `G`. The hit event at threshold `hg` is

```text
E_j = { |H ∩ (G+j)| ≤ hg }.
```

The rotational hit event is `E = ∪_j E_j`. The single-rotation probability `p = Pr(E_0)` is hypergeometric:

```text
p = sum_{x=0}^{hg} C(ζ,x) C(n-ζ,h-x) / C(n,h).
```

The independence approximation is `1-(1-p)^n`. The first-order union upper bound is `min(1,np)`. The difference between these quantities is controlled by intersections among the events `E_j`.

The module case has `k` ring rows, each of length `n`. Rotations act in parallel on all rows. The present experiments focus primarily on `k=1`, with some earlier module comparisons; exact module-rank design remains open.

## 3. Exact inclusion-exclusion at threshold zero

At hit threshold zero,

```text
E_j = { H ∩ (G+j) = empty }.
```

For any nonempty set `T` of rotations,

```text
∩_{j in T} E_j = { H ∩ ∪_{j in T} (G+j) = empty }.
```

Hence the number of secrets in this intersection is exactly

```text
C(n - |∪_{j in T}(G+j)|, h),
```

with the binomial coefficient interpreted as zero when the bottom value exceeds the top value. Inclusion-exclusion therefore gives

```text
|∪_j E_j| =
  sum_{T nonempty} (-1)^(|T|+1)
  C(n - |∪_{j in T}(G+j)|, h).
```

This identity is simple but useful. It makes clear which geometry enters each order:

- first order: `n` times the single-rotation count;
- second order: pairwise overlaps of shifted copies of `G`;
- third and higher orders: union sizes of triples and larger collections of shifted copies.

The second-order term is therefore an autocorrelation quantity. The full union is not.

The implementation validates this formula against direct enumeration for best, worst and contiguous toy examples. See `data/inclusion_exclusion_geometry.json`.

## 4. Exact pair law and weighted autocorrelation

For positive hit threshold, consider two coordinate sets `A` and `B` of size `ζ` whose overlap is `r`. Let `X=|H∩A|` and `Y=|H∩B|`. Classify positions into:

- `r` positions in `A∩B`,
- `ζ-r` positions only in `A`,
- `ζ-r` positions only in `B`,
- `n-2ζ+r` outside positions.

If `u,a,b,d` count secret positions in these four classes, the exact joint count is

```text
C(r,u) C(ζ-r,a) C(ζ-r,b) C(n-2ζ+r,d) / C(n,h)
```

with `u+a+b+d=h`. The probability that both rotations hit is obtained by summing over `u+a≤hg` and `u+b≤hg`. Call this probability `q(r)`.

Bonferroni inequalities then give

```text
np - sum_{i<j} q(|(G+i)∩(G+j)|)
  ≤ Pr(union) ≤ np.
```

The second-order sum is a weighted autocorrelation sum. It depends not merely on maximum overlap but on the entire overlap spectrum, weighted by `q(r)`. This is the design objective used in the optimizer. It differs from generic low-autocorrelation design because `q(r)` is parameter-dependent through `n,h,ζ,hg`.

## 5. Exact counterexamples

### 5.1 Geometry changes hit probability at fixed cost

For `(n,h,ζ,hg)=(16,6,4,0)`, all `1,820` coordinate sets and all `8,008` secret supports were enumerated.

- single-rotation probability: `p=0.115385`
- independence approximation: `1-(1-p)^16=0.859372`
- best coordinate sets: `0.965035`
- worst coordinate sets: `0.440559`

Worst sets are rotation-periodic, for example `{0,4,8,12}`. Best sets have nearly flat cyclic autocorrelation. Thus coordinate geometry alone can change hit probability by more than a factor of two at fixed guessing dimension.

The average hit probability over all coordinate sets in this toy enumeration is `0.92345`, still distinct from the independence approximation. This is relevant because equality does not hold even after averaging over coordinate geometry in this exact finite model.

### 5.2 Autocorrelation is not sufficient

One might hope that the full autocorrelation profile determines the union probability. It does not.

At `(n,h,ζ,hg)=(16,5,5,0)`, there are coordinate sets with identical autocorrelation profile

```text
[5,2,1,2,1,1,1,1,2,1,1,1,1,2,1,2]
```

but different hit counts. Examples include:

- `{0,1,3,4,9}`: `4128/4368 = 0.945055`
- `{0,1,2,5,8}`: `4160/4368 = 0.952381`

This is consistent with the known existence of homometric cyclic sets. The new cryptographic observation is that homometric geometry can still change rotational attack hit counts. Therefore pairwise autocorrelation is a useful leading objective but not a complete exact invariant.

## 6. Attack-scale experiments

### 6.1 Contiguous versus random geometry

Monte Carlo experiments at attack-like dimensions show that contiguous cyclic windows fail badly:

| parameters | threshold | contiguous | independence | random |
|---|---:|---:|---:|---:|
| n=1024, ζ=256, h=64 | 4 | 0.0032 | 0.0649 | 0.0664 |
| n=1024, ζ=256, h=64 | 5 | 0.0110 | 0.2619 | 0.2710 |
| n=1024, k=2, ζ=256, h=64 | 0 | 0.0116 | 0.1583 | 0.1564 |
| n=1024, k=2, ζ=256, h=64 | 1 | 0.1064 | 0.8358 | 0.8360 |

A contiguous interpretation of rotation amplification would therefore overestimate success by multiple bits. Random fixed coordinate sets closely match the independence approximation at these scales.

### 6.2 Weighted optimization

A simulated-annealing optimizer minimized the exact pair-law weighted autocorrelation objective. Paired evaluation reused the same random secrets for every design, allowing McNemar comparison rather than independent Monte Carlo noise.

| parameters | threshold | random | optimized | difference | McNemar z | log2 ratio |
|---|---:|---:|---:|---:|---:|---:|
| n=256, ζ=64, h=16 | 0 | 0.89130 | 0.90745 | +0.01615 | 12.03 | +0.0259 |
| n=1024, ζ=256, h=64 | 4 | 0.06520 | 0.06532 | +0.00011 | 0.14 | +0.0024 |
| n=1024, ζ=256, h=64 | 5 | 0.26126 | 0.26491 | +0.00365 | 2.62 | +0.0200 |
| n=1024, ζ=128, h=64 | 1 | 0.80037 | 0.80770 | +0.00733 | 5.85 | +0.0132 |

The improvements are statistically real in several rows. They are also small. In a simplified attack model where geometry changes neither the guessing search space nor lattice-reduction cost, the log2 probability ratio is a first proxy for repeat-cost reduction. The largest attack-like gain tested is approximately `0.02` bits.

This is the central negative result. Bad coordinate geometry can lose multiple bits, but random geometry is already close enough to optimal that better geometry does not yield a meaningful new attack improvement.


### 6.3 Random-set concentration

Random-geometry dispersion experiments evaluated multiple independent random coordinate sets against shared secrets. At `(n,ζ,h)=(1024,256,64)`, random hit probability dispersion was close to binomial Monte Carlo error. Thus random geometry is not a lucky isolated choice. It is a concentrated baseline.

### 6.4 Pairwise prediction

At `(n,ζ,h,hg)=(1024,256,64,5)`, the pairwise Bonferroni lower bound was approximately:

- random set: `0.2579`
- weighted optimized candidate: `0.2601`

Paired measurements were `0.26126` and `0.26491`. The pairwise model therefore captures the direction and rough magnitude of the improvement, while higher-order terms remain necessary for exact prediction.

### 6.5 Production-row implementation audit

The final audit step used the published enhanced-hybrid attack rows themselves rather than generic attack-like parameters. The implementation chooses uniformly random dropped columns across the unstructured dimension and then loops over all `n` rotations. We reproduced that support geometry with 50,000 Monte Carlo secrets per design. Signs in the negacyclic rotations do not affect support hit counts. For module instances, rotations are synchronous inside each block.

| Production row | Random geometry | Full-rotation independence | Bit correction | Contiguous stress loss |
|---|---:|---:|---:|---:|
| `n=256,k=2,ζ=409,h=11,hg=2` | 0.00392 | 0.00393 | +0.004 bits | 2.53 bits |
| `n=256,k=2,ζ=288,h=17,hg=2` | 0.03800 | 0.03930 | +0.049 bits | 3.12 bits |
| `n=1024,k=1,ζ=809,h=9,hg=2` | 0.33928 | 0.33882 | −0.002 bits | 4.78 bits |
| `n=1024,k=1,ζ=789,h=9,hg=2` | 0.52884 | 0.52558 | −0.009 bits | 4.70 bits |

The random-row corrections are small: at most `0.049` bits in absolute value, and two rows are slightly negative. In contrast, contiguous-per-block stress geometry loses `2.53` to `4.78` bits. This is direct evidence for the paper's central interpretation: coordinate geometry must be specified because bad geometry can fail catastrophically, but the located implementation's random coordinate selection is already close to the independence approximation.

This is still not a full production cost recomputation. The upstream estimator does not expose its effective rotation bound or the marginal cost of batched multi-target evaluation. The audit therefore covers support-hit probability under the implementation's all-rotation behavior, not a revised bit-security claim.


## 7. Decode-side experiments

The project also tested whether rotation-projected decode events show strong lower-tail dependence. The initial implementation produced apparent large corrections because it encoded the transpose of the intended primal q-ary lattice. After correcting orientation, continuous Gaussian, rounded Gaussian and centered-binomial displacement experiments on toy LLL/BKZ-reduced lattices showed corrections generally near zero at dimensions 32–64.

An exact sphere covariance formula was also derived. For a rank-β projector `P` and rotation matrix `R_j`, dependence is controlled by the projector overlap `tr(P R_j^T P R_j)`. Correctly oriented toy attack lattices had overlaps close to the random-projector baseline, explaining the small observed dependence.

These decode experiments are toy-scale validation, not production-scale proof.

## 8. Interpretation

The results support four conclusions.

First, exact independence is false. Rotational hit events share the same secret and coordinate geometry.

Second, geometry is not a cosmetic implementation detail. Contiguous and periodic choices can destroy rotational amplification.

Third, the leading correction is mathematically understandable through exact pair intersections and weighted autocorrelation.

Fourth, random coordinate choices are already strong at attack-like scale. Consequently, the practical impact of optimization is small, and current random implementations are not shown to be materially insecure.

The work is therefore best framed as estimator methodology and exact attack-combinatorics, not as a new cryptanalytic break.

## 9. Limitations and open problems

1. Large-scale hit probabilities are Monte Carlo, not exact.
2. Exact inclusion-exclusion is implemented cleanly for hit threshold zero; positive thresholds need higher-order combinatorics.
3. Module-rank coordinate design is not solved.
4. The optimizer is stochastic and not certified globally optimal.
5. Decode-side lattice evidence is toy-scale.
6. Production rows are audited for support-hit geometry, but no end-to-end sparse-FHE cost row has been recomputed.
7. Repeat-cost implications are proxies; a full estimator must include integer repetition, MITM cost, duplicate guesses, sign assignments and decoding success.

The most important next mathematical problem is a tractable third-order or full union law for positive hit thresholds. The most important cryptographic problem is a transparent cost model for batched rotation evaluation and end-to-end recomputation of the exact parameter rows used in recent sparse-RLWE analyses.

## 10. Reproducibility

All scripts and JSON outputs are included. Core verification:

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python code/verify_artifacts.py
```

The expected final line is `all verification checks passed`. Artifact hashes are in `artifacts/SHA256SUMS.txt`.

## References

1. T. Ogilvie, *On the Concrete Hardness Gap Between MLWE and LWE*, IACR ePrint 2026/279. https://eprint.iacr.org/2026/279
2. J. Hou and H. Jiang, *Careful with the Ring: Enhanced Hybrid Decoding Attacks against Module/Ring-LWE*, IACR ePrint 2026/366. https://eprint.iacr.org/2026/366
3. Hou and Jiang, enhanced attack implementation. https://github.com/identitymapping/enhanced_hybrid_attack
4. Hou and Jiang, enhanced lattice-estimator implementation. https://github.com/identitymapping/enhanced_lattice-estimator
5. M. Buratti, *New Results on Modular Golomb Rulers, Optical Orthogonal Codes and Related Structures*, arXiv:2007.01908. https://arxiv.org/abs/2007.01908
6. *Unit Actions on Homometric Five-Point Subsets of Cyclic Groups*, arXiv:2608.11414. https://arxiv.org/abs/2608.11414
7. D. Zisckind, *DRAWDOWN*, Zenodo records.
