import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from rotation_experiments import (array_from_integer_matrix, gram_schmidt_rows,
                                  integer_matrix_from_array, mult_matrix_negacyclic,
                                  nega_rotate_vec)


def rotation_matrix(n, blocks, j):
    d = n * blocks
    R = np.zeros((d, d))
    for c in range(d):
        R[:, c] = nega_rotate_vec(np.eye(d)[:, c], j, n, blocks)
    return R


def one_lattice(n, q, beta, seed, reduction='LLL'):
    from fpylll import LLL, BKZ
    rng = np.random.default_rng(seed)
    d = 2 * n
    a = rng.integers(0, q, size=n)
    A = mult_matrix_negacyclic(a, n, q)
    Bmat = np.zeros((d, d), dtype=np.int64)
    Bmat[:n, :n] = q * np.eye(n, dtype=np.int64)
    Bmat[n:, :n] = A.T
    Bmat[n:, n:] = np.eye(n, dtype=np.int64)
    B = LLL.reduction(integer_matrix_from_array(Bmat))
    if reduction == 'BKZ':
        B = BKZ.reduction(B, BKZ.Param(block_size=beta))
    Bf = array_from_integer_matrix(B)
    Q, Rd = gram_schmidt_rows(Bf)
    Pbasis = Q[d - beta:d] / np.sqrt(Rd[d - beta:d, None])
    P = Pbasis.T @ Pbasis
    return P


def sample_directions(rng, kind, count, d):
    if kind == 'gaussian-sphere':
        G = rng.normal(size=(count, d))
    elif kind == 'rounded-gaussian':
        G = np.round(rng.normal(0, 3.2, size=(count, d)))
    elif kind == 'cbd2':
        G = (rng.integers(0, 2, size=(count, d, 2)).sum(axis=2)
             - rng.integers(0, 2, size=(count, d, 2)).sum(axis=2)).astype(float)
    else:
        raise ValueError(kind)
    norms = np.sqrt(np.einsum('ij,ij->i', G, G))
    if np.any(norms == 0):
        raise ValueError('zero sampled displacement')
    return G / norms[:, None]


def conditional_decode(n=24, q=3329, beta=10, lattices=5, directions=1000, seed=3,
                       distribution='gaussian-sphere', reduction='LLL'):
    rng = np.random.default_rng(seed)
    d = 2 * n
    out = []
    t0 = time.time()
    Rs = {j: rotation_matrix(n, 2, j) for j in range(1, n)}
    for li in range(lattices):
        P = one_lattice(n, q, beta, seed + 1000 + li, reduction=reduction)
        G = sample_directions(rng, distribution, directions, d)
        # Quadratic forms for every rotation on the unit sphere.
        X = np.zeros((directions, n))
        for j in range(n):
            if j == 0:
                X[:, 0] = np.einsum('ij,jk,ik->i', G, P, G)
            else:
                R = Rs[j]
                Pj = R.T @ P @ R
                X[:, j] = np.einsum('ij,jk,ik->i', G, Pj, G)
        pooled = np.sort(X.ravel())
        rows = []
        for qtile in [0.01, 0.05, 0.1, 0.2, 0.5]:
            t = pooled[int(qtile * (len(pooled) - 1))]
            marg = float(np.mean(X <= t))
            anyp = float(np.mean(np.min(X, axis=1) <= t))
            pindep = 1 - (1 - marg) ** n
            rows.append(dict(quantile=qtile, threshold=float(t), marginal=marg, any=anyp,
                             independence=pindep,
                             bit_correction=(np.log2(pindep / anyp) if anyp else None),
                             amplification=anyp / marg,
                             indep_amplification=pindep / marg))
        C = np.corrcoef(X, rowvar=False)
        empirical_profile = [float(np.mean([C[j, (j + sep) % n] for j in range(n)])) for sep in range(1, n)]
        trP2 = float(np.trace(P @ P))
        geom_profile = []
        for sep in range(1, n):
            R = Rs[sep]
            Pj = R.T @ P @ R
            geom_profile.append(float(np.trace(P @ Pj) / trP2))
        out.append(dict(lattice=li, thresholds=rows, empirical_correlation_profile=empirical_profile,
                        geometric_trace_profile=geom_profile,
                        mean_x=float(np.mean(X)), beta_fraction=beta / d))
        print('lattice done', n, li, flush=True)
    agg = dict(n=n, q=q, beta=beta, lattices=lattices, directions=directions,
               distribution=distribution, reduction=reduction,
               seconds=time.time() - t0, per_lattice=out)
    agg['mean_thresholds'] = []
    for qi in range(5):
        vals = [z['thresholds'][qi] for z in out]
        agg['mean_thresholds'].append({
            'quantile': vals[0]['quantile'],
            'marginal': float(np.mean([v['marginal'] for v in vals])),
            'any': float(np.mean([v['any'] for v in vals])),
            'independence': float(np.mean([v['independence'] for v in vals])),
            'bit_correction': float(np.mean([v['bit_correction'] for v in vals])),
            'amplification': float(np.mean([v['amplification'] for v in vals])),
            'indep_amplification': float(np.mean([v['indep_amplification'] for v in vals])),
        })
    agg['mean_empcorr'] = np.mean(np.array([z['empirical_correlation_profile'] for z in out]), axis=0).tolist()
    agg['mean_geomcorr'] = np.mean(np.array([z['geometric_trace_profile'] for z in out]), axis=0).tolist()
    return agg


def main():
    allout = []
    configs = []
    for distribution in ['gaussian-sphere', 'rounded-gaussian', 'cbd2']:
        for n, beta, lattices, directions in [(16, 8, 6, 1600), (24, 10, 5, 1200), (32, 12, 4, 900)]:
            configs.append((n, beta, lattices, directions, distribution, 'LLL'))
    for distribution in ['gaussian-sphere', 'rounded-gaussian']:
        for n, beta, lattices, directions in [(16, 8, 4, 1200), (24, 10, 3, 800), (32, 12, 4, 900)]:
            configs.append((n, beta, lattices, directions, distribution, 'BKZ'))
    for n, beta, lattices, directions, distribution, reduction in configs:
        print('config', n, beta, distribution, reduction, flush=True)
        allout.append(conditional_decode(n=n, beta=beta, lattices=lattices, directions=directions,
                                         distribution=distribution, reduction=reduction))
    Path('data/decode_conditional_v2.json').write_text(json.dumps(allout, indent=2))
    print('written data/decode_conditional_v2.json')


if __name__ == '__main__':
    main()
