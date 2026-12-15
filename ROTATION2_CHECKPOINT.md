# Rotation-II checkpoint

Workspace `/Users/nikolassapalidis/scratch/rotation-ii-worktree`, branch `rotation-ii/end-to-end-cost`, base `4d06f28`. Do not touch release checkout.

## Mission and sources
- Objective: decide positive/negative/boundary for coordinate geometry after full end-to-end cost accounting; no panic framing or production break claims.
- Open Cryptology mirror PDFs: 279 sha256 `afeea943756d4216c2db3ec70c8430aa567102f696d5334793f6d4267bbbe8aa`; 366 sha256 `ae61ad530b17d1b8b4cf376d032d86ce8869e16d2fab2719c621cd02b5a8a350`. Direct ePrint blocked; provenance deviation.
- Clones: enhanced_hybrid_attack `d60cac04`; enhanced_lattice-estimator `f8968ad`; mlwe-hybrids `a92f335`.

## Core cost-model facts
- Hou estimator: effective rotation `bound=deg_ring` capped to `int(bkz_cost/svp_cost)+1`; decoding multiplied by `bound*ssf(search_space)`; hit probability `1-(1-p_S)^bound`; final integer repetitions `prob_amplify(0.99, probability)`. All-rotation production audit is not exactly estimator geometry.
- Vendored benchmark estimator in `enhanced_hybrid_attack/lattice-estimator` differs slightly and is row-relevant.
- Primary row: `Ter_1024_26_w9`. Published detailed output: n=1024 q=41223389 w=9 beta54 eta2 zeta809 |S|2^20.3 h'=2 prob_babai .850 d428 prob .272 single_prob .272 repetitions15 m212 rop2^50.7 red2^49.7 svp2^49.7.
- Hypergeometric single-rotation p=0.0004039448821225109. Full-R1024 independence=0.3388160091472454. Published total .272/prob_babai .85 implies guess union .32 and effective continuous R=954.5475; integer anchor R0=955. repetitions ceil(log(.01)/log(1-.272))=15.
- Cost replica anchor: postrepeat red=svp=2^49.7. one-iteration BKZ C0=2^49.7/15. marginal rotation cost=C0/955. iteration cost C0*(1+R/955), total = integer repetitions times iteration cost. At R=955 independent union .320124, total prob .272106, reps15, total log2 about 50.607, reproducing printed 50.7 up to rounded printed inputs.

## Current artifacts/state
- Created `rotation2/code/rotation2_cost_model.py`. It loads random/contiguous positions from `data/production_row_audit.json`, evaluates paired Monte Carlo hit probabilities for rotation counts [128,256,512,768,955,1024], consecutive vs fixed random rotation order, random dispersion sets, pair diagnostics, exact toy control, then writes `rotation2/data/ter1024_w9_end_to_end.json`.
- Background shell id `0acd73`: running cost model with 100000 trials; output log `rotation2/logs/cost-model-run.log`.
- Docker Sage x64 image pulled, 4.76GB, digest `sha256:310dfe23fc786f3a5a06a7b0387c60201ec79b32c0db941b7624505ee5edb565`. Add `-i` when feeding scripts through stdin.
- numpy 2.4.6 installed in worktree `.venv` on python3.11; python3.12 exists at `~/.local/bin/python3.12`.

## Immediate next steps
1. Read background run output. Fix bugs if any. Inspect JSON key numbers.
2. Compare consecutive vs random rotation-order hit probabilities at R=955 and full R1024; compute cost scan integer repetitions and bit differences.
3. Optionally run exact upstream Sage fixed-cost validation in Docker for row params.
4. Write literature audit, baseline reproduction report, verdict, plots, README, hashes. Commit in isolated branch only. Do not push/submit/revise ePrint.

## Interpretation cautions
- Distinguish support-hit probability from total attack cost.
- If consecutive-prefix rotation subset lowers hit probability enough to change integer repetition count, correction may survive cost accounting for implementation-faithful truncation. If attacker can choose random rotation subsets, effect likely absorbed. Verdict may be boundary because estimator truncates rotations but does not specify subset geometry.
- Full rotation count R=N is invariant to rotation-subset ordering; geometry differences there arise only from dropped-column layout.
