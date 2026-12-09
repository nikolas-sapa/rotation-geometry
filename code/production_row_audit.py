import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from design_weighted_autocorrelation import fast_mc_hit_counts, single_prob
from rotation_experiments import contiguous_masks

ROWS = [
    {
        'row': 'binomial-n256-kdim2-q3329-w11',
        'source': 'enhanced_hybrid_attack/results/enhanced_attack_results/Bin_2_256_12_w11.txt',
        'n': 256, 'kdim': 2, 'h': 11, 'zeta': 409, 'hg': 2,
        'prob_babai': 0.620, 'published_prob': 0.002,
    },
    {
        'row': 'binomial-n256-kdim2-q179067461-w17',
        'source': 'enhanced_hybrid_attack/results/enhanced_attack_results/Bin_2_256_28_w17.txt',
        'n': 256, 'kdim': 2, 'h': 17, 'zeta': 288, 'hg': 2,
        'prob_babai': 0.740, 'published_prob': 0.026,
    },
    {
        'row': 'ternary-n1024-kdim1-q41223389-w9',
        'source': 'enhanced_hybrid_attack/results/enhanced_attack_results/Ter_1024_26_w9.txt',
        'n': 1024, 'kdim': 1, 'h': 9, 'zeta': 809, 'hg': 2,
        'prob_babai': 0.850, 'published_prob': 0.272,
    },
    {
        'row': 'ternary-n1024-kdim1-q274887787-w9',
        'source': 'enhanced_hybrid_attack/results/enhanced_attack_results/Ter_1024_29_w9.txt',
        'n': 1024, 'kdim': 1, 'h': 9, 'zeta': 789, 'hg': 2,
        'prob_babai': 0.830, 'published_prob': 0.413,
    },
]


def split_positions(positions, n, kdim):
    pos = np.asarray(positions, dtype=np.int64)
    return [sorted((pos[(pos // n) == row] % n).tolist()) for row in range(kdim)]


def random_row_positions(rng, n, kdim, zeta):
    return split_positions(rng.choice(n * kdim, size=zeta, replace=False), n, kdim)


def mask_positions(mask):
    out = []
    while mask:
        bit = mask & -mask
        out.append(bit.bit_length() - 1)
        mask ^= bit
    return out


def contiguous_row_positions(n, kdim, zeta):
    masks = contiguous_masks(n, kdim, zeta)
    return [mask_positions(mask) for mask in masks]


def evaluate(row, positions, trials, seed):
    n = row['n']; kdim = row['kdim']; h = row['h']; zeta = row['zeta']; hg = row['hg']
    N = n * kdim
    mins, seconds = fast_mc_hit_counts(n, kdim, h, trials, positions, seed=seed)
    hits = int(np.sum(mins <= hg))
    pany = hits / trials
    p = single_prob(N, zeta, h, hg)
    pindep = 1 - (1 - p) ** n
    return {
        'trials': trials,
        'seconds': seconds,
        'positions': positions,
        'hits': hits,
        'p_any': pany,
        'se': math.sqrt(pany * (1 - pany) / trials),
        'mean_min_count': float(mins.mean()),
        'p_single': p,
        'p_independence_full_rotations': pindep,
        'bit_correction_vs_independence': math.log2(pindep / pany) if pany and pindep else None,
        'union_upper_bound': min(1, n * p),
        'upper_headroom_bits': math.log2(min(1, n * p) / pany) if pany else None,
    }


def audit_row(row, trials):
    rng = np.random.default_rng(20261209)
    random_positions = random_row_positions(rng, row['n'], row['kdim'], row['zeta'])
    contiguous_positions = contiguous_row_positions(row['n'], row['kdim'], row['zeta'])
    return {
        **row,
        'N': row['n'] * row['kdim'],
        'rotation_count': row['n'],
        'rotation_model': 'all n consecutive rotation offsets, synchronously rotated inside each module block; sign flips do not affect hit counts',
        'implementation_basis': 'enhanced_attack.py loops for rotind in range(n); this audits implementation rotation geometry rather than the estimator-hidden cost bound',
        'designs': {
            'fixed-random': evaluate(row, random_positions, trials, seed=101),
            'contiguous-per-block': evaluate(row, contiguous_positions, trials, seed=103),
        },
    }


def main():
    t0 = time.time()
    rows = []
    for row in ROWS:
        trials = 50000
        result = audit_row(row, trials)
        rows.append(result)
        random_eval = result['designs']['fixed-random']
        print(row['row'], 'random', random_eval['p_any'], 'indep', random_eval['p_independence_full_rotations'], flush=True)
    out = {
        'generated': '2026-12-09',
        'purpose': 'production-row audit of rotational independence using the rotation behavior of the enhanced hybrid attack implementation',
        'model_notes': [
            'The implementation picks uniformly random columns across the unstructured dimension N=n*kdim using pick_columns.',
            'The implementation evaluates all n rotation offsets in enhanced_attack.py. This artifact therefore uses all n rotations rather than inferring the estimator-hidden cost bound.',
            'Ring rotations are synchronous inside every module block. Sign flips in the negacyclic ring do not affect support hit counts.',
            'The fixed-random design is one reproducible uniformly random coordinate set. The contiguous-per-block design is a stress case, not the implementation behavior.',
            'Published row probabilities are retained as context but are not directly compared because the upstream estimator does not expose its effective rotation bound or full marginal-cost model.',
        ],
        'rows': rows,
        'seconds': time.time() - t0,
    }
    Path('data/production_row_audit.json').write_text(json.dumps(out, indent=2))
    print('written data/production_row_audit.json')


if __name__ == '__main__':
    main()
