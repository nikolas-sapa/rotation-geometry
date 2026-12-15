import sys, json, time, math
sys.path.insert(0, 'rotation2/code')
from hj_replica import Params, hybrid_cost

ROWS = {
    "c25_param_15": {"n": 32768, "log2q": 767.0, "p": 96, "m": 96, "pub_egv": 128.83, "pub_gv": 139.6},
}

def scan_beta(params, zeta, beta_lo, beta_hi, **kw):
    best = None
    for beta in range(beta_lo, beta_hi + 1, 20):
        c = hybrid_cost(beta, params, zeta, **kw)
        if c and (best is None or c["rop_log2"] < best["rop_log2"]):
            best = c
    if best is None:
        return None
    bc = best["beta"]
    for beta in range(max(beta_lo, bc - 20), min(beta_hi, bc + 20) + 1):
        c = hybrid_cost(beta, params, zeta, **kw)
        if c and c["rop_log2"] < best["rop_log2"]:
            best = c
    return best

def optimize(params, mode, verbose=False):
    n = params.n
    kw = {}
    if mode == "egv":
        kw = dict(babai=False, mitm=False, deg_ring=n, structure_leverage=True)
    elif mode == "gv":
        kw = dict(babai=False, mitm=False, deg_ring=1, structure_leverage=False)
    step = max(1, n // 100)
    best = None
    for zeta in range(0, n + 1, step):
        c = scan_beta(params, zeta, 40, 700, **kw)
        if c and (best is None or c["rop_log2"] < best["rop_log2"]):
            best = c
    zc = best["zeta"]
    for zeta in range(max(0, zc - 25), min(n, zc + 25) + 1, 10):
        c = scan_beta(params, zeta, 40, 700, **kw)
        if c and c["rop_log2"] < best["rop_log2"]:
            best = c
    # final zeta point refinement step 1 in +-12
    zc = best["zeta"]
    for zeta in range(max(0, zc - 12), min(n, zc + 12) + 1):
        c = scan_beta(params, zeta, 40, 700, **kw)
        if c and c["rop_log2"] < best["rop_log2"]:
            best = c
    return best

def slim(c):
    if c is None: return None
    return {k: (v if not isinstance(v, float) else round(v, 6)) for k, v in c.items() if k != "search_space"} | {"|S|": str(c["search_space"])}

out = {}
t0 = time.time()
for name, row in ROWS.items():
    prm = Params(row["n"], row["log2q"], row["p"], row["m"], 3.19)
    out[name] = {"params": row}
    for mode in ["egv", "gv"]:
        t1 = time.time()
        c = optimize(prm, mode)
        out[name][mode] = {"cost": slim(c), "seconds": time.time() - t1}
        print(name, mode, None if c is None else round(c["rop_log2"], 3), flush=True)
out["total_seconds"] = time.time() - t0
with open("rotation2/data/fhe_baseline_replica.json", "w") as f:
    json.dump(out, f, indent=2)
print("DONE", out["total_seconds"])
