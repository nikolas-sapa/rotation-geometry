import itertools
import json
import time
from pathlib import Path

import numpy as np


def rotl(x, j, n):
    j %= n
    return x if j == 0 else ((x << j) | (x >> (n - j))) & ((1 << n) - 1)


def secret_masks(n, h):
    out = []
    for c in itertools.combinations(range(n), h):
        x = 0
        for p in c:
            x |= 1 << p
        out.append(x)
    return out


def eval_hits(gpos, secrets, n, hg):
    g = sum(1 << p for p in gpos)
    rots = [rotl(g, j, n) for j in range(n)]
    hits = 0
    for s in secrets:
        mn = min((r & s).bit_count() for r in rots)
        hits += mn <= hg
    return hits


def hillclimb(n, h, zeta, hg, restarts=10, seed=4):
    rng = np.random.default_rng(seed)
    secrets = secret_masks(n, h)
    total = len(secrets)
    allrows = []
    t0 = time.time()
    for rep in range(restarts):
        cur = tuple(sorted(rng.choice(n, size=zeta, replace=False).tolist()))
        curhits = eval_hits(cur, secrets, n, hg)
        improved = True
        steps = 0
        while improved:
            improved = False
            best = None
            curset = set(cur)
            outside = [x for x in range(n) if x not in curset]
            for rem in list(cur):
                for add in outside:
                    cand = tuple(sorted((curset - {rem}) | {add}))
                    hh = eval_hits(cand, secrets, n, hg)
                    if hh > curhits and (best is None or hh > best[0]):
                        best = (hh, cand)
            if best is not None:
                curhits, cur = best
                improved = True
                steps += 1
        allrows.append(dict(restart=rep, positions=list(cur), hits=curhits, total=total,
                            p_any=curhits / total, steps=steps))
        print('restart', rep, curhits, list(cur), flush=True)
    bestrow = max(allrows, key=lambda x: x['hits'])
    worstrow = min(allrows, key=lambda x: x['hits'])
    return dict(n=n, h=h, zeta=zeta, hg=hg, total=total, restarts=restarts,
                seconds=time.time() - t0, rows=allrows, best=bestrow, worst=worstrow)


if __name__ == '__main__':
    out = hillclimb(16, 6, 4, 0, restarts=12)
    Path('data/guess_geometry_optimization.json').write_text(json.dumps(out, indent=2))
    print('written data/guess_geometry_optimization.json')
