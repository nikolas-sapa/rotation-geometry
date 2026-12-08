# Research dossier: rotation dependence in algebraic lattice attacks

**Research cutoff:** 7 December 2026  
**Workspace:** `/Users/nikolassapalidis/scratch/crypto-breakthrough-research/`  
**Status labels:** *proved here* means a standard derivation fully checkable from the text; *experimental* means measured in the accompanying code; *conjectural* means not established.

---

## 1. Executive summary

The most important post-October-2026 change is not a practical break of deployed encryption. It is a collapse of confidence in several informal complexity heuristics. Anthropic published quasi-polynomial quantum algorithms for structured lattice problems and machine-checked Lean artifacts; OpenAI and Anthropic independently published deterministic subexponential exact-counting algorithms refuting ETH-type hypotheses; Google DeepMind reported agent-assisted improvements to NFS implementation and a formally verified quasi-polynomial discrete-log result in small-characteristic finite fields. None of these presently breaks ML-KEM, ML-DSA, RSA-2048, or standard elliptic curves. They do, however, make concrete cost estimation and unstated statistical heuristics central scientific bottlenecks.

The strongest tractable opportunity found is:

> **Do negacyclic rotations of power-of-two-cyclotomic MLWE/RLWE instances behave independently in rotation-amplified primal hybrid attacks, and if not, what is the exact correction to concrete security estimates?**

This question matters because Ogilvie's 2026 coefficient-isometry attack, its CRYPTO merge, and the independent DRAWDOWN systems analysis all use rotations to amplify either guessing or decoding. The guessing analysis uses the familiar expression `1-(1-p)^n`; the rotation-amplified decoding analysis uses an analogous independence heuristic. These probabilities are not independent: rotations act on one fixed secret/error vector and one fixed lattice.

Initial technical work produced four results:

1. **Exact second-moment diagnostic for decode projections** (*proved here*). For a rank-β projector `P` and rotation matrix `R_j`, the projected squared lengths on the sphere satisfy an exact covariance formula depending on `tr(P R_j^T P R_j)`. Independence is therefore not an exact theorem; its accuracy depends on projector-overlap geometry. Correctly oriented toy attack lattices had near-baseline overlap and correspondingly near-zero covariance.
2. **Decode-stage independence is validated, not refuted, on correctly oriented primal q-ary lattices** (*experimental, toy scale*). After correcting a row/column orientation error in the first test harness, LLL- and BKZ-reduced RLWE lattice experiments at dimensions 32–64 matched the independence curve within about ±0.02 bits at the tested quantiles. This held for continuous Gaussian, rounded-Gaussian and centered-binomial displacement models. The strong version of the decode-correction hypothesis is therefore falsified at toy scale; the covariance formula instead becomes a diagnostic explaining why correctly embedded attack lattices decorrelate.
3. **Guessing-set geometry is a first-order attack variable** (*proved/exhaustive at toy scale; Monte Carlo at larger scale*). For one exactly solvable toy case, exhaustive evaluation of all 1820 coordinate sets found best-case hit probability 0.9650 versus worst-case 0.4406 under the same search-space size. The best sets are near-flat modular autocorrelation designs; the worst are rotation-periodic. At attack-like dimensions, contiguous cyclic windows underperform the independence estimate by up to about 4.6 bits, while random coordinate sets match it closely.
4. **The exact mathematics is more subtle, and the optimized attack gain is small** (*proved/experimental*). Inclusion-exclusion gives an exact union formula at hit threshold zero. Pairwise dependence is exactly a weighted autocorrelation problem, but explicit exhaustive counterexamples show autocorrelation does not always determine the full union distribution. A pair-law-weighted optimizer produced statistically significant but tiny gains over random geometry at attack-like scale, at most about 0.02 bits of repeat-cost proxy. Thus the main cryptanalytic conclusion is not a new practical speedup: it is that coordinate geometry must be specified, bad geometry can invalidate rotation credits, and random geometry is already concentrated near optimal in tested regimes.

This is not a revised security estimate for Kyber/ML-KEM and not a new practical attack. Decode experiments remain toy-scale even where small-block BKZ is included, and large-scale guessing results are Monte Carlo rather than exact. The strongest contribution is methodological: exact counterexamples to rotational-independence reasoning, a reusable pairwise geometry objective, evidence that current random implementations are nearly optimal, and a clear explanation of when independence heuristics fail.

---

## 2. Current research landscape

### 2.1 Confirmed developments

1. **Anthropic lattice papers, 30 November 2026.** Four papers are public, with Lean 4 projects in `anthropics/formal-math/lattices`. Titles include *Galactic quasi-polynomial quantum algorithms for integral and module lattices*, *Approximate search SVP reduces to SIS and SIVP and, quantumly, to LWE and GapSVP*, *A converse of the dual attack, and a quantum equivalence of SIVP and LWE at small noise rates*, and a classical GapSVP encryption/reduction paper. The algorithms are theoretical and “galactic”; public analyses by CIRG, IBM, Cloudflare researchers, Trail of Bits and Nature converge on the assessment that ML-KEM/ML-DSA parameters are not practically affected. Their importance is asymptotic and confidence-related, not operational.
2. **ETH refutations.** OpenAI's *The Exponential Time Hypothesis is False* gives deterministic subexponential exact counting for fixed-width k-CNF. Anthropic's formal-math repository contains an `eth/` Lean formalization. The repository's formalized quantitative exponent is weaker than the sharpest paper-level exponent but remains subexponential, so the ETH-refuting qualitative statement is machine-checked according to the project scope. The result does not imply P≠NP or practical SAT solving.
3. **Google DeepMind discrete log and factoring activity.** DeepMind-related work includes a formally verified Las Vegas quasi-polynomial discrete-log algorithm in small-characteristic finite fields and agent-assisted RSA-1024 NFS work. The measured RSA result is an implementation speedup of known NFS, not a new exponent measured in a completed factorization; the larger quoted ratios are extrapolations or unrun estimates.
4. **HAWK withdrawal.** HAWK key recovery was reduced to much lower-dimensional SVP; follow-up algorithms made the weakness concrete enough that the HAWK team withdrew the scheme.
5. **MLWE/LWE concrete hardness gap.** Ogilvie (ePrint 2026/279), merged with related work into the CRYPTO 2026 paper *Careful with the Ring!*, shows coefficient isometries in power-of-two cyclotomics let attackers reuse preprocessing across rotated instances. Reported gaps are large for some sparse RLWE parameter sets and small but nonzero for Kyber-like parameters.
6. **DRAWDOWN.** Tal Zisckind's Zenodo-hosted systems analysis corrected one implementation/accounting bug in Ogilvie's Kyber hybrid credit and added a separate rotation-amplified primal decoding credit. It is extensive and unusually transparent but self-published and iteratively revised; it should be treated as a research artifact requiring independent verification, not as settled literature.
7. **Implementation insecurity is advancing faster than mathematical insecurity.** 2026 papers report practical or near-practical side-channel/fault attacks against ML-KEM/ML-DSA hardware and embedded implementations, including Adams Bridge, horizontal fusion attacks on ML-DSA, Booleanization faults in FO comparison logic, and single-trace ML-KEM key-generation leakage.
8. **Symmetric cryptanalysis is progressing but still round-reduced.** SHA-256 collision work advanced from 31 to 37/38 steps, with related results for SHA-512, while AES neural and classical distinguishers remain round-reduced. These do not threaten full deployed primitives.
9. **Undisclosed RSA/ECC weaknesses.** OpenAI and Anthropic's joint statement says unreleased models separately found weaknesses in the underlying mathematics of widely deployed cryptography and were disclosed to the US government. No mathematical artifact is public. Government and industry migration statements are evidence of institutional concern, not evidence of any particular algorithm.

### 2.2 Scientifically relevant consequence

The frontier has shifted from “is there a new asymptotic algorithm?” to “which concrete security estimator assumptions are wrong, unaudited, or computationally uncalibrated?” Rotational dependence is exactly such an assumption.

---

## 3. Literature review

### 3.1 Rotation and algebraic-structure attacks

Ogilvie formalizes coefficient isometries: multiplication by monomials `X^j` in `Z[X]/(X^n+1)` negacyclically rotates and signs coefficients while preserving relevant secret/error distributions. Rotated samples share the public matrix, so BKZ preprocessing can be reused. The primal-hybrid implementation uses `rot_guessing_set_and_hit_probability`, which multiplies the guessing search space by `n` and estimates hit probability as `1-(1-hit_probability)^n`. The repository also contains a Monte Carlo simulator measuring minimum Hamming weight over rotations, but no exact joint distribution or proof.

Earlier dual attacks already exploited rotations of short dual vectors. Work by Wu–Xu and successors treats rotated vectors as nearly orthogonal/independent in high dimensions. Ducas–Pulles showed that independence assumptions in dual-sieve scoring can fail materially when vectors have short linear relations. Bernstein–Lange's critique of lattice-cost evaluation explicitly warns that “these chances are independent” is often asserted when false.

DRAWDOWN's Round 47 extends rotation amplification inside primal decoding: all `n` rotated displacements are decoded against the same target-free lattice, with success if any one projects short. Its toy experiments report agreement with the independence model, but the same text acknowledges limited scale, model shading and untested transfer. It does not derive the joint law.

The strongest prior-art risk is Hou–Jiang's *Careful with the Ring* full version. Its Assumption 1 explicitly compares success over fresh uniform coordinate subsets with success over the `N` cyclic shifts of one subset, asserts equality with `1-(1-p_S)^N`, and supports the assumption with large-parameter simulations in Appendix A. The associated implementation (`identitymapping/enhanced_hybrid_attack`) chooses dropped columns pseudorandomly and then rotates the LWE target; it does **not** optimize the cyclic geometry of those columns. This is decisive for scoping the present work: rotational dependence and simulation validation are not new, but exact coordinate-geometry analysis, counterexamples, autocorrelation-weighted design and dispersion measurement were not present in the located implementation or text.

### 3.2 Relevant probability literature

Circular binary-string runs, spacing statistics and fixed-weight combinatorics are well developed in applied probability. They provide tools for exact zero-in-window and run distributions. They do not directly solve the attack problem because the cryptographic guessing set is generally random across module rows, rotations are module-wise, and hit thresholds can exceed zero. The exact pairwise law is a trivariate hypergeometric sum; the full union is a circular finite-population union problem. No cryptographic paper applying this exact law to coefficient-isometry amplification was found.

The non-injectivity of cyclic autocorrelation is known outside cryptography as homometry or the Z-relation: distinct cyclic subsets can have identical difference multisets/autocorrelation. Recent work even classifies homometric five-point subsets of cyclic groups. This does not preempt the cryptographic result, because the new question is whether those homometric sets have different rotation-hit probabilities. Our exhaustive `(16,5,5,0)` counterexamples show that they can.

### 3.3 Wider frontier

- **Coppersmith/RSA:** 2026 work gives a provable small-private-exponent improvement beyond Wiener toward `N^(11/42)`, addressing independence heuristics in root extraction; automated Coppersmith bound computation is now a linear-programming technique.
- **ECDLP/DLP:** post-ETH follow-ups claim Las Vegas and conditional deterministic subexponential DLP algorithms, but these depend on new tensor-contraction machinery and are not practical prime-field elliptic-curve attacks. The structured generic-group model supplies lower bounds for broad index-calculus classes.
- **Isogenies:** Wesolowski's heuristic `p^(1/3+o(1))` supersingular-isogeny algorithm and an unconditional `p^(2/5+o(1))` variant are major asymptotic developments, but memory and overhead make concrete SQIsign impact unresolved.
- **FHE:** sparse-small-secret bootstrapping is producing large speedups, creating a direct tension with new sparse-LWE/LPN algorithms and sparse-secret rotation attacks.
- **Lattice SNARKs:** 2026 systems (RoKoko, Akita, Maltese, Grand Danois, LUNA+) depend on concrete Module-SIS/MLWE parameter estimates and exact norm checks; estimator errors propagate into proof-system security.
- **Protocols:** hybrid TLS remains robust if either component survives; standalone ML-KEM is a single point of failure in symbolic analysis. Hybrid combiners are not widely deployed in their theoretically strongest forms.
- **Formal verification:** “verification theatre” work shows verified cryptographic libraries can contain both unverified-boundary vulnerabilities and false/unsound verified specifications.

---

## 4. Open problems: 18 research opportunities

Scores use significance/25, originality/25, feasibility/15, verifiability/15, practical consequence/10, accessibility/10.

1. **Exact dependence corrections for rotation-amplified primal decoding.** Problem: independence is assumed for rotated projections. State: heuristic plus toy validation. Prior: Ogilvie, DRAWDOWN, dual-sieve correlation literature. Insufficiency: no joint law. Hypothesis: positive projection overlap reduces union probability below independence in lower tails. Contribution: exact covariance, tail corrections, revised bits. Method: derive sphere moments; test reduced lattices. Tools: fpylll, numpy, BKZ. Impact: direct estimator correction. Obstacle: attack-scale BKZ. Falsification: measured tails match independence after correct conditioning. **Score 87.**
2. **Exact circular finite-population hit distribution and optimal guessing-set geometry.** Problem: compute union distribution for rotated guesses and choose sets minimizing overlap. State: random sets plus independence heuristic. Contribution could be either correction or improved attack. Method: trivariate hypergeometric pair laws, transfer matrices, combinatorial optimization. Falsify by showing geometry-independent union asymptotics. **Score 82.**
3. **Concrete resource calibration of Anthropic's quasi-polynomial lattice algorithm.** Problem: hidden constants, memory, reversible circuit width and thermodynamic cost. State: galactic asymptotics and informal lower bounds. Method: implement reduced instances, count algebraic operations, extrapolate with uncertainty. Impact: sharper migration guidance. **Score 84.**
4. **Independent implementation and audit of Cauchy–Hermite Boolean tensor contraction.** Problem: paper-level exponent, machine model and Lean scope are not identical. Method: implement small networks, verify recurrence constants, benchmark. Impact: foundational complexity audit; potential transfer to cryptography. **Score 80.**
5. **Tensor-contraction methods for lattice enumeration/CVP counting.** Problem: can deterministic subexponential contraction count lattice points or close vectors in structured regimes? State: no established transfer. Obstacle: continuous/integer geometry versus Boolean wires. Falsify with representation lower bound. **Score 72.**
6. **Module-BKZ structure validation.** Problem: whether module rank structure changes BKZ basis profiles beyond unstructured simulation. State: 2025/2195 proposes refined simulators. Method: compare fpylll/G6K experiments across module ranks. Impact: parameter estimates for MLWE schemes. **Score 76.**
7. **Memory-aware dual-sieve cost with algebraic rotation amplification.** Problem: free-memory estimates omit lattice-point memory, rotation closure storage and memory latency. Method: integrate Jaques-style memory models and measured sieve databases. **Score 78.**
8. **Scaling laws for ML recovery of dense-CBD MLWE secrets.** Problem: existing ML attacks succeed mainly for sparse/HWE secrets. Method: controlled curriculum, information-theoretic lower bounds, comparison to lattice baselines. Negative result still valuable. **Score 69.**
9. **Provable multivariate Coppersmith root extraction.** Problem: many bounds rely on algebraic-independence heuristics. State: RSA-specific progress. Method: resultant/Gröbner structure, worst-case counterexamples. **Score 74.**
10. **Concrete cost of `p^(1/3)` supersingular-isogeny attacks.** Problem: memory/`p^o(1)` overhead determine SQIsign impact. Method: implement mid-size instances, GPU memory/time fits. **Score 75.**
11. **Automated verification-boundary auditing.** Problem: formally verified libraries fail at specification/build/backend boundaries. Method: artifact diffing, proof-scope indexing, mutation testing. **Score 73.**
12. **Fault-hard Fujisaki–Okamoto comparison pipelines.** Problem: Booleanization is a single fault point despite default-fail cmov. Method: duplicated-in-space/time comparison, formal fault model, hardware measurements. **Score 77.**
13. **Security interaction of sparse FHE bootstrapping secrets and sparse-LWE advances.** Problem: efficiency-driven sparse small secrets may reduce security faster than standard estimators assume. Method: cross-evaluate FHE parameters under sparse LWE, hybrid and rotation attacks. **Score 79.**
14. **Exact Module-SIS cost calibration for lattice SNARK norm checks.** Problem: SNARK parameters rely on norm bounds and Module-SIS estimators not validated at concrete sizes. Method: reproduce attack estimates, implement folding witness extraction tests. **Score 71.**
15. **Threshold ML-DSA rejection-sampling composition.** Problem: preprocessing, leakage and abort semantics may invalidate standard signature security composition. Method: UC/prover-level proofs plus implementation leakage tests. **Score 68.**
16. **Automated SHA-2 trail discovery transfer.** Problem: whether SAT/SMT trail improvements transfer to SHA-3/Ascon/BLAKE or remain SHA-2-specific. Method: tooling replication and reduced-instance search. **Score 64.**
17. **Joint statistical dependence in dual-sieve score tails.** Problem: short linear relations in sieve output contradict independence. Method: exact small-sieve enumeration and copula corrections. **Score 81.**
18. **Quantum memory/time constants for galactic lattice algorithms.** Problem: asymptotic quasipolynomial bounds lack fault-tolerant constants. Method: resource-estimation toolchain and small circuit synthesis. **Score 77.**

---

## 5. Ranked opportunities

| rank | direction | score | adversarial novelty assessment |
|---|---|---:|---|
| 1 | rotation statistics and coordinate geometry | **87** | No paper found deriving exact joint rotation law or treating cyclic autocorrelation as a guessing-set design variable. Ogilvie validates independence numerically; DRAWDOWN validates decode toys but does not prove; dual-sieve dependence literature does not address primal projections. Novelty survives initial review, with the caveat that the final CRYPTO implementation must be inspected. |
| 2 | concrete calibration of Anthropic lattice algorithms | **84** | Several independent cost posts exist, including concrete lower-bound and thermodynamic analyses. Still no complete reversible implementation or accepted parameter-crossover model. Novelty moderate, not clean. |
| 3 | exact guessing union distributions | **82** | Circular runs literature exists, but cryptographic module-wise fixed-weight setting appears open. Folded into rank 1 because autocorrelation design and union distributions are inseparable. |
| 4 | dual-sieve joint score corrections | **81** | Ducas–Pulles already identify dependence. Novelty requires a quantitative correction, not merely observing dependence. |
| 5 | independent tensor-contraction audit | **80** | Public Lean artifacts and at least one independent replay audit exist. A cryptographic implementation/benchmark may still be novel, but pure reproduction is less original. |

Component scores for the top five, in the order significance/originality/feasibility/verifiability/practicality/accessibility, are: rank 1 `21+22+14+14+7+9=87`; rank 2 `24+18+11+12+9+10=84`; rank 3 `20+21+13+14+6+8=82`; rank 4 `20+19+12+14+7+9=81`; rank 5 `22+17+11+14+6+10=80`. These are ex-ante triage judgments, not measurements.

Posterior revision after experiments: rank 1 drops to approximately `17+20+14+14+4+9=78` because the optimized attack gain is small and random implementations already approximate independence well. Its scientific interest survives, but its practical significance is lower than initially scored.

The selected direction combines ranks 1 and 3 because both are instances of rotational statistics and coordinate geometry.

---

## 6. Deep technical investigations of the three finalists

### 6.1 Rotation dependence in coefficient-isometry attacks

**Problem.** Let `R=Z[X]/(X^n+1)`, `n` a power of two. A secret/error vector is rotated by signed permutation matrices `T_j`. In guessing, success events are `E_j={wt((T_j s)_G)≤h_g}`. In decoding, success events are `F_j={||proj_U(T_j v)||²/||v||²≤τ}`, where `U` is the span of the last β Gram-Schmidt directions of one reduced lattice basis.

**Security model.** passive ciphertext/public-key attack on MLWE/RLWE; attacker may rotate public samples and reuse one offline lattice reduction. No oracle and no deployment interaction.

**Known baseline.** Ogilvie's hybrid estimator multiplies search space by `n` and uses `1-(1-p)^n`; DRAWDOWN's decoding model uses a product-form any-of-rotation probability and validates toy real lattices.

**Gap.** Neither derives the joint distribution, and the estimator does not specify cyclic overlap/autocorrelation of the coordinate set as a first-class attack parameter. Rotations share the same secret, error, lattice and total displacement norm. Independence is therefore not an exact theorem; the important questions are when it is accurate and whether coordinate design can improve the attack.

**Hypothesis after initial experiments.** Decode projections on correctly oriented reduced q-ary lattices are close enough to independent at toy scale. Guess events, however, are strongly geometry-dependent: contiguous and periodic coordinate sets cluster hits, while low-autocorrelation difference-set-like sets maximize rotational diversity. Random large-scale sets already achieve most of this benefit.

**Verification.** exhaustive finite enumeration, exact pair laws, contiguous/random/optimized geometry comparisons, controlled Monte Carlo, fixed-lattice sphere experiments, and negative controls.

### 6.2 Concrete calibration of Anthropic's lattice algorithm

**Problem.** Convert quasi-polynomial asymptotic statements into explicit quantum elementary-operation, memory, error-correction and energy envelopes at lattice dimensions 256–1024.

**Baseline.** CIRG's >2^1000 operations assessment for ML-KEM-512-scale instances; public concrete-cost repositories and thermodynamic critiques.

**Gap.** Lower bounds are not equivalent to implementable upper bounds. The precise bottleneck may be reversible arithmetic, lattice oracle construction, memory bandwidth, or exponent hidden constants.

**Method.** implement small-rank/degree instances; measure operation counts; fit scaling; express as intervals rather than single bits. This is important but less novel because multiple public post-publication analyses already exist.

### 6.3 Tensor-contraction audit and transfer

**Problem.** independently implement Boolean tensor contraction, compare measured recurrence constants with the paper and Lean scope, then test whether any lattice enumeration problem admits a compatible finite Boolean tensor encoding.

**Baseline.** OpenAI paper source in `openai/math`; Anthropic `eth/` Lean project; independent community replay audit.

**Gap.** complexity-theoretic machine translation and quantitative exponent differences remain unaudited in executable form. Cryptographic transfer is highly uncertain.

**Reason not selected.** high significance but lower feasibility and high risk that months of work yield only replication. Rotation dependence already has an attack-relevant mathematical opening and runnable experiments.

---

## 7. Selected research direction

**Selected question.**

> For RLWE/MLWE over `Z[X]/(X^n+1)`, how does the cyclic autocorrelation geometry of the guessed coordinate set control the exact distribution of rotation-indexed hit events, can difference-set/Golomb-ruler constructions outperform random coordinate choices at fixed guessing cost, and what correction or validation does this imply for concrete MLWE-versus-LWE hardness estimates? A secondary question is whether decode-projector overlap remains near the decorrelation baseline at attack-scale BKZ quality.

**Novelty argument after adversarial audit.** The coefficient-isometry literature introduces rotations and validates independence numerically. Hou–Jiang explicitly state the equality as an assumption and their implementation uses pseudorandom dropped columns; neither located artifact analyzes coordinate-set autocorrelation, contiguous-versus-random geometry, dispersion across fixed coordinate choices, exact counterexamples, or weighted combinatorial design. Circular-run mathematics and difference-set theory are adjacent but have not been connected to coefficient-isometry hybrid attacks in the located literature. No located work derives the exact covariance/joint law for rotation-projected displacement lengths either. This claim is limited to sources searched through 7 December 2026 and still requires a homometric-set/design-theory literature review before submission.

---

## 8. Research hypothesis

**H1 (decode, initial):** rotation-projected normalized squared lengths were hypothesized to be positively dependent in lower tails, making independence optimistic. **Status after corrected experiments:** falsified at the tested toy scale for correctly oriented primal q-ary lattices; corrections were near zero across Gaussian, rounded-Gaussian and CBD displacement models. A weaker asymptotic question remains open at attack-scale BKZ quality.

**H2 (guess, refined twice):** the pairwise dependence term in rotation hit probability is controlled by the cyclic autocorrelation spectrum of the guessed coordinate set, weighted by the exact overlap-dependent pair-hit law. Low-autocorrelation/difference-set-like choices increase effective rotational diversity relative to contiguous or periodic choices. Higher-order union terms are not determined by autocorrelation alone. Random large-scale sets are already close enough to independence that optimized geometry gives, at most, small probability gains in tested attack-like regimes.

**Falsification/status.** The strong claim “autocorrelation determines exact hit probability” was falsified by exact counterexamples. The narrower pairwise claim survived exact derivation and was useful as an optimization objective.

---

## 9. Initial technical work

### 9.1 Exact decode covariance result (*proved here*)

Let `v` be uniform on the unit sphere in `R^d`, let `P` be an orthogonal projector of rank β, and let `P_j=R_j^T P R_j` for orthogonal rotations `R_j`. Define `X_j=v^T P_j v`. Write `c=β/d`. The standard uniform-sphere second-moment formula gives

\[
\operatorname{Var}(X_0)=\frac{2\beta(1-\beta/d)}{d(d+2)}
\]

and

\[
\operatorname{Cov}(X_0,X_j)=
\frac{2\left(\operatorname{tr}(P P_j)-\beta^2/d\right)}{d(d+2)}.
\]

Hence

\[
\rho_j=\operatorname{Corr}(X_0,X_j)=
\frac{\operatorname{tr}(P P_j)-\beta^2/d}{\beta(1-\beta/d)}.
\]

Equivalently, using `g_j=tr(PP_j)/β`,

\[
\rho_j=\frac{g_j-\beta/d}{1-\beta/d}.
\]

Since projectors are positive semidefinite, `tr(PP_j)>0` for nonzero projectors. Independence in the exact probabilistic sense is therefore not generally available. More importantly, excess overlap above the random-projector baseline `β/d` produces positive second-moment dependence.

This does not by itself prove lower-tail union ordering; tail dependence is a stronger property. It does disprove independence as an exact model and gives a measurable quantity that experiments can test.

### 9.2 Exact guess-stage pair law (*derived and implemented*)

For secret support `S` uniform among `h`-subsets of `N` positions, two guessing windows `A,B` of size ζ and overlap `r` have counts `X=|S∩A|`, `Y=|S∩B|`. Their exact joint probability is

\[
\Pr(X=x,Y=y)=\frac{1}{\binom Nh}
\sum_{u,a,b,c}\binom ru\binom{\zeta-r}a\binom{\zeta-r}b\binom{N-2\zeta+r}{c}
\]

over nonnegative `u,a,b,c` with `u+a=x`, `u+b=y`, `u+a+b+c=h`. The implementation sums this directly for hit thresholds. This provides exact pairwise correlation data, though not the full `n`-fold union.

For hit threshold zero there is a sharper exact union expansion. Let `G` be the guessed coordinate set, `H` the secret support, and `E_j={H∩(G+j)=∅}`. For any nonempty rotation subset `T`,

\[
\bigcap_{j\in T}E_j
=
\left\{H\cap\bigcup_{j\in T}(G+j)=\varnothing\right\},
\]

so the number of hitting secrets in that intersection is exactly

\[
\binom{n-\left|\bigcup_{j\in T}(G+j)\right|}{h}.
\]

Therefore inclusion-exclusion gives the exact hit count

\[
\left|\bigcup_j E_j\right|
=
\sum_{\varnothing\ne T\subseteq \mathbb Z_n}
(-1)^{|T|+1}
\binom{n-\left|\bigcup_{j\in T}(G+j)\right|}{h}.
\]

This was implemented and checked against direct secret enumeration for best, worst and contiguous toy sets (`data/inclusion_exclusion_geometry.json`). The first-order term is `np`; the second-order term depends only on pairwise overlaps, hence on cyclic autocorrelation. Third- and higher-order terms depend on union sizes of triples and larger collections, so autocorrelation is not a complete sufficient statistic in general.

This distinction was tested exhaustively. At `(n,ζ,h,hg)=(16,4,6,0)`, every autocorrelation profile determined a unique hit count in the tested space. At `(16,5,5,0)`, four autocorrelation profiles each contained two distinct hit counts, `4128` and `4160`; explicit counterexample positions are stored in `data/autocorrelation_counterexamples.json`. Thus the original refined hypothesis must be narrowed: autocorrelation controls the pairwise/Bonferroni term, but does not always determine the exact union distribution.

For positive hit thresholds, define `q(c)` as the exact probability that two rotations whose coordinate sets overlap in `c` positions both hit. Bonferroni gives

\[
np-\sum_{0\le i<j\le n-1} q\bigl(|(G+i)\cap(G+j)|\bigr)
\le
\Pr\left(\bigcup_j E_j\right)
\le np.
\]

This motivates a weighted autocorrelation objective: minimize the sum of `q(A_G(d))` over nonzero cyclic separations. Unlike maximum-sidelobe minimization, this objective uses the actual hit threshold and finite-population pair law.

### 9.3 Baseline reproduction

Artifacts:

- `code/rotation_experiments.py`
- `code/run_rotation_focused.py`
- `code/decode_conditional.py`
- `code/exhaust_guess_geometry.py`
- `code/compare_guess_geometry.py`
- `code/design_low_autocorrelation.py`
- `code/analyze_exhaustive_geometry.py`
- `code/inclusion_exclusion_geometry.py`
- `code/test_autocorrelation_sufficiency.py`
- `code/design_weighted_autocorrelation.py`
- `code/paired_weighted_evaluation.py`
- `code/geometry_dispersion.py`
- `code/test_z128_regime.py`
- `code/pairwise_bonferroni_predictions.py`
- `code/verify_artifacts.py`
- `requirements-research.txt`
- `data/rotation_results_v2.json`
- `data/decode_conditional_v1.json`
- `data/decode_conditional_v2.json`
- `data/guess_geometry_exhaustive.json`
- `data/guess_geometry_comparison.json`
- `data/guess_geometry_optimization.json`
- `data/low_autocorrelation_designs.json`
- `data/exhaustive_autocorrelation_analysis.json`
- `data/inclusion_exclusion_geometry.json`
- `data/autocorrelation_sufficiency.json`
- `data/autocorrelation_counterexamples.json`
- `data/weighted_autocorrelation_designs.json`
- `data/paired_weighted_evaluation.json`
- `data/geometry_dispersion.json`
- `data/z128_regime.json`
- `data/pairwise_bonferroni_predictions.json`

Environment: Python 3.15 venv, numpy 2.5.5, fpylll 0.6.4, cysignals 1.12.6, Homebrew GMP/MPFR.

The baseline uses the same independence formula as `mlwe-hybrids/PrimalHybrid/lwe_rot_primal.py`. No attempt was made to run the Sage-dependent full estimator because the rotational probability question can be isolated without Sage.

Reproduction commands from the workspace root:

```sh
.venv/bin/python code/run_rotation_focused.py
.venv/bin/python code/decode_conditional.py
.venv/bin/python code/exhaust_guess_geometry.py
.venv/bin/python code/compare_guess_geometry.py
.venv/bin/python code/design_low_autocorrelation.py
.venv/bin/python code/analyze_exhaustive_geometry.py
.venv/bin/python code/inclusion_exclusion_geometry.py
.venv/bin/python code/test_autocorrelation_sufficiency.py
.venv/bin/python code/design_weighted_autocorrelation.py
.venv/bin/python code/paired_weighted_evaluation.py
.venv/bin/python code/geometry_dispersion.py
.venv/bin/python code/test_z128_regime.py
.venv/bin/python code/pairwise_bonferroni_predictions.py
.venv/bin/python code/verify_artifacts.py
```

The first command rewrites `data/rotation_results_v2.json`; the second writes `data/decode_conditional_v2.json`; the geometry commands write their corresponding files. `verify_artifacts.py` performs consistency checks without rewriting experiment outputs. All experiment scripts use fixed seeds, apart from timing fields. Exact enumeration in the first command is the slowest step. The weighted-geometry suite is reproducible but longer because it runs optimization and paired 100k–200k-trial evaluations. SHA-256 artifact hashes are in `artifacts/SHA256SUMS.txt`.

### 9.4 Guess-stage results: geometry is the missing variable

**Exact exhaustive toy result.** For `(n,k,h,ζ,hg)=(16,1,6,4,0)`, all 1820 coordinate sets were evaluated over all 8008 secrets (`data/guess_geometry_exhaustive.json`). The single-rotation hit probability is `p=0.115385` and the independence estimate is `1-(1-p)^16=0.859372`.

| geometry class | exact any-rotation hit probability | correction `log2(ind/actual)` | amplification |
|---|---:|---:|---:|
| best coordinate sets (192 tied) | **0.965035** | **−0.167 bit** | 8.36× |
| worst coordinate sets (4 tied) | **0.440559** | **+0.964 bit** | 3.82× |

The worst sets are rotation-periodic, e.g. `{0,4,8,12}`, whose rotations repeat exactly at separations 4, 8 and 12. Best sets have nearly flat cyclic autocorrelation: almost every nonzero separation has overlap 0 or 1. This is precisely the design language of modular Golomb rulers, cyclic difference sets and low-autocorrelation sequences. The result is exact, not Monte Carlo.

**Contiguous versus random geometry at larger scale.** A contiguous cyclic segment is the natural naive implementation; a random fixed coordinate set is closer to what Ogilvie's simulation code samples. Monte Carlo results (`data/guess_geometry_comparison.json`) show a large geometry effect:

| parameters | geometry | threshold | actual any | independence | correction |
|---|---|---:|---:|---:|---:|
| n=1024,k=1,h=64,ζ=256 | contiguous | 4 | 0.0032 | 0.0649 | **+4.343 bits** |
| n=1024,k=1,h=64,ζ=256 | random | 4 | 0.0664 | 0.0649 | −0.032 bit |
| n=1024,k=1,h=64,ζ=256 | contiguous | 5 | 0.0110 | 0.2619 | **+4.574 bits** |
| n=1024,k=1,h=64,ζ=256 | random | 5 | 0.2710 | 0.2619 | −0.049 bit |
| n=1024,k=2,h=64,ζ=256 | contiguous | 0 | 0.0116 | 0.1583 | **+3.771 bits** |
| n=1024,k=2,h=64,ζ=256 | random | 0 | 0.1564 | 0.1583 | +0.018 bit |
| n=1024,k=2,h=64,ζ=256 | contiguous | 1 | 0.1064 | 0.8358 | **+2.974 bits** |
| n=1024,k=2,h=64,ζ=256 | random | 1 | 0.8360 | 0.8358 | ≈0 |

Thus a contiguous-window interpretation of the attack would greatly overstate rotation amplification. A random coordinate set repairs most of that loss and matches the independence heuristic. This does **not** mean the estimator is wrong if the attacker is allowed to choose random coordinates; it means coordinate choice must be treated as part of the attack algorithm rather than implicitly assumed.

**Low-autocorrelation optimization.** A greedy sidelobe-energy optimizer reduced maximum cyclic overlap from 25 to 19 at `(n,ζ)=(256,64)` and from 84 to 71 at `(1024,256)` (`data/low_autocorrelation_designs.json`). At `(256,1,16,64,hg=0)`, hit probability rose from `0.8893` for a random set to `0.9035` for the optimized set (Monte Carlo standard error about 0.002 each), versus independence `0.8877`. At `(1024,1,64,256)`, no improvement was observed within sampling error: optimized/random hit probabilities were `0.0664/0.0670` at hg=4 and `0.2666/0.2694` at hg=5. Therefore maximum sidelobe reduction alone is not a universal objective; the full autocorrelation spectrum and hit threshold matter.

**Weighted autocorrelation optimization.** The stronger objective from the exact pair law replaces sidelobe energy by the sum of overlap-dependent pair-hit probabilities. A simulated-annealing optimizer (`code/design_weighted_autocorrelation.py`) reached objective values near the flat-autocorrelation floor. Paired evaluation then reused the same random secrets for random and optimized sets, eliminating independent sampling noise (`data/paired_weighted_evaluation.json`, `data/z128_regime.json`).

| parameters | threshold | random | weighted-optimal candidate | paired difference | McNemar z | probability log2 ratio |
|---|---:|---:|---:|---:|---:|---:|
| n=256,ζ=64,h=16 | 0 | 0.89130 | **0.90745** | +0.01615 | 12.03 | +0.0259 |
| n=1024,ζ=256,h=64 | 4 | 0.06520 | 0.06532 | +0.00011 | 0.14 | +0.0024 |
| n=1024,ζ=256,h=64 | 5 | 0.26126 | **0.26491** | +0.00365 | 2.62 | +0.0200 |
| n=1024,ζ=128,h=64 | 1 | 0.80037 | **0.80770** | +0.00733 | 5.85 | +0.0132 |

The improvements are statistically real in three regimes but cryptographically tiny. Because optimized geometry does not change the guessing search space or lattice-reduction cost in the simplified model, the log2 probability ratio is a first proxy for repeat-cost reduction. The best tested attack-like gain is only about **0.02 bits**, far below the multi-bit rotation advantage itself. The large effect is therefore not “optimized sets beat random sets”; it is “bad geometry catastrophically loses rotation amplification, while random geometry is already close to optimal.”

The pairwise Bonferroni calculation supports this interpretation (`data/pairwise_bonferroni_predictions.json`). At `(1024,256,64,hg=5)`, the second-order lower bound improved from `0.2579` for a random set to `0.2601` for the weighted candidate, close to the paired measurements `0.26126/0.26491`. At `(256,64,16,hg=0)`, `np>1`, so the second-order lower bound is vacuous and higher-order terms dominate. This explains why toy cases can show large gains while attack-scale gains compress.

Random-geometry dispersion measurements (`data/geometry_dispersion.json`) further show concentration: at `(1024,256)`, 16 random coordinate sets had mean hit probabilities `0.0650` (hg=4) and `0.2623` (hg=5), with dispersion close to binomial Monte Carlo error. Random geometry is therefore not merely one lucky baseline; it is a concentrated baseline.

### 9.5 Decode-stage conditional lattice experiments: a validated negative result

The first implementation accidentally encoded the transpose of the intended row lattice and produced apparent 0.2–0.5 bit independence errors. That orientation was wrong for the primal q-ary lattice. After correcting it and verifying the lattice relation `qu+As` explicitly, the apparent correction disappeared. This false start is reported because it is exactly the kind of estimator artifact the research question concerns.

For correctly oriented lattices, directions were sampled on the unit sphere. Three displacement models were tested: continuous Gaussian, rounded Gaussian `(σ=3.2)`, and centered binomial CBD(2). LLL experiments at dimensions 32, 48 and 64 gave corrections generally within ±0.02 bits at the 5% and 10% lower-tail quantiles. Small-block BKZ experiments gave a residual +0.11–0.13 bit anomaly at dimension 32 but approximately zero at dimensions 48 and 64; the dimension-32 anomaly is retained as unexplained rather than hidden. At dimension 64, using four lattices and 900 directions per lattice, BKZ corrections at the 5%/10% quantiles were −0.014/−0.007 bits for continuous Gaussian and −0.017/−0.004 bits for rounded Gaussian.

Representative LLL results for continuous Gaussian:

| n | β | quantile | actual any | independence | correction |
|---:|---:|---:|---:|---:|---:|
| 16 | 8 | 0.05 | 0.5559 | 0.5599 | +0.011 bit |
| 16 | 8 | 0.10 | 0.8054 | 0.8147 | +0.017 bit |
| 24 | 10 | 0.05 | 0.7118 | 0.7080 | −0.008 bit |
| 24 | 10 | 0.10 | 0.9292 | 0.9202 | −0.014 bit |
| 32 | 12 | 0.05 | 0.8061 | 0.8063 | ≈0 |
| 32 | 12 | 0.10 | 0.9647 | 0.9657 | +0.001 bit |

The exact sphere covariance formula was validated separately: predicted separation-correlation profiles matched measured profiles with mean absolute errors around 0.001–0.002 for the correctly oriented lattices. Crucially, measured projector overlaps were close to the random-projector baseline `β/d`, so the predicted dependence was near zero. The negative result is therefore not merely absence of evidence; it has a geometric explanation.

### 9.6 Negative and control results

- Independent-column negative controls reproduced the independence curve within about 1–2% relative probability.
- The initial decode implementation used unnormalized Gram-Schmidt vectors and produced nonphysical scores; this was fixed before analysis.
- A second, more consequential implementation error transposed the intended primal lattice relation. The apparent decode-stage correction produced by that wrong lattice is discarded. Backup files are retained for auditability.
- Early guess experiments used saturated hit probabilities near 1 and could not measure dependence.
- scipy installation failed under Python 3.15; no scipy-dependent result is used.
- Low-autocorrelation optimization improved one 256-dimensional case but not the tested 1024-dimensional case. This is a negative result for using maximum sidelobe as the sole optimization objective.

### 9.7 Interpretation

The decode-stage independence heuristic is empirically sound on correctly oriented toy primal lattices, consistent with DRAWDOWN's reported toy validation. The exact covariance formula remains useful because it identifies what would have to change at larger scale: excess projector overlap above the random baseline.

The real new opening is the guessing stage's coordinate geometry, but the second experiment round sharply narrowed its practical upside. Exact exhaustive search proves that coordinate design can change hit probability enormously at fixed search-space size. Yet paired attack-like experiments show random coordinate sets are concentrated near optimal; weighted optimization gives statistically real gains of only about 0.01–0.03 bits of probability/cost proxy. The publication-quality contribution is therefore a **correction and diagnostic**, not a new attack: estimators should specify coordinate geometry, contiguous/periodic choices can invalidate rotation credits, exact counterexamples show independence is false, and pair-weighted autocorrelation explains the leading correction.

---

## 10. Expected contribution

The completed initial phase already contributes:

1. a rigorous link between coefficient-isometry hybrid attacks and cyclic combinatorial design;
2. an exact inclusion-exclusion union law at hit threshold zero;
3. an exact overlap-dependent pairwise law and weighted-autocorrelation optimization objective for positive thresholds;
4. explicit counterexamples showing that rotational independence and autocorrelation sufficiency are both false in general;
5. paired attack-scale evidence that random geometry is concentrated close to optimal, with optimized gains around only 0.01–0.03 bits in tested regimes;
6. a validated decode-side diagnostic showing when rotation-projector overlap is close enough to the random baseline for independence to be safe.

A full project would extend this into an estimator-quality correction framework: coordinate geometry as an explicit input, certified Bonferroni/exact bounds, module-rank constructions and recomputation of affected sparse-secret rows. Researchers would care less because of a new speedup than because current rotation credits are mathematically under-specified. The work can either certify that existing random implementations are sound or identify parameter regimes where implementation geometry materially changes reported bit security.

---

## 11. Publication potential

Realistic assessment changed after the second experiment round. The work is currently suitable for a careful **IACR ePrint note or workshop paper**, not a strong CRYPTO/EUROCRYPT attack paper.

- **Best fit now:** IACR ePrint plus a lattice-cryptography workshop, framed as exact analysis and estimator methodology.
- **Combinatorial venue:** possible if the exact classification of optimal cyclic guessing sets is extended; ANTS or a design-theory workshop would be more plausible than a top cryptography venue.
- **Top-tier cryptography venue:** only if future work proves a general estimator correction affecting real parameter rows or finds a substantially larger cost-adjusted improvement than the observed ~0.02 bits.
- **CHES/TCHES:** only if implementation geometry in a real GPU attack becomes central.

Minimum credible submission requirements now present: exact toy enumeration, exact inclusion-exclusion validation, pairwise law, autocorrelation counterexamples, paired attack-scale tests, prior-art implementation audit and reproducibility package. Still missing: module-rank exactness, integration into a production estimator, real sparse-FHE row recomputation, and attack-quality BKZ decoding evidence.

---

## 12. Next research milestones

1. **Write the methodological note first.** The current results are already coherent as a short paper: exact counterexample, inclusion-exclusion law, pair-weighted objective, paired scaling tests and negative practical-impact result.
2. **Extend exactness beyond pairs.** Derive tractable third-order or full union bounds for positive hit thresholds; use transfer matrices or generating functions. This is the main mathematical gap.
3. **Classify small optimal sets.** Extend exhaustive classification beyond `(16,4)`/`(16,5)` and compare optima with modular Golomb rulers, difference packings and optical orthogonal codes.
4. **Module-rank construction.** Extend design and exact evaluation to k ring rows, including row-weight allocation.
5. **Production-estimator integration.** Patch the enhanced lattice-estimator so coordinate geometry, pairwise corrections and optimized-geometry upper envelopes are explicit. Recompute the exact sparse-FHE rows from Hou–Jiang rather than synthetic lookalikes.
6. **Decode follow-through.** Measure `tr(PP_j)` and actual decoding events on attack-quality BKZ bases at larger dimensions; the present toy result is validation, not a proof at scale.
7. **Final novelty review.** Cite Hou–Jiang Assumption 1 precisely, distinguish heuristic validation from exact equality, and search homometric-set/cyclic-difference literature before claiming priority.
8. **Decision point.** If no parameter row moves by at least ~0.1 bits after full cost accounting, publish as a methodological correction/workshop note rather than an attack improvement.

---

## Bibliography and source links

1. Anthropic, *Galactic quasi-polynomial quantum algorithms for integral and module lattices*, Nov. 2026. Local copy `literature/01-quasi-polynomial-quantum-algorithms.txt`; Lean index https://github.com/anthropics/formal-math/tree/main/lattices
2. Anthropic, *Approximate search SVP reduces to SIS and SIVP and, quantumly, to LWE and GapSVP*, Nov. 2026. Local copy `literature/02-search-svp-to-sis-and-lwe.txt`
3. Anthropic, *A converse of the dual attack, and a quantum equivalence of SIVP and LWE at small noise rates*, Nov. 2026. Local copy `literature/03-converse-of-the-dual-attack.txt`
4. Anthropic formal-math repository, https://github.com/anthropics/formal-math
5. OpenAI, *The Exponential Time Hypothesis is False*, revised 25 Oct. 2026, https://github.com/openai/math/tree/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026
6. Anthropic formalized ETH project, https://github.com/anthropics/formal-math/tree/main/eth
7. Ogilvie, *On the Concrete Hardness Gap Between MLWE and LWE*, ePrint 2026/279, https://eprint.iacr.org/2026/279
8. Ogilvie estimator code, https://github.com/TabOg/mlwe-hybrids
9. Hou and Jiang, *Careful with the Ring: Enhanced Hybrid Decoding Attacks against Module/Ring-LWE*, ePrint 2026/366, https://eprint.iacr.org/2026/366
10. Hou and Jiang enhanced attack implementation, https://github.com/identitymapping/enhanced_hybrid_attack
11. Hou and Jiang enhanced lattice-estimator implementation, https://github.com/identitymapping/enhanced_lattice-estimator
12. Buratti, *New Results on Modular Golomb Rulers, Optical Orthogonal Codes and Related Structures*, arXiv:2007.01908, https://arxiv.org/abs/2007.01908
13. *Unit Actions on Homometric Five-Point Subsets of Cyclic Groups*, arXiv:2608.11414, https://arxiv.org/html/2608.11414
14. Zisckind, *DRAWDOWN*, Zenodo records https://doi.org/10.5281/zenodo.22898251 and https://doi.org/10.5281/zenodo.23161259
15. Liu, Zhang, Ren, *A Deterministic Subexponential-time Algorithm for the Discrete Logarithm Problem*, ePrint 2026/3020, https://eprint.iacr.org/2026/3020
16. Corrigan-Gibbs, Henzinger, Wu, *The Structured Generic-Group Model*, ePrint 2026/384, https://eprint.iacr.org/2026/384
17. Gao and Hu, *Provable Recovery of RSA Private Exponents below N^(11/42−ε)*, ePrint 2026/1478, https://eprint.iacr.org/2026/1478.pdf
18. Ding, *Computing Asymptotic Bounds for the Automated Coppersmith Method via Linear Programming*, ePrint 2026/1027, https://eprint.iacr.org/2026/1027
19. Wesolowski, *The supersingular isogeny problem in time and memory p^(1/3+o(1))*, ePrint 2026/1486, https://eprint.iacr.org/2026/1486
20. Mamah, *Complexity Analysis and Security Implications of the New Isogeny-Path Algorithm*, ePrint 2026/1821, https://eprint.iacr.org/2026/1821
21. Li et al., *Pushing Collision Attacks on SHA-2 to 39 Steps*, ePrint 2026/1120, https://eprint.iacr.org/2026/1120
22. Li et al., *Collision Attacks on SHA-256 up to 37 Steps with Improved Trail Search*, ePrint 2026/232, https://eprint.iacr.org/2026/232
23. Kobeissi, *FATT Chance: On the Robustness of Standalone and Hybrid ML-KEM Key Exchange in TLS 1.3*, ePrint 2026/1147, https://eprint.iacr.org/2026/1147
24. *Verification Theatre: False Assurance in Formally Verified Cryptographic Libraries*, ePrint 2026/192, https://eprint.iacr.org/2026/192
25. Wang et al., *Adams Bridge is Falling Down*, ePrint 2026/3027, https://eprint.iacr.org/2026/3027
26. *When Module Lattice Leaks: Horizontal Fusion Attacks on ML-DSA Implementation*, ePrint 2026/1904, https://eprint.iacr.org/2026/1904
27. Jaiswal, Das, Saha, *Default Correct: A New Fault Surface in the Comparison Booleanisation of Kyber-KEM*, ePrint 2026/2069, https://eprint.iacr.org/2026/2069.pdf
28. Jahandideh, *Too Small to Hide: Single-Trace Key Recovery from ML-KEM Key Generation*, ePrint 2026/2137, https://eprint.iacr.org/2026/2137
29. Jain, Lin, Liu, Saha, *New Techniques for Fast and Shallow FHE Bootstrapping and Beyond*, ePrint 2026/1730, https://eprint.iacr.org/2026/1730.pdf
30. *Algorithms for Sparse LWE and LPN with Small Secrets*, ePrint 2026/1550, https://eprint.iacr.org/2026/1550.pdf
31. *Akita: A High-Performance Lattice-Based Polynomial Commitment Scheme*, ePrint 2026/1983, https://eprint.iacr.org/2026/1983.pdf
32. Ducas and Pulles, *Does the Dual-Sieve Attack on Learning with Errors even Work?*, ePrint 2023/302, https://eprint.iacr.org/2023/302
33. Wu and Xu, *Enhancing the Dual Attack against MLWE*, ePrint 2022/1661, https://eprint.iacr.org/2022/1661
34. Bernstein and Lange, *Challenges in evaluating costs of known lattice attacks*, https://hyperelliptic.org/tanja/vortraege/20200219.pdf
35. MechCrypto NGCC campaign, ePrint 2026/3050, https://eprint.iacr.org/2026/3050