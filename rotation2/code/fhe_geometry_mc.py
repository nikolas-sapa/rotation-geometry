#!/usr/bin/env python3
"""Paired Monte Carlo union hit probability for c25_param_15 egv optimum.

Event: for fixed dropped-coordinate set J (size zeta in ring Z/nZ) and uniform
random weight-h secret support, exists rotation j in [0,R) such that
|(J+j) ∩ supp| <= hg. Independence model assumes fresh random J per rotation.
"""
import json
import math
import time
from pathlib import Path

import numpy as np

N = 32768
H = 192
ZETA = 3627
HG = 7
TRIALS = 60000
CHUNK = 16
SEED = 20261216


def counts_matrix(secrets_chunk, pos, n):
    """hit counts per rotation for a chunk of secrets. secrets_chunk (T,h), pos (zeta,)."""
    T = secrets_chunk.shape[0]
    pos32 = pos.astype(np.int32)
    d = (secrets_chunk[:, :, None] - pos32[None, None, :]) % n  # (T,h,zeta) int32
    offsets = (np.arange(T, dtype=np.int32) * n)[:, None, None]
    flat = (d + offsets).ravel()
    bc = np.bincount(flat, minlength=T * n)
    return bc.reshape(T, n).astype(np.int16)


def evaluate(pos, secrets, n, hg, R):
    hits = 0
    t0 = time.time()
    T = secrets.shape[0]
    for start in range(0, T, CHUNK):
        chunk = secrets[start:start + CHUNK]
        cm = counts_matrix(chunk, pos, n)
        anyhit = (cm[:, :R] <= hg).any(axis=1)
        hits += int(anyhit.sum())
    p = hits / T
    return {
        "hits": hits, "trials": T, "p_union": p,
        "se": math.sqrt(p * (1 - p) / T),
        "seconds": time.time() - t0,
    }


SECRET_PATH = "rotation2/data/fhe_secrets_tmp.npy"


def _worker(item):
    name, pos = item
    sec = np.load(SECRET_PATH, mmap_mode="r")
    return name, evaluate(pos, sec, N, HG, N)


def main():
    rng = np.random.default_rng(SEED)
    t0 = time.time()
    print("sampling secrets", flush=True)
    secrets = np.empty((TRIALS, H), dtype=np.int32)
    for i in range(TRIALS):
        secrets[i] = np.sort(rng.choice(N, size=H, replace=False))
    print("secrets done", time.time() - t0, flush=True)

    drng = np.random.default_rng(99)
    designs = {
        "random-impl-0": np.sort(drng.choice(N, size=ZETA, replace=False)).astype(np.int32),
        "random-dispersion-1": np.sort(drng.choice(N, size=ZETA, replace=False)).astype(np.int32),
        "random-dispersion-2": np.sort(drng.choice(N, size=ZETA, replace=False)).astype(np.int32),
        "contiguous": np.arange(ZETA, dtype=np.int32),
    }
    out = {"params": {"n": N, "h": H, "zeta": ZETA, "hg": HG, "trials": TRIALS, "seed": SEED, "R": N},
           "designs": {}}
    import multiprocessing as mp
    np.save(SECRET_PATH, secrets)
    with mp.Pool(4) as pool:
        for name, res in pool.imap(_worker, list(designs.items())):
            out["designs"][name] = res
            print(name, res["p_union"], flush=True)
    out["total_seconds"] = time.time() - t0
    Path("rotation2/data/fhe_geometry_mc.json").write_text(json.dumps(out, indent=2))
    print("DONE", out["total_seconds"], flush=True)


if __name__ == "__main__":
    main()
