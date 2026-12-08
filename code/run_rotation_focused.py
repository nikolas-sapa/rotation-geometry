import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from rotation_experiments import (decode_experiment, exact_guess, mc_guess,
                                  overlap_profile, pair_analysis, random_guess_masks)

out = {}
rng = np.random.default_rng(19)

# Exact unsaturated cases. These are ground truth, not sampling estimates.
exact = []
for n, h, zeta, hg in [(24, 8, 8, 0), (20, 7, 5, 0), (16, 6, 4, 0)]:
    gm = random_guess_masks(rng, n, 1, zeta)
    r = exact_guess(n, 1, h, zeta, hg, gm)
    r['overlap_profile'] = overlap_profile(gm, n)
    r['pair_analysis'] = pair_analysis(n, zeta, h, hg, [(d, r['overlap_profile'][d]) for d in [1, 2, 3, n // 2]])
    exact.append(r)
    print('exact done', n, h, zeta, hg, flush=True)
out['exact_guess_unsaturated'] = exact

# Attack-scale Monte Carlo. All thresholds are collected from the same min-count samples.
mc = []
for n, k, h, zeta, hg_list, trials in [
    (256, 1, 16, 64, [0, 1], 20000),
    (1024, 2, 64, 256, [0, 1, 2], 5000),
    (1024, 1, 64, 256, [4, 5, 6], 5000),
]:
    gm = random_guess_masks(rng, n, k, zeta)
    r = mc_guess(n, k, h, zeta, hg_list[0], trials, gm, seed=23, hg_list=hg_list)
    prof = overlap_profile(gm, n)
    r['overlap_mean_abs'] = float(np.mean(prof[1:]))
    r['overlap_max_abs'] = int(max(prof[1:]))
    r['pair_analysis_by_hg'] = {}
    for hg in hg_list:
        r['pair_analysis_by_hg'][str(hg)] = pair_analysis(n * k, zeta, h, hg, [(d, prof[d]) for d in sorted(set([1, 2, 4, 8, n // 4, n // 2]))])
    mc.append(r)
    print('mc done', n, k, h, zeta, flush=True)
out['mc_guess_unsaturated'] = mc

# Correct normalized decode-projection measurements.
out['decode'] = []
for n, beta, trials in [(16, 8, 80), (24, 10, 40)]:
    r = decode_experiment(n=n, beta=beta, trials=trials, bkz=False)
    out['decode'].append(r)
    print('decode done', n, flush=True)

Path('data/rotation_results_v2.json').write_text(json.dumps(out, indent=2))
print('written data/rotation_results_v2.json')
