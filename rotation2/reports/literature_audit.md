# Rotation-II literature and implementation audit

## Version boundary

The auditable artifacts are pinned as follows:

| artifact | version/commit | integrity/provenance |
|---|---|---|
| rotation-geometry v1.0.1 | release commit `4d06f28` | local release repository, branch `main` |
| Hou-Jiang implementation | `d60cac04dea5a397b8489cce7171f3fe38b277d8` | `enhanced_hybrid_attack` |
| Hou-Jiang estimator fork | `f8968ad9cba1d6fe0aeaa825d7ad6e39ea3551a3` | `enhanced_lattice-estimator` |
| Ogilvie implementation | `a92f335665eef69927d2d8f49832bd595a6dac32` | `mlwe-hybrids` |
| ePrint 2026/279 PDF mirror | sha256 `afeea943756d4216c2db3ec70c8430aa567102f696d5334793f6d4267bbbe8aa` | Open Cryptology mirror; direct ePrint access was blocked |
| ePrint 2026/366 PDF mirror | sha256 `ae61ad530b17d1b8b4cf376d032d86ce8869e16d2fab2719c621cd02b5a8a350` | Open Cryptology mirror; direct ePrint access was blocked |

The merged CRYPTO paper is a distinct versioned artifact. It has DOI `10.1007/978-3-032-35377-1_15`, pages 462-497. The audit does not silently equate search-snippet numbers across versions: older/cached text referenced up to 15 bits and 2-3 bits for Kyber; the extracted later text states up to 14.2 bits for sparse RLWE and around 1 bit for Kyber/ML-KEM. Any public writeup must cite exact versions.

## Hou-Jiang model

Hou-Jiang Assumption 1 equates two different experiments:

1. `N` trials with freshly random dropped-coordinate sets `J`.
2. one fixed random `J` reused for all `N` rotations.

Both are assigned success probability `1-(1-p_S)^N`. Rotation-II treats the second, implementation-relevant experiment as a union of dependent cyclic events.

Their cost expression before estimator refinements is

`TehDec = (T_BKZ(beta,d-k) + N*|S|*T_bdd(d-k)) / (p_bdd*(1-(1-p_S)^N))`.

The implementation estimator refines this. In `lwe_primal.py`, when `structure_leverage=True` it initially sets `bound=deg_ring`, but caps it using

`if bkz_cost/svp_cost < bound: bound = int(bkz_cost/svp_cost)+1`.

The same `bound` then enters both cost and hit probability:

- decoding cost is multiplied by `ssf(search_space)*bound`;
- hit probability is set to `1-(1-p_S)^bound`;
- integer repetitions are `prob_amplify(0.99, probability)`.

Thus the estimator does not always model all ring rotations. It models an effective rotation count determined by cost balancing. A geometry audit over all `N` rotations is therefore not the same object as the estimator's probability model.

## Ogilvie model

Ogilvie's primal rotation model uses `S_rot(hg) = {X^j} x S_plain(hg)`, size `n|S_plain|`, with hit probability approximated by `1-(1-p(hg))^n`. The reduction/decoding analysis is otherwise inherited. Her dual model uses a conditional-independence heuristic given the total number of zero coefficients and explicitly notes that full independence can slightly overestimate hit probability. Kyber/ML-KEM rotation contributions in the final table are small, about 0-1.3 bits.

The Ogilvie implementation lineage differs from the Hou-Jiang implementation lineage. Ogilvie states that she extended lattice-estimator commit `6019056`; the Hou-Jiang enhanced estimator is based on community commit `e35f45b`. Numerical rows must not be compared as if they came from one estimator base.

## Implementation facts relevant to cost truth

1. The enhanced attack implementation loops rotations in a validation-oriented GPU solver. Its README characterizes the solver as optimizable. Published estimator cost `N*|S|*Tbdd` need not equal optimized batched marginal cost.
2. Sign assignments enter the guessed-vector search space but do not change support-hit events. For ternary secrets they affect enumeration cost, not the support-hit geometry.
3. Hit probability, repetitions, total cost, and bit security are separate. A probability correction changes end-to-end cost only through integer repetition counts, optimized rotation count, and marginal batching cost.
4. Memory and parallelization are not exposed in the benchmark row output. They are therefore reported as an unmodelled assumption rather than silently added.

## Primary row selected

`Ter_1024_26_w9` was selected because it is a real sparse Ring-LWE benchmark row with a complete published cost record and a corresponding implementation artifact:

`n=1024, q=41223389, w=9, beta=54, eta=2, zeta=809, h'=2, d=428, m=212`.

It is smaller than the large FHE rows, but it is the only row class in the audit with both implementation-faithful rotation behavior and exact fixed-cost estimator reproduction already available. Large FHE rows remain a necessary follow-up before broad claims.
