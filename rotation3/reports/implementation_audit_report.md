# Rotation-III implementation reality audit

Date: 2026-12-15  
Workspace branch: `rotation-iii/implementation-audit`  
Machine-readable outputs: `rotation3/data/implementation_audit_registry.json`, `rotation3/data/estimator_archaeology_registry.json`, `rotation3/data/structured_cases.json`, `rotation3/data/adaptive_geometry_analysis.json`

## Bottom line

No audited production rotation-exploiting implementation uses structured dropped-coordinate geometry. The only rotation-exploiting attack implementation found, `identitymapping/enhanced_hybrid_attack`, chooses fresh random dropped columns and scans all ring rotations. Its secret-dependent selection logic is confined to the `--correct` oracle validation harness and is not an attacker capability.

Two genuine structured coordinate layouts were found, but both are nonrotating:

1. `ElenaKirshanova/g6k_hybrid` guesses a terminal contiguous suffix.
2. `TabOg/CodedDualAttack` uses a contiguous prefix/suffix split for FFT and lattice coordinates.

They are real structured implementations, and useful negative controls, but neither implements ring-rotation amplification. Consequently they do not inherit the rotation union model and no published rotation-amplified cost row is affected.

## Classification summary

| Artifact | Rotation role | Coordinate geometry | Rotation order | Audit verdict |
|---|---|---|---|---|
| `identitymapping/enhanced_hybrid_attack` `enhanced_attack.py` | all rotations, multi-target | random pseudorandom subset per iteration | exhaustive sequential | safe for static rotation model |
| `GPUPrimalHybrid`, `plvie/LWE_attack` | none | random pseudorandom subset | n/a | outside rotation union |
| `TabOg/mlwe-hybrids` primal simulation | exhaustive rotations | random guessing set | exhaustive sequential | random geometry |
| `TabOg/mlwe-hybrids` dual simulation | random rotation per subset | random fixed columns/subsets | random rotation indices | random geometry |
| `g6k_hybrid` | none | contiguous terminal suffix | n/a | structured but nonrotating |
| `CodedDualAttack` verification harness | none | contiguous prefix/suffix split | n/a | structured but nonrotating |
| `RotPrimalHybrid`, primal-meet MLWE, `rlwe-params` | estimator-only rotation models | no coordinates instantiated | no coordinates instantiated | independence model only |
| OpenFHE estimator/tooling | hybrids denied or absent | no attack geometry | no attack geometry | ignores rotations |
| HElib, Lattigo, SEAL artifacts | no local rotation-attack model | no attack geometry | no attack geometry | no local rotation model |

## Key evidence

### Hou–Jiang enhanced attack

`enhanced_attack.py` lines 568–573 choose `np.random.default_rng(seed).permutation(n)` and sort random subsets. Lines 576–592 pass `seed=iteration`, so geometry is re-randomized across outer iterations. Lines 779–849 construct every rotation index `rotind in range(n)` before multi-target solving. Sorting is canonical storage, not structure. Sequential ordering is exhaustive and therefore does not select a structured rotation prefix.

The secret-dependent path at lines 595–621 belongs to `drop_and_solve_correct_guess`. It deliberately creates the correct oracle guess and is reached only through the `--correct` validation mode. It must not be interpreted as attacker geometry.

### Structured negative controls

`g6k_hybrid/hybrid_attack.py` line 129 splits a target as `t[:-n_guess_coord]` and `t[-n_guess_coord:]`; line 184 repeats that terminal suffix split in the batch/debug variant. `CodedDualAttack` `Algorithm.py` lines 69–71 and 168–170 split the first `n_fft` columns from the following `n_lat` columns. These are exactly the kind of contiguous layouts that would be dangerous under rotation amplification, but neither artifact implements rotation amplification.

## Cost-row consequence

Zero corrected published cost rows follow from this audit. Rotation-II already quantified the contiguous counterfactual: +5.0599 bits for `Ter_1024_26_w9` and +7.96 bits for `c25_param_15`. Those numbers remain boundary measurements, not corrections to real published rows, because no production rotating implementation audited here uses the dangerous geometry.

No author notification is required. No public insecurity claim is made.

## Adaptive-geometry result

Adaptive geometry is a valid theoretical escape hatch but is absent from audited production paths.

- Static absorption applies where dropped columns are independently seeded and rotations are exhaustive, as in the audited production attack.
- Oracle-adaptive selection trivially breaks absorption: the correct-guess harness forces the desired nonzero weight into dropped columns. This proves the adaptive boundary but has no real attacker meaning.
- A stronger non-oracle adaptive attacker could select coordinates using public samples or failed decoding transcripts. That makes geometry correlated with the secret posterior and lies outside the static Rotation-II theorem. No audited implementation does this, so it is a frontier research question, not a correction.

Details are in `rotation3/data/adaptive_geometry_analysis.json`.

## Estimator archaeology highlights

- Hou–Jiang enhanced estimator: independence over a cost-balanced `bound = min(deg_ring, floor(bkz_cost/svp_cost)+1)`; silent rotation cap.
- Ogilvie `RotPrimalHybrid`: independence over all `poly_degree` rotations; no cap.
- Pulles MLWE primal-meet branch: independence over all `ringdeg` rotations; meet cost multiplied by `ringdeg`.
- `rlwe-params`: inherits whichever backend estimator row is selected.
- Legacy NTRU estimators: assume `n-t` good rotations with independence.
- Mainline lattice-estimator: NTRU helper has independence option; ordinary LWE hybrid rows do not exploit rotations.
- OpenFHE parameter generator: explicitly denies all hybrid attacks, hence ignores rotation amplification.
- HElib/Lattigo/SEAL: no local rotation-union model found.

The machine-readable registry is `rotation3/data/estimator_archaeology_registry.json`.

## Publication decision

The positive-correction paper is not supported by the evidence. The supported publication is completion of the negative audit plus an implementation-hygiene boundary result:

1. Random rotation implementations are faithful in practice.
2. Independence remains operationally absorbed for those implementations.
3. Structured implementations exist in the wider hybrid ecosystem, but currently only in nonrotating attack paths.
4. If those engineering layouts are ever composed with rotation amplification, Rotation-II's 5–8 bit loss becomes live.
5. Estimator archaeology exposes an important modeling split: silent capped rotations in Hou–Jiang versus uncapped independence in Ogilvie/Pulles lineage.

This is publishable as a negative audit / community-registry paper, not as a break of deployed parameters.

## Integrity notes and limitations

- All audited upstream repositories were shallow-cloned at pinned commits recorded in `rotation3/data/audit_targets.json`.
- Homomorphic evaluation rotations in FHE libraries were excluded; they are unrelated to attack rotations.
- The audit is source-based. Large vendor libraries were checked for parameter/estimator coordinate enumeration, not line-by-line for unrelated homomorphic rotation APIs.
- Bitbucket historical submodules of `hybrid_attacks` could not be recovered at the exact expected pins; the lineage gap is recorded in provenance. This does not affect the rotation conclusion because those classic estimators do not implement cyclic rotation geometry.
