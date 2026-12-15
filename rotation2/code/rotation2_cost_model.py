#!/usr/bin/env python3
"""Rotation-II transparent end-to-end cost model for the Ter_1024_26_w9 row.

This is a faithful arithmetic replica anchored to the published enhanced-hybrid
row, not a full reimplementation of lattice reduction simulation. Lattice-side
quantities are held fixed at the published row values; geometry corrections are
applied only where geometry can mathematically enter: rotational support-hit
probability and integer repetition count.
"""
import argparse
import hashlib
import json
import math
import platform
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "rotation2" / "data" / "ter1024_w9_end_to_end.json"

ROW = {
    "name": "Ter_1024_26_w9",
    "n": 1024,
    "kdim": 1,
    "q": 41223389,
    "h": 9,
    "zeta": 809,
    "hg": 2,
    "beta": 54,
    "d": 428,
    "m": 212,
    "prob_babai_reported": 0.850,
    "published_prob": 0.27198059209183156,
    "published_repetitions": 15,
    "published_rop_log2": 50.695461851137914,
    "published_red_log2": 49.69640587291248,
    "published_svp_log2": 49.694517211241966,
    "source": "enhanced_hybrid_attack/results/enhanced_attack_results/Ter_1024_26_w9.txt",
}
TARGET_SUCCESS = 0.99


def logsumexp(xs):
    xs = list(xs)
    if not xs:
        return -math.inf
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def log_choose(n, k):
    if k < 0 or k > n:
        return -math.inf
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hyper_tail(N, zeta, h, hg):
    den = log_choose(N, h)
    terms = []
    for x in range(0, min(hg, zeta, h) + 1):
        if h - x <= N - zeta:
            terms.append(log_choose(zeta, x) + log_choose(N - zeta, h - x) - den)
    return math.exp(logsumexp(terms))


def pair_hit_prob(N, zeta, h, hg, overlap):
    """Exact probability that two size-zeta sets with given overlap both have <=hg hits."""
    z1 = zeta - overlap
    outside = N - 2 * zeta + overlap
    den = log_choose(N, h)
    terms = []
    for u in range(overlap + 1):
        for a in range(z1 + 1):
            if u + a > hg:
                continue
            for b in range(min(z1, hg - u) + 1):
                c = h - u - a - b
                if 0 <= c <= outside:
                    terms.append(log_choose(overlap, u) + log_choose(z1, a) + log_choose(z1, b) + log_choose(outside, c) - den)
    return math.exp(logsumexp(terms))


def repeat_count(success_probability, target=TARGET_SUCCESS):
    if success_probability >= target:
        return 1
    if success_probability <= 0:
        return math.inf
    return math.ceil(math.log(1 - target) / math.log(1 - success_probability))


def indep_union(p, r):
    return 1.0 - (1.0 - p) ** r


def wilson_interval(x, n, z=1.959963984540054):
    if n == 0:
        return [math.nan, math.nan]
    phat = x / n
    den = 1 + z * z / n
    center = (phat + z * z / (2 * n)) / den
    half = z * math.sqrt((phat * (1 - phat) + z * z / (4 * n)) / n) / den
    return [max(0.0, center - half), min(1.0, center + half)]


def autocorrelation_positions(pos, n):
    x = np.zeros(n, dtype=np.float64)
    x[np.asarray(pos, dtype=np.int64)] = 1.0
    f = np.fft.rfft(x)
    return np.rint(np.fft.irfft(f * np.conj(f), n)).astype(np.int32)


def hit_count_matrix(secrets, positions, n):
    """Return uint8 matrix counts[trial, rot] for cyclic support intersections."""
    pos = np.asarray(positions, dtype=np.int64)
    counts = np.zeros((len(secrets), n), dtype=np.int16)
    for ti, hp in enumerate(secrets):
        if len(hp):
            d = (hp[:, None] - pos[None, :]) % n
            counts[ti] = np.bincount(d.ravel(), minlength=n).astype(np.int16)
    return counts


def paired_geometry_eval(secrets, designs, n, hg, rotation_counts, rng_seed_rot=20261215):
    """Paired evaluation of consecutive and random rotation-prefix/subset geometry."""
    rng = np.random.default_rng(rng_seed_rot)
    rotation_orders = {
        "consecutive-prefix": np.arange(n, dtype=np.int64),
        "implementation-order": np.arange(n, dtype=np.int64),
        "fixed-random-order": rng.permutation(n).astype(np.int64),
    }
    out = {}
    for dname, pos in designs.items():
        counts = hit_count_matrix(secrets, pos, n)
        hit_matrix = counts <= hg
        dout = {}
        for oname, order in rotation_orders.items():
            rres = {}
            for R in rotation_counts:
                chosen = order[:R]
                anyhit = hit_matrix[:, chosen].any(axis=1)
                hits = int(anyhit.sum())
                p = hits / len(anyhit)
                rres[str(R)] = {
                    "hits": hits,
                    "trials": len(anyhit),
                    "p_union": p,
                    "se_binomial": math.sqrt(p * (1 - p) / len(anyhit)),
                    "wilson95": wilson_interval(hits, len(anyhit)),
                }
            dout[oname] = rres
        out[dname] = dout
    return out


def infer_rotation_bound(row):
    p = hyper_tail(row["n"] * row["kdim"], row["zeta"], row["h"], row["hg"])
    target_guess = row["published_prob"] / row["prob_babai_reported"]
    continuous = math.log(1 - target_guess) / math.log(1 - p)
    return p, target_guess, continuous, int(round(continuous))


def cost_scan(row, geometry, rotation_counts):
    """End-to-end integer-repeat cost scan anchored to published cost components.

    At the inferred estimator point R0, published post-repeat red and svp are equal.
    We infer one-iteration BKZ cost C0=2^49.7/15 and marginal per-rotation decoding
    cost C0/R0. Total one-iteration cost is C0*(1+R/R0).
    """
    p_single = hyper_tail(row["n"] * row["kdim"], row["zeta"], row["h"], row["hg"])
    _, _, continuous_R, R0 = infer_rotation_bound(row)
    post_red = 2.0 ** row["published_red_log2"]
    post_svp = 2.0 ** row["published_svp_log2"]
    c0 = post_red / row["published_repetitions"]
    marginal = post_svp / row["published_repetitions"] / R0
    scans = {}
    for geom_name, rdata in geometry.items():
        rows = []
        for R in rotation_counts:
            p_ind = indep_union(p_single, R)
            key = str(R)
            p_geo = rdata[key]["p_union"] if key in rdata else None
            for model, pu in [("independence", p_ind), ("geometry_mc", p_geo)]:
                if pu is None:
                    continue
                total_prob = row["prob_babai_reported"] * pu
                reps = repeat_count(total_prob)
                iter_cost = c0 + marginal * R
                total = reps * iter_cost
                rows.append({
                    "rotation_count": R,
                    "probability_model": model,
                    "p_single": p_single,
                    "p_guess_union": pu,
                    "p_total_single_iteration": total_prob,
                    "integer_repetitions": reps,
                    "iteration_cost_log2": math.log2(iter_cost),
                    "total_cost_log2": math.log2(total),
                    "hit_probability_cost_bits_vs_independence": math.log2(p_ind / pu) if pu > 0 else math.inf,
                })
        scans[geom_name] = rows
    return {
        "p_single": p_single,
        "inferred_continuous_rotation_bound": continuous_R,
        "inferred_integer_rotation_bound_R0": R0,
        "one_iteration_bkz_cost_inferred": c0,
        "marginal_rotation_cost_inferred": marginal,
        "anchor_note": "C0=2^(published_red_log2)/published_repetitions; marginal=2^(published_svp_log2)/published_repetitions/R0. At R0 this reproduces the exact Sage fixed-cost row up to floating-point rounding.",
        "scans": scans,
    }


def exact_small_control():
    """Negative/positive control: exact threshold-zero enumeration on the published toy case."""
    from itertools import combinations
    n, h, zeta, hg = 16, 6, 4, 0
    G = {0, 4, 8, 12}
    secrets = list(combinations(range(n), h))
    hits = 0
    for H in secrets:
        hs = set(H)
        if any(not (hs & {((g + j) % n) for g in G}) for j in range(n)):
            hits += 1
    p = hyper_tail(n, zeta, h, hg)
    return {
        "case": "n16_h6_zeta4_hg0_periodic",
        "exact_hit_probability": hits / len(secrets),
        "expected_from_v101": 0.44055944055944055,
        "independence": indep_union(p, n),
        "pass": abs(hits / len(secrets) - 0.44055944055944055) < 1e-12,
    }


def load_production_positions():
    data = json.loads((ROOT / "data" / "production_row_audit.json").read_text())
    for row in data["rows"]:
        if row["row"] == "ternary-n1024-kdim1-q41223389-w9":
            return {
                "implementation-fixed-random": row["designs"]["fixed-random"]["positions"][0],
                "contiguous-stress": row["designs"]["contiguous-per-block"]["positions"][0],
            }
    raise KeyError("row not found")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=20261215)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    t0 = time.time()
    n, h, zeta = ROW["n"], ROW["h"], ROW["zeta"]
    N = n * ROW["kdim"]
    rotation_counts = [128, 256, 512, 768, 955, 1024]
    rng = np.random.default_rng(args.seed)
    secrets = [np.sort(rng.choice(N, size=h, replace=False)).astype(np.int64) for _ in range(args.trials)]

    designs = load_production_positions()
    drng = np.random.default_rng(20261216)
    for j in range(3):
        designs[f"random-dispersion-{j}"] = sorted(drng.choice(n, size=zeta, replace=False).tolist())

    geometry = paired_geometry_eval(secrets, designs, n, ROW["hg"], rotation_counts)
    # Flatten selected implementation-faithful geometry for cost scans.
    cost_inputs = {
        "implementation-random-columns_consecutive-rotations": geometry["implementation-fixed-random"]["consecutive-prefix"],
        "implementation-random-columns_random-rotation-order": geometry["implementation-fixed-random"]["fixed-random-order"],
        "contiguous-columns_consecutive-rotations": geometry["contiguous-stress"]["consecutive-prefix"],
    }
    costs = cost_scan(ROW, cost_inputs, rotation_counts)

    # Pair-law diagnostics for implementation geometry at R0.
    pos = designs["implementation-fixed-random"]
    ac = autocorrelation_positions(pos, n)
    R0 = costs["inferred_integer_rotation_bound_R0"]
    shift_multiplicities = {}
    for i in range(R0):
        for j in range(i):
            sh = (i - j) % n
            shift_multiplicities[sh] = shift_multiplicities.get(sh, 0) + 1
    qcache = {}
    pair_sum = 0.0
    for sh, multiplicity in shift_multiplicities.items():
        overlap = int(ac[sh])
        if overlap not in qcache:
            qcache[overlap] = pair_hit_prob(N, zeta, h, ROW["hg"], overlap)
        pair_sum += multiplicity * qcache[overlap]
    p_single = costs["p_single"]
    pair_diag = {
        "rotation_count": R0,
        "first_order_np": R0 * p_single,
        "pair_intersection_sum": pair_sum,
        "bonferroni_lower": R0 * p_single - pair_sum,
        "bonferroni_upper": R0 * p_single,
        "num_positive_shift_classes": len(set(int(ac[x]) for x in shift_multiplicities)),
    }

    result = {
        "experiment": "rotation-ii-ter1024-w9-end-to-end",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seconds": time.time() - t0,
        "seed": args.seed,
        "trials": args.trials,
        "row": ROW,
        "cost_model_assumptions": [
            "Lattice reduction cost, Babai success probability, lattice dimension, beta, zeta and search space are held fixed at the published implementation row.",
            "The estimator's effective rotation bound is inferred from reported total probability divided by reported Babai probability.",
            "Marginal rotation cost is linear in rotation count, consistent with the upstream estimator's bound*|S|*Tbdd term.",
            "Integer repetitions are recomputed exactly for target success 0.99.",
            "Memory and parallelism are reported qualitatively; no memory correction is applied because the upstream row does not expose memory use.",
            "The consecutive-prefix model uses rotations 0..R-1; random-order uses one fixed uniform permutation. Full rotation count is geometry-invariant under rotation-subset choice.",
        ],
        "baseline_inference": infer_rotation_bound(ROW),
        "costs": costs,
        "geometry": geometry,
        "pair_diagnostics": pair_diag,
        "controls": {"exact_small_control": exact_small_control()},
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2))
    digest = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
    print(json.dumps({"out": str(args.out), "sha256_canonical_json": digest, "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
