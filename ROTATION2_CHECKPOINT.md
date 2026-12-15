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

## PHASE 2 PLAN (user approved: "do the remaining things")

Phase 1 committed at `200b8b4`. Verdict: negative for Ter_1024_26_w9, contiguous boundary +5.06 bits.

Phase 2 objectives in priority order:
1. Fast pure-Python replica of Hou `enhanced_lattice-estimator` cost model (GSA shape, MATZOV/Kyber NN_AGPS list_decoding-classical, LLL, prob_drop, prob_babai, babai_cost). Deviations documented: float64 vs Sage exact arithmetic, own deterministic grid search instead of local_minimum.
2. Validate replica vs real Sage in Docker at fixed points, including FHE-row fixed points.
3. Full optimization (beta, zeta, h' shells, d) in replica for FHE rows. First `c25_param_15` (n=2^15, q=2^767, SparseTernary(96) so hw=192, Xe D3.19; published egv=128.83 gv=139.6 in `FHE_paper_estimate_results.csv`). Then if feasible `ccs23_param_15` (n=2^15, q=2^680, SparseTernary(64) hw=128; egv 136.53 gv 148.65) and `ec25_q_13` (n=8192, q=2^55, SparseTernary(15,16) hw=31; egv 130.48 gv 137.51).
4. Validate replica final fixed point in real Sage Docker; compare to published CSV.
5. Geometry-corrected recompute for FHE row: paired MC (implementation random vs contiguous stress), effective bound cap, integer repetitions, frozen AND fully reoptimized costs. egv/gv are mitm=False so ssf(x)=x, decoding cost linear in search space. ehg/hg use mitm=True, babai=True.
6. Ogilvie-lineage row if time permits (`mlwe-hybrids`, different estimator base commit 6019056, different cost accounting).
7. Memory/parallelism qualitative section, rotation-subset selection audit, 20+ random dispersion sets, sign/duplicate note.
8. Update verdict.md + README, commit phase 2 selectively.

Key FHE estimator facts (`enhanced_lattice-estimator` fork):
- `FHE_paper_estimate.py` egv call: `LWE.primal_hybrid(params, mitm=False, babai=False, red_cost_model=RC.MATZOV, deg_ring=params.n, structure_leverage=True)`. gv same without structure_leverage/deg_ring. Default red shape: check `estimator/conf.py` (likely gsa).
- zeta scan: coarse `range(0, min(zeta_max,n)+1, n//100)` then fine +-25 step 10, all with optimize_d=False. cost_zeta optimizes beta via `local_minimum(40, baseline_beta+1, precision=2)`; d optimization only when optimize_d=True. CHECK whether FHE fork ever sets optimize_d=True in final pass; the vendored benchmark fork never does.
- bound cap: `bound=deg_ring`; if `bkz_cost/svp_cost < bound` then `bound=int(ratio)+1`. Cost multiplied by `ssf(search_space)*bound`; probability `1-(1-p)^bound`; repetitions `prob_amplify(0.99, prob)`.
- Docker image local: `sagemath/sagemath:latest` amd64 digest `sha256:310dfe23fc786f3a5a06a7b0387c60201ec79b32c0db941b7624505ee5edb565`. Run pattern needs `-i` for stdin scripts.
- `.venv` has numpy 2.4.6 on python3.11.
- Deletion policy: trash only. Commit selectively; never commit `rotation2/upstream` or `rotation2/papers`.


## PHASE 2 PROGRESS SNAPSHOT
- `rotation2/code/hj_replica.py` COMPLETE and VALIDATED: float64 replica of enhanced fork cost model. Validated vs real Sage Docker at 5 fixed points with EXACT agreement: A n1024 egv (rop 53.6361), B n1024 ehg (48.5187 incl mitm factor), C/D n8192 degenerate points, and crucially c25_param_15 optimum fixed point beta328 zeta3627: Sage rop log2 128.8011416897568 = replica 128.801142. eta21 zeta3627 hw7 d58142 prob_log2 -0.0043357 reps1 all exact.
- scipy 1.17.1 installed in .venv (betainc C-speed; 1ms/eval). numpy 2.4.6.
- `rotation2/code/fhe_row_baseline.py` full optimization c25_param_15: egv 128.801 (published CSV 128.83), gv 139.520 (published 139.6). 15s total. Output `rotation2/data/fhe_baseline_replica.json`. Deviations: finer zeta refinement can only lower cost slightly; float64.
- c25_param_15 egv optimum: zeta 3627/32768 (11% dropped), h=192, hw shell 7, mean overlap per rotation 21.25, eta21 so NO prob_babai multiplication (eta<=20 fails): probability is PURE amplified shell hit union. p_shell exact 0.00017725713691620342, independence amplified 0.9969992010530156, reps=1.
- CRITICAL REGIME FINDING: reps=1 requires union>=0.99; independence gives 0.9970, margin only 0.007. reps=2 if union<0.99 doubles cost (+1 bit). So c25_param_15 egv is exactly at the integer-repeat boundary: even a ~0.7% relative geometry correction flips a full bit. This is the ideal stress row.
- gv optimum: beta350 zeta2319 hw10 d60752 prob 0.19411 reps22 rop 139.52.
- bound for egv = 32768 FULL (cap not triggered because single-SVP cost tiny vs BKZ: ratio huge).
- NEXT IMMEDIATE: paired MC union probability measurement n=32768 zeta3627 h192 hg7 over all 32768 rotations, designs: fixed random (implementation), contiguous stress, dispersion randoms. Precision needed +-0.001 on complement (failure ~0.003) so 100k trials planned. Write script `rotation2/code/fhe_geometry_mc.py`, output `rotation2/data/fhe_geometry_mc.json`. THEN: corrected frozen cost, reoptimized scan with union_prob_override correction ratio, verdict update, commit phase 2.
- REPLICA SEARCH DEVIATION NOTE: optimize_beta in replica uses coarse step20 then +-20 step1 refine (not upstream local_minimum). zeta scan matches upstream coarse n//100 + fine +-25 step10, plus extra +-12 step1 refinement (can only lower cost).


## PHASE 3 (user: importance + remaining research + repo + venues, no rush)
Commits: 200b8b4 phase1, f190db0 phase2.
Phase 3 tasks:
1. Ogilvie-lineage row analysis. KEY INSIGHT: her sparse_estimates.txt prints full cost dicts, so anchored analysis possible WITHOUT porting her estimator: freeze lattice-side red/svp, correct union prob via MC, recompute integer reps. Target row logn=13 logq=55 h=31 sigma3.2 (n=8192): ring_no_mitm rop130.7 beta195 zeta~2^12.7 |S|2^63.3 d2790 prob2^-40.5 reps2^42.7; ring_estimator_mitm 117.5; ring_square_root 113.0. ANTI-SATURATED regime: prob tiny, reps huge, cost scales ~continuously with probability — the regime where geometry corrections can bite hardest, UNLIKE both previous rows. Must reverse-engineer exact zeta/hg from printed |S| and prob.
2. Her model: S_rot size n|S_plain|, hit prob 1-(1-p)^n full n rotations NO cap, MITM variants square-root vs estimator. Files PrimalHybrid/lwe_rot_primal.py, sparse_estimates.py, sparse_estimates.txt, sparse_gap.txt.
3. Then: venue/press strategy doc (academic: ePrint note user owns decision, workshops CHES/PKC rump, crypto mailing lists; press realistic assessment), repo polish.
4. User asked about creating repo — outward-facing, confirm public vs private before pushing. DO NOT push without explicit confirmation of visibility. Mission says do not submit or revise ePrint — venue list only, no submission.


## PHASE 3 PROGRESS
- User decisions: repo PUBLIC now (pushed branch rotation-ii/end-to-end-cost to github.com/nikolas-sapa/rotation-geometry, commits up to cd91524), full autonomy on venues. Venue strategy written `rotation2/reports/venue_strategy.md` (ePrint package prep, author engagement first, lattice-estimator community issue, rump talks, press realistic assessment).
- Ogilvie submodule initialized: lattice_estimator pinned exactly at 6019056011d10d7e9c30a0d5da2d2f729fbc2eec confirming lineage.
- Ogilvie row logn13 logq55 h31 sigma3.2 reproduced EXACTLY in Docker (fast, ~30-60s per mode): ring_no_mitm rop130.6583941050832 beta195 eta2 zeta6744 d2790 prob_log2 -40.458341687844204 reps6956969625788 |S|1.1290452354897027e19; ring_estimator_mitm 117.479790415457 zeta6941; ring_square_root_mitm 113.04088693804012 zeta7027. hg reverse-engineered = 4 exactly (|S|/n/binom match).
- Anti-saturated regime: prob tiny so cost scales ~continuously with union probability, no integer-repeat absorption. Direct MC impossible (events ~2^-40). Using EXACT pair-law second-order analysis instead: `rotation2/code/ogilvie_exact_pairs.py` running in background shell e93fed, output `rotation2/data/ogilvie_exact_pairs.json`. Computes S1=np, exact S2 over all rotation pairs via autocorrelation overlaps + exact pair_hit_prob, compares vs independence expansion, union ratio and cost shift in bits.
- Key science question being answered: does positive correlation of overlapping rotations inflate S2 enough to reduce union materially in the small-p regime.
- NEXT: read ogilvie_exact_pairs results, write phase 3 report (ogilvie_row_report.md), update verdict.md/README/manifest, commit+push, final summary. Also mention third-order caveat: 2nd-order lower bound, higher orders estimated small in small-p regime but state honestly.
