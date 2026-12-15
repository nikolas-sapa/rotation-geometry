# Rotation-III working state

Workspace: `/Users/nikolassapalidis/scratch/rotation-iii-worktree`, branch `rotation-iii/implementation-audit`, base commit `015a3135b6aa95ca72362186ce1a33ddd2b0ab33`. Do not push.

Mission: audit whether any real hybrid-attack implementation, benchmark harness, or parameter-selection artifact uses structured coordinate geometry (contiguous/periodic dropped columns or structured rotation subsets). Deliver machine-readable registry, corrected costs if positive, adaptive-geometry analysis, estimator archaeology, publication decision, notification drafts if positive.

## Provenance
`rotation3/data/audit_targets.json` records 23 pinned shallow clones. Key pins:
- enhanced_hybrid_attack d60cac04dea5a397b8489cce7171f3fe38b277d8
- enhanced_lattice-estimator f8968ad9cba1d6fe0aeaa825d7ad6e39ea3551a3
- mlwe-hybrids a92f335665eef69927d2d8f49832bd595a6dac32; primal estimator submodule 6019056011d10d7e9c30a0d5da2d2f729fbc2eec; DualHybrid e2104ca50a293ed09b8fcec703cd2b143d21bee8
- GPUPrimalHybrid 07984853d35e800b29f5201cb48d5d4c948767ed
- plvie-LWE_attack 9b45d7ef20d42de5b92da8d221f718f51178eb74
- rlwe-params 11ebc9c387339423b288830fb341471542bb4498
- openfhe-lattice-estimator 4f11581ba0f3118f2d4e39ffd8566a2fb42a6188; openfhe-development b59e1f291965f14fbee5172cd83a20f5b856204f
- HElib 3e337a66a91a92d49de6a9505340826b0eb71081; lattigo f78fcfa62615a71b4b3e9246435da2295777ada2; SEAL 61cc4c779e4fac2ef13f8d3daab716298d345e2e
- lattice-estimator 67e4e7d7f658b572128c22698a0fb6226e1e8358
- ludopulles estimator branches: gpu-primal-hybrid b7eda3d9716fc1699201ab250fd649d40bf9d200; primal-meet-hybrid 128f73ff3340df118fc147a89c38e1f5d0f53df7; hkls b867a402e22f4903c2b553661b8a3cfacae8ce34; mlwe f966e5f70356a19660e6d40383f123b6e3f64fa7
- hybrid_attacks 451165dfd0ce99595fb5434a5651583b453099af; LatRedHybrid f6bf829880b72814c0a5e0e085d06f5c2eaa31a5; SparseLWE-estimator 25aa7f508863d1a8ca7514836be227a898ccf004; PrimalMeetLWE 61115115830c909e42758f2774606074bf98afb1; g6k_hybrid bd72687b2ebbaff16fb692259f83b327bbcd9586
- eprint-2025-1002 34d8e6c1fadd87edc7d8b1184ea4dd344c036cab pins GPUPrimalHybrid 07984853...

## Confirmed findings so far
1. enhanced_hybrid_attack `enhanced_attack.py`: production path is random pseudorandom dropped columns. `pick_columns` lines 568-573: `np.random.default_rng(_seed).permutation(n)`, returns sorted random subsets; `drop_and_solve` lines 576-592 uses `_seed=iteration`. Sorting is canonical storage, not structure. Rotation loop lines ~779-849 is `for rotind in range(n)`, sequential but exhaustive: all n rotations are materialized into `b_vecs_list` and processed multi-target. Exhaustive ordering has no subset-geometry effect. There is no truncated structured rotation prefix. Secret-dependent selection exists only in `drop_and_solve_correct_guess` lines ~595-621, an oracle validation path enabled by `--correct`, not the real attack.
2. enhanced_hybrid_attack benchmark logs `results/enhanced_attack_results/Ter_1024_26_w9.txt`: multiple correct rotation indices in same outer iteration (70,356,718 iteration 0; 344,686 iteration 1). These are hit diagnostics while scanning all rotations, not evidence of nonconsecutive rotation ordering.
3. GPUPrimalHybrid base `attack.py` lines 409-451: same random-permutation dropped columns per iteration, no ring-rotation exploitation. `attack_testing.py` lines 1785-1855 chooses random kept columns and uses secret only to abort/test, not to select geometry. Commented-out oracle selection is disabled.
4. mlwe-hybrids `PrimalHybrid/lwe_rot_primal.py`: estimator only, not implementation. Lines 31-44 multiply search space by poly_degree and use independence `1-(1-p)^poly_degree`; lines 308-310 default poly_degree=params.n; lines 381-385 amplify repetitions. No rotation cap. No coordinates implemented.
5. mlwe-hybrids `simulations/primal/simulate_probabilities.py`: simulation chooses uniform random key and uniform random guessing set lines 24-33, then exhaustively rotates by cyclic +1 shifts lines 41-56. Random dropped geometry, exhaustive rotations.
6. Rotation-II inherited facts: random implementations operationally exact/absorbed in all 3 rows/regimes; contiguous dropped blocks catastrophic (+5.06 bits small row, +7.96 bits FHE row); Ogilvie anti-saturated exact pair analysis shows first-order domination for random geometry but contiguous pair inflation up to 1e14x.

## Audit interpretation rules
- `sorted(random_permutation[:k])` remains a uniform random k-subset; sorting is not structured geometry.
- Sequential `range(n)` over all rotations is exhaustive and therefore no rotation-subset geometry. A sequential prefix of length R<n is semi-structured but Rotation-II showed consecutive rotation order is not the catastrophic mechanism when dropped columns are random.
- Homomorphic evaluation rotations in HE libraries are unrelated to attack rotations and must not be counted.
- Estimator scripts that never instantiate coordinates are model artifacts, not structured implementations. Classify their rotation model for archaeology separately.

## Immediate remaining audit tasks
1. Inspect concise evidence in: plvie-LWE_attack, g6k_hybrid, CodedDualAttack/mlwe dual, ludopulles primal-meet-mlwe estimator, rlwe-params adapters/tables, openfhe-lattice-estimator, openfhe-development binfhe constants, HElib security estimation, Lattigo/SEAL security docs, classic estimators (LatRedHybrid, SparseLWE, hybrid_attacks).
2. Write machine-readable implementation registry JSON with file/line/commit and classifications.
3. Estimator archaeology registry JSON.
4. Adaptive geometry analysis. Key seed: only oracle correct-guess path is secret-dependent; real attack random geometry independent of secret. Need formal result or computational boundary.
5. If no structured production cases: no end-to-end correction needed; publication decision negative audit completion. Still quantify semi structured cases if any.
