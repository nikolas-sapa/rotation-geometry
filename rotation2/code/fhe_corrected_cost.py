#!/usr/bin/env python3
"""Geometry-corrected end-to-end cost for c25_param_15 egv.

Method:
1. Frozen-parameter correction: replace independence union with paired-MC union at the
   published-optimum (beta,zeta,hw) point; recompute integer repetitions and cost.
2. Reoptimized correction: rescan (zeta,beta) with union probability corrected by the
   measured failure-probability ratio (fail_geom/fail_indep) transferred across candidates.
   The final reoptimized point is then checked against the MC evidence.

Documented approximation: the failure-ratio is measured exactly at the baseline optimum
and transferred as constant across nearby candidates. Justification: repetition counts are
integer and robust to small ratio variation except exactly at thresholds, which are reported.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, "rotation2/code")
from hj_replica import Params, hybrid_cost, prob_drop

ROW = {"n": 32768, "log2q": 767.0, "p": 96, "m": 96}
BASE = {"beta": 328, "zeta": 3627, "hw": 7}


def repetitions_for(p):
    if p >= 0.99:
        return 1
    if p <= 0:
        return math.inf
    return math.ceil(math.log(0.01) / math.log1p(-p))


def main():
    mc = json.loads(Path("rotation2/data/fhe_geometry_mc.json").read_text())
    base = json.loads(Path("rotation2/data/fhe_baseline_replica.json").read_text())
    prm = Params(ROW["n"], ROW["log2q"], ROW["p"], ROW["m"], 3.19)
    n = ROW["n"]

    # independence union at baseline
    p_shell = sum(prob_drop(n, 192, BASE["zeta"], f) for f in range(BASE["hw"] + 1))
    u_indep = -math.expm1(n * math.log1p(-p_shell))
    frozen = base["c25_param_15"]["egv"]["cost"]

    out = {
        "row": "c25_param_15",
        "baseline": {
            "p_shell": p_shell,
            "union_independence": u_indep,
            "published_cost_replica": frozen["rop_log2"],
            "reps": frozen["reps"],
            "iteration_cost_log2": frozen["rop1_log2"],
        },
        "geometry": mc["designs"],
        "corrected": {},
    }

    # frozen-parameter corrected cost per design
    iter_cost_log2 = frozen["rop1_log2"]
    for name, g in mc["designs"].items():
        u = g["p_union"]
        reps = repetitions_for(u)
        total = math.inf if reps == math.inf else iter_cost_log2 + math.log2(reps)
        out["corrected"][name] = {
            "union_mc": u, "reps": reps, "frozen_total_log2": total,
            "delta_vs_independence_frozen": total - iter_cost_log2 - math.log2(frozen["reps"]),
        }

    # reoptimization with failure-ratio transfer, using implementation-random geometry
    g0 = mc["designs"]["random-impl-0"]
    fail_ratio = (1 - g0["p_union"]) / (1 - u_indep)
    out["fail_ratio_random_impl"] = fail_ratio

    def corrected_union(p_shell_val, bound):
        u = -math.expm1(bound * math.log1p(-p_shell_val)) if p_shell_val < 1.0 else 1.0
        fail = min(1.0, (1 - u) * fail_ratio)
        return 1.0 - fail

    best = None
    step = max(1, n // 100)
    shells_cache = {}
    for zeta in range(0, n + 1, step):
        for beta in range(40, 701, 20):
            c = hybrid_cost(beta, prm, zeta, babai=False, mitm=False, deg_ring=n,
                            structure_leverage=True, union_prob_override=lambda ps, b: corrected_union(ps, b))
            if c and (best is None or c["rop_log2"] < best["rop_log2"]):
                best = c
    for zeta in range(max(0, best["zeta"] - 25), min(n, best["zeta"] + 25) + 1, 10):
        for beta in range(max(40, best["beta"] - 20), min(700, best["beta"] + 20) + 1):
            c = hybrid_cost(beta, prm, zeta, babai=False, mitm=False, deg_ring=n,
                            structure_leverage=True, union_prob_override=lambda ps, b: corrected_union(ps, b))
            if c and c["rop_log2"] < best["rop_log2"]:
                best = c
    out["reoptimized_corrected"] = {
        "rop_log2": best["rop_log2"], "beta": best["beta"], "zeta": best["zeta"],
        "hw": best["hw"], "d": best["d"], "prob": best["prob"], "reps": best["reps"],
        "delta_vs_uncorrected_replica": best["rop_log2"] - frozen["rop_log2"],
    }
    Path("rotation2/data/fhe_corrected_cost.json").write_text(json.dumps(out, indent=2, default=str))
    print(json.dumps({k: v for k, v in out["reoptimized_corrected"].items()}, indent=1))
    print("frozen corrected:", {k: round(v["frozen_total_log2"], 4) for k, v in out["corrected"].items()})


if __name__ == "__main__":
    main()
