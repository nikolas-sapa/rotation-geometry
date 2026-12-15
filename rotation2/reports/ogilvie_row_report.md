# Phase 3 report: Ogilvie-lineage row and the first-order regime

## Verdict for this row

**Negative, and mathematically stronger than before: in the anti-saturated regime the independence approximation is not merely close for random geometry, it is exact to within one part in 10^13.** The mechanism is now explained, not just observed.

## Row and reproduction

Ogilvie SHIP row (`logn=13, logq=55, h=31, sigma=3.2`, n=8192), her estimator lineage at pinned submodule commit `6019056011d10d7e9c30a0d5da2d2f729fbc2eec` — the exact commit her paper cites. Reproduced in Docker with her own code:

| attack | reproduced rop | her published print | zeta | repetitions |
|---|---:|---:|---:|---:|
| ring_no_mitm | 2^130.6583941 | ≈2^130.7 | 6744 | 6.96e12 |
| ring_estimator_mitm | 2^117.4797904 | ≈2^117.5 | 6941 | 4.09e8 |
| ring_square_root_mitm | 2^113.0408869 | ≈2^113.0 | 7027 | 1.79e9 |

Hit event for ring_no_mitm reverse-engineered exactly: at most hg=4 of 31 nonzeros inside 6744 dropped coordinates (`|S|/n = binom(6744,4)·2^4` matches exactly).

## Why this row is the decisive test

Her model uses all n rotations with no cap, and her success probability is tiny (2^-40.5). Repetitions scale continuously as 1/probability: any fractional change in the union probability propagates one-for-one into cost, with no integer-repeat threshold to absorb it. If geometry were ever going to move a real row, it would move this kind of row.

Direct Monte Carlo is impossible here (events of order 2^-40). Instead the audit uses exact arithmetic: the union expansion's first two orders.

## Exact second-order analysis

For rotation unions: `union = S1 - S2 + S3 - ...` where `S1 = n·p` is geometry-independent and `S2` is the sum of exact pair-intersection probabilities over all rotation pairs, computable exactly from the cyclic autocorrelation profile of the dropped set using the positive-threshold pair law.

| design | S2/S2_indep | union (2nd order) | union independence | cost shift |
|---|---:|---:|---:|---:|
| random-0 | 0.9936 | 4.831589444432575e-13 | 4.831589444432566e-13 | -0.0 bits |
| random-1 | 0.9616 | 4.831589444432612e-13 | same | -0.0 bits |
| random-2 | 0.9852 | 4.831589444432584e-13 | same | -0.0 bits |
| contiguous | 2.3e14 | negative (vacuous bound) | same | breakdown |

Three findings:

1. **First-order domination.** In this regime `np ≈ 5e-13` is so small that pair terms, even when they deviate from independence by several percent, contribute nothing at the 13th significant digit. The union equals `np` and `np` is exact and geometry-independent. The independence model is exact here, not approximate.
2. **Random pair correlations deviate downward.** Random dropped sets actually have slightly *smaller* pair-intersection probabilities than independence assumes (S2 ratios 0.96-0.99), consistent with the phase-1/2 Monte Carlo signs scattering in both directions.
3. **Contiguous breaks the expansion itself.** For structured layouts the pair term is 10^14 times larger than independence assumes, the second-order Bonferroni bound goes negative (vacuous), and the union collapses away from first order entirely. This is the mathematical mechanism of the 5-8 bit losses measured on the other rows: structure inflates higher-order terms until they dominate.

## The unified picture across all three rows

| regime | row | mechanism | result for random geometry |
|---|---|---|---|
| saturated union (p·n ~ large, union near 1) | Ter_1024 benchmark | integer-repeat threshold absorbs small deviations | 0.0 bits |
| near-threshold pure union | c25_param_15 FHE | 0.007 margin above cost-doubling; even here random matches | 0.0 bits frozen and reoptimized |
| anti-saturated (np tiny, cost continuous in prob) | Ogilvie SHIP | first-order domination makes independence exact | 0.0 bits to 13 digits |

Rotation-amplified hybrid cost models live in one of these three regimes. In all of them, random dropped-column geometry is operationally exact or absorbed. The independence assumption fails mathematically everywhere and bites nowhere in random implementations. The boundary is precisely structured/periodic coordinate layouts, where higher-order correlations dominate and cost rises 5-8 bits end-to-end, growing with ring degree.

## Limitations

- Third- and higher-order terms are not individually computed; in the small-p regime they are bounded by the same domination argument (each order is smaller by factors of np), while for contiguous geometry the vacuous second order already demonstrates breakdown. Stated honestly either way.
- The Ogilvie rows' contiguous union is not numerically measured here (rare-event MC impossible); the contiguous boundary magnitude for this row is inferred from mechanism plus the two measured rows, not direct measurement.
- MITM variants share the same rotation-hit events; their probability factors (MITM/Babai) are geometry-independent, so the conclusion transfers directly.

## Artifacts

- `rotation2/code/ogilvie_exact_pairs.py`, `rotation2/data/ogilvie_exact_pairs.json`
- `rotation2/logs/ogilvie-row13.log` (exact Docker reproduction of all three attack variants)
