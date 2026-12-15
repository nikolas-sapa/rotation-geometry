# Baseline reproduction report: `Ter_1024_26_w9`

## Result

Exact fixed-cost reproduction: **passed**.

Using the vendored estimator inside `enhanced_hybrid_attack` at pinned commit `d60cac04dea5a397b8489cce7171f3fe38b277d8`, inside the pinned `sagemath/sagemath` x86_64 Docker image, the fixed published attack parameters produced:

| field | reproduced value |
|---|---:|
| rop | 2^50.695461851137914 |
| red | 2^49.69640587291248 |
| svp integer post-repeat | 911045989416960, 2^49.694517211241966 |
| beta | 54 |
| eta | 2 |
| zeta | 809 |
| search space `|S|` | 1,307,344 |
| guessed nonzero count `h'` | 2 |
| Babai probability | 0.85 |
| lattice dimension `d` | 428 |
| probability | 0.27198059209183156 |
| repetitions | 15 |

This matches the upstream result file `results/enhanced_attack_results/Ter_1024_26_w9.txt`, whose printed rounded values are rop 2^50.7, red 2^49.7, svp 2^49.7, beta 54, eta 2, zeta 809, `|S|` 2^20.3, h' 2, prob_babai 0.850, d 428, prob 0.272, repetitions 15.

## Exact reproduction command context

The fixed-cost call was:

`LWE.primal_hybrid.cost(54, params, 809, babai=True, mitm=False, m=212+1024, hw=2, deg_ring=1024, structure_leverage=True)`

with

`params = LWEParameters(n=1024, q=41223389, Xs=SparseTernary(4,5), Xe=DiscreteGaussian(3.19), m=1024)`.

This reproduces the fixed row, not the expensive outer optimization that originally discovered beta, zeta, d, and h'. That distinction is explicit and material.

## Environment and integrity

- Sage image: `sagemath/sagemath:latest`, x86_64 emulation on macOS arm64.
- Image digest: `sha256:310dfe23fc786f3a5a06a7b0387c60201ec79b32c0db941b7624505ee5edb565`.
- Local image size: 4.76 GB.
- Purpose: exact upstream estimator validation only. It is redownloadable and contains no unique evidence.
- Docker log: `rotation2/logs/sage-fixed-cost-precise.log`.
- Docker retirement: explicit Docker cleanup after audit approval; no implicit deletion.

## Effective rotation count inference

The exact hypergeometric single-rotation hit probability is

`p_S = 0.0004039448821218109`.

The reproduced total probability divided by Babai probability is

`0.27198059209183156 / 0.85 = 0.3199771671668607`.

Solving `1-(1-p_S)^R = 0.3199771671668607` gives

`R = 954.4644` rotations.

Thus the implementation estimator is consistent with an effective integer rotation count near **954 or 955**, not the full ring degree 1024. This is the direct consequence of the cost-balancing cap in the upstream estimator.

## Transparent replica boundary

The end-to-end replica does not reimplement lattice reduction, GSO simulation, Babai success probability, or beta/zeta/d optimization. Those quantities are frozen at the exact reproduced row. It recomputes only the parts coordinate geometry can affect:

- rotation union probability under a fixed coordinate set;
- integer repetitions for target success 0.99;
- marginal cost as rotation count varies;
- total frozen-parameter and rotation-count-reoptimized cost.

This is sufficient for testing whether the geometric correction survives cost accounting, but it is not a claim that the entire lattice-estimator has been independently rewritten.
