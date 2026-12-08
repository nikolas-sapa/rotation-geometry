import argparse
import itertools
import json
import math
import time
from pathlib import Path

import numpy as np


def logsumexp(vals):
    vals = list(vals)
    if not vals:
        return -math.inf
    m = max(vals)
    return m + math.log(sum(math.exp(v - m) for v in vals))


def log_hyper_prob(N, zeta, h, x):
    if x < max(0, zeta - (N - h)) or x > min(zeta, h):
        return -math.inf
    return (math.lgamma(zeta + 1) - math.lgamma(x + 1) - math.lgamma(zeta - x + 1)
            + math.lgamma(N - zeta + 1) - math.lgamma(h - x + 1) - math.lgamma(N - zeta - h + x + 1)
            - (math.lgamma(N + 1) - math.lgamma(h + 1) - math.lgamma(N - h + 1)))


def hyper_tail(N, zeta, h, hg):
    lo = max(0, zeta - (N - h))
    hi = min(hg, min(zeta, h))
    if hi < lo:
        return 0.0
    return math.exp(logsumexp(log_hyper_prob(N, zeta, h, x) for x in range(lo, hi + 1)))


def pair_hit_prob(N, zeta, h, hg, overlap):
    denom_log = math.lgamma(N + 1) - math.lgamma(h + 1) - math.lgamma(N - h + 1)
    z1 = zeta - overlap
    outsize = N - 2 * zeta + overlap
    terms = []
    for u in range(overlap + 1):
        for a in range(z1 + 1):
            if u + a > hg:
                continue
            maxb = min(z1, hg - u)
            for b in range(maxb + 1):
                c = h - u - a - b
                if c < 0 or c > outsize:
                    continue
                lt = (math.lgamma(overlap + 1) - math.lgamma(u + 1) - math.lgamma(overlap - u + 1)
                      + math.lgamma(z1 + 1) - math.lgamma(a + 1) - math.lgamma(z1 - a + 1)
                      + math.lgamma(z1 + 1) - math.lgamma(b + 1) - math.lgamma(z1 - b + 1)
                      + math.lgamma(outsize + 1) - math.lgamma(c + 1) - math.lgamma(outsize - c + 1)
                      - denom_log)
                terms.append(lt)
    return math.exp(logsumexp(terms))


def rotl_mask(x, j, n):
    j %= n
    if j == 0:
        return x
    mask = (1 << n) - 1
    return ((x << j) | (x >> (n - j))) & mask


def masks_from_positions(positions, n, k):
    masks = [0] * k
    for p in positions:
        masks[p // n] |= 1 << (p % n)
    return masks


def random_guess_masks(rng, n, k, zeta):
    pos = rng.choice(n * k, size=zeta, replace=False)
    return masks_from_positions(pos.tolist(), n, k)


def contiguous_masks(n, k, zeta):
    pos = []
    per = min(n, math.ceil(zeta / k))
    for r in range(k):
        take = min(per, zeta - len(pos))
        if take <= 0:
            break
        pos.extend(r * n + i for i in range(take))
    while len(pos) < zeta:
        pos.append((len(pos) * 997) % (n * k))
    return masks_from_positions(pos[:zeta], n, k)


def overlap_profile(gmasks, n):
    k = len(gmasks)
    out = []
    for d in range(n):
        r = 0
        for row in range(k):
            r += (gmasks[row] & rotl_mask(gmasks[row], d, n)).bit_count()
        out.append(r)
    return out


def secret_iter_bitmasks(N, h):
    for comb in itertools.combinations(range(N), h):
        x = 0
        for p in comb:
            x |= 1 << p
        yield x


def exact_guess(n, k, h, zeta, hg, gmasks):
    N = n * k
    total = math.comb(N, h)
    hits = 0
    min_count_sum = 0
    rotated = [[rotl_mask(g, j, n) for j in range(n)] for g in gmasks]
    checked = 0
    for x in secret_iter_bitmasks(N, h):
        sm = masks_from_positions([i for i in range(N) if (x >> i) & 1], n, k)
        mn = min(sum((rotated[row][j] & sm[row]).bit_count() for row in range(k)) for j in range(n))
        min_count_sum += mn
        hits += mn <= hg
        checked += 1
    p = hyper_tail(N, zeta, h, hg)
    pany = hits / total
    pindep = 1 - (1 - p) ** n
    return dict(mode='exact', n=n, k=k, N=N, h=h, zeta=zeta, hg=hg, total=total,
                hits=hits, p_single=p, p_any=pany, p_indep=pindep,
                amplification=pany / p if p else None,
                indep_amplification=pindep / p if p else None,
                bit_correction=(math.log2(pindep / pany) if pany and pindep else None),
                mean_min_count=min_count_sum / total)


def mc_guess(n, k, h, zeta, hg, trials, gmasks, seed=1, hg_list=None):
    rng = np.random.default_rng(seed)
    N = n * k
    rotated = [[rotl_mask(g, j, n) for j in range(n)] for g in gmasks]
    hits = 0
    mins = []
    hg_values = sorted(set(hg_list or [hg]))
    hits_by_hg = {x: 0 for x in hg_values}
    t0 = time.time()
    for _ in range(trials):
        pos = rng.choice(N, size=h, replace=False)
        sm = masks_from_positions(pos.tolist(), n, k)
        mn = min(sum((rotated[row][j] & sm[row]).bit_count() for row in range(k)) for j in range(n))
        mins.append(mn)
        hits += mn <= hg
        for x in hg_values:
            hits_by_hg[x] += mn <= x
    p = hyper_tail(N, zeta, h, hg)
    pany = hits / trials
    se = math.sqrt(pany * (1 - pany) / trials)
    pindep = 1 - (1 - p) ** n
    threshold_results = {}
    for x in hg_values:
        px = hyper_tail(N, zeta, h, x)
        pax = hits_by_hg[x] / trials
        pix = 1 - (1 - px) ** n
        threshold_results[str(x)] = dict(hits=hits_by_hg[x], p_any=pax,
            se=math.sqrt(pax * (1 - pax) / trials), p_indep=pix, p_single=px,
            amplification=pax / px if px else None,
            indep_amplification=pix / px if px else None,
            bit_correction=math.log2(pix / pax) if pax and pix else None)
    return dict(mode='monte-carlo', n=n, k=k, N=N, h=h, zeta=zeta, hg=hg, trials=trials,
                hits=hits, p_single=p, p_any=pany, se=se, p_indep=pindep,
                amplification=pany / p if p else None,
                indep_amplification=pindep / p if p else None,
                bit_correction=(math.log2(pindep / pany) if pany and pindep else None),
                mean_min_count=float(np.mean(mins)), seconds=time.time() - t0,
                threshold_results=threshold_results)


def pair_analysis(N, zeta, h, hg, overlaps):
    p = hyper_tail(N, zeta, h, hg)
    rows = []
    for d, r in overlaps:
        pp = pair_hit_prob(N, zeta, h, hg, r)
        rows.append(dict(separation=d, overlap=r, joint=pp, independence=p * p,
                         ratio=(pp / (p * p) if p else None),
                         conditional=(pp / p if p else None)))
    return dict(p_single=p, pairs=rows)


def mult_matrix_negacyclic(a, n, q):
    A = np.zeros((n, n), dtype=np.int64)
    av = list(map(int, a))
    for ell in range(n):
        shifted = [0] * n
        for i, x in enumerate(av):
            tgt = i + ell
            sign = 1
            if tgt >= n:
                tgt -= n
                sign = -1
            shifted[tgt] = (shifted[tgt] + sign * x) % q
        for t in range(n):
            A[t, ell] = shifted[t]
    return A


def integer_matrix_from_array(A):
    from fpylll import IntegerMatrix
    B = IntegerMatrix(A.shape[0], A.shape[1])
    for i in range(A.shape[0]):
        for j in range(A.shape[1]):
            B[i, j] = int(A[i, j])
    return B


def array_from_integer_matrix(B):
    return np.array([[B[i, j] for j in range(B.ncols)] for i in range(B.nrows)], dtype=float)


def gram_schmidt_rows(B):
    X = B.astype(float).copy()
    Q = np.zeros_like(X)
    Rdiag = np.zeros(X.shape[0])
    for i in range(X.shape[0]):
        v = X[i].copy()
        for j in range(i):
            den = Rdiag[j]
            if den != 0:
                v -= np.dot(X[i], Q[j]) / den * Q[j]
        Rdiag[i] = np.dot(v, v)
        Q[i] = v
    return Q, Rdiag


def nega_rotate_vec(v, j, n, blocks):
    out = np.zeros_like(v)
    for b in range(blocks):
        seg = v[b * n:(b + 1) * n]
        r = np.zeros(n)
        for src in range(n):
            tgt = src + j
            sign = 1.0
            if tgt >= n:
                tgt -= n
                sign = -1.0
            r[tgt] += sign * seg[src]
        out[b * n:(b + 1) * n] = r
    return out


def decode_experiment(n=16, q=3329, sigma=3.2, beta=10, trials=40, seed=1, bkz=False):
    from fpylll import LLL, BKZ
    rng = np.random.default_rng(seed)
    d = 2 * n
    rows = []
    t0 = time.time()
    for trial in range(trials):
        a = rng.integers(0, q, size=n)
        A = mult_matrix_negacyclic(a, n, q)
        Bmat = np.zeros((d, d), dtype=np.int64)
        Bmat[:n, :n] = q * np.eye(n, dtype=np.int64)
        Bmat[n:, :n] = A.T
        Bmat[n:, n:] = np.eye(n, dtype=np.int64)
        B = integer_matrix_from_array(Bmat)
        if bkz:
            B = BKZ.reduction(B, BKZ.Param(block_size=min(beta, d)))
        else:
            B = LLL.reduction(B)
        Bf = array_from_integer_matrix(B)
        Q, Rd = gram_schmidt_rows(Bf)
        use_beta = min(beta, d)
        Pbasis = Q[d - use_beta:d] / np.sqrt(Rd[d - use_beta:d, None])
        P = Pbasis.T @ Pbasis
        trP2 = float(np.trace(P @ P))
        s = np.round(rng.normal(0, sigma, size=n)).astype(float)
        e = np.round(rng.normal(0, sigma, size=n)).astype(float)
        v = np.concatenate([e, s])
        denom = float(v @ v)
        xs = []
        for j in range(n):
            vj = nega_rotate_vec(v, j, n, 2)
            xs.append(float(vj @ P @ vj) / denom)
        x0 = xs[0]
        cors = []
        for jsep in range(1, n):
            idx = [(jsep + t) % n for t in range(n)]
            cors.append(float(np.corrcoef(xs, [xs[ii] for ii in idx])[0, 1]))
        # projection-overlap correlation predicted for isotropic Gaussian displacement
        # rho_j = tr(P R_j P R_j^T)/tr(P^2), computed by applying rotation to coordinates.
        rho_geom = []
        for jsep in range(1, n):
            R = np.zeros((d, d))
            for c in range(d):
                R[:, c] = nega_rotate_vec(np.eye(d)[:, c], jsep, n, 2)
            Pj = R @ P @ R.T
            rho_geom.append(float(np.trace(P @ Pj) / trP2))
        rows.append(dict(trial=trial, x0=x0, minx=min(xs), xs=xs, cors=cors, rho_geom=rho_geom))
    allxs = np.array([r['xs'] for r in rows])
    marg = sorted(allxs.ravel().tolist())
    thresholds = [marg[int(q * (len(marg) - 1))] for q in [0.01, 0.05, 0.1, 0.2, 0.5]]
    joint_rows = []
    for t in thresholds:
        emp_marg = float(np.mean(allxs <= t))
        emp_any = float(np.mean(np.min(allxs, axis=1) <= t))
        pindep = 1 - (1 - emp_marg) ** n
        joint_rows.append(dict(threshold=t, marginal=emp_marg, any=emp_any,
                               independence=pindep, bit_correction=math.log2(pindep / emp_any) if emp_any else None,
                               amplification=(emp_any / emp_marg if emp_marg else None),
                               indep_amplification=(pindep / emp_marg if emp_marg else None)))
    mean_cors = np.mean(np.array([r['cors'] for r in rows]), axis=0).tolist()
    mean_rho_geom = np.mean(np.array([r['rho_geom'] for r in rows]), axis=0).tolist()
    return dict(mode='decode-projection', n=n, q=q, sigma=sigma, beta=beta, trials=trials,
                seconds=time.time() - t0, thresholds=joint_rows,
                mean_separation_correlations=mean_cors,
                mean_projection_trace_correlations=mean_rho_geom,
                mean_x=float(np.mean(allxs)), beta_fraction_expected=beta / (2 * n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='data/rotation_results.json')
    args = ap.parse_args()
    out = {}
    rng = np.random.default_rng(7)

    # Exact small cases: validate simulator and quantify clustering without sampling error.
    exact_cases = []
    for n, k, h, zeta, hg in [(16, 1, 4, 6, 1), (16, 1, 4, 6, 0), (20, 1, 5, 8, 1), (24, 1, 6, 8, 1)]:
        gm = random_guess_masks(rng, n, k, zeta)
        res = exact_guess(n, k, h, zeta, hg, gm)
        res['overlap_profile'] = overlap_profile(gm, n)
        exact_cases.append(res)
    out['exact_guess_small'] = exact_cases

    # Monte Carlo cases closer to attack geometry.
    mc_cases = []
    for n, k, h, zeta, hg, trials in [
        (64, 1, 8, 16, 1, 20000),
        (64, 1, 8, 16, 2, 20000),
        (256, 2, 32, 64, 2, 3000),
        (256, 2, 32, 64, 4, 3000),
        (1024, 2, 64, 256, 4, 500),
    ]:
        gm = random_guess_masks(rng, n, k, zeta)
        res = mc_guess(n, k, h, zeta, hg, trials, gm, seed=11)
        prof = overlap_profile(gm, n)
        res['overlap_mean_abs'] = float(np.mean(prof[1:]))
        res['overlap_max_abs'] = int(max(prof[1:]))
        separations = sorted(set([1, 2, 4, 8, n // 4, n // 2]))
        res['pair_analysis'] = pair_analysis(n * k, zeta, h, hg, [(d, prof[d]) for d in separations])
        mc_cases.append(res)
    out['mc_guess'] = mc_cases

    # Decode projection tests on real reduced q-ary lattices.
    out['decode'] = []
    for n, beta, trials, bkz in [(16, 8, 30, False), (16, 8, 30, True), (24, 10, 16, False)]:
        out['decode'].append(decode_experiment(n=n, beta=beta, trials=trials, bkz=bkz))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(json.dumps({x: 'done' for x in out}, indent=2))


if __name__ == '__main__':
    main()
