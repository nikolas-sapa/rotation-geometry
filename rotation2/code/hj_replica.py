#!/usr/bin/env python3
"""Fast float64 replica of the Hou-Jiang enhanced_lattice-estimator primal hybrid cost model.

Faithfully replicates estimator/lwe_primal.py cost() for red_shape_model='gsa',
red_cost_model=RC.MATZOV, including the structure_leverage rotation bound cap,
shell accumulation, prob amplification and integer repetitions.

Documented deviations from upstream:
- float64 arithmetic instead of Sage exact/1024-bit arithmetic (validated at fixed points);
- deterministic grid+refinement search instead of local_minimum;
- prob_babai uses a vectorized continued-fraction incomplete beta implementation.
"""
import math
from math import lgamma, log, log2, pi, sqrt, exp, erf

import numpy as np

try:
    from scipy.special import betainc as _scipy_betainc
except Exception:
    _scipy_betainc = None

LN2 = math.log(2.0)

# MATZOV NN_AGPS list_decoding-classical
MATZOV_A = 0.29613500308205365
MATZOV_B = 20.387885985467914


def delta_rc(beta):
    small = ((2, 1.02190), (5, 1.01862), (10, 1.01616), (15, 1.01485),
             (20, 1.01420), (25, 1.01342), (28, 1.01331), (40, 1.01295))
    if beta <= 2:
        return 1.0219
    elif beta < 40:
        for i in range(1, len(small)):
            if small[i][0] > beta:
                return small[i - 1][1]
        return small[-1][1]
    elif beta == 40:
        return small[-1][1]
    else:
        return (beta / (2 * pi * math.e) * (pi * beta) ** (1 / beta)) ** (1 / (2 * (beta - 1)))


def d4f(beta):
    return max(beta * log(4 / 3.0) / log(beta / (2 * pi * math.e)), 0.0)


def chengdu12_log2(beta, d):
    """log2 of CheNgu12 enumeration cost, replicating upstream exactly (incl. natural-log quirk)."""
    repeat = 8 * d if beta < d else 1
    cost = (0.270188776350190 * beta * log(beta)
            - 1.0192050451318417 * beta
            + 16.10253135200765
            + log(100, 2))
    total = float(d) ** 3 + repeat * 2.0 ** cost
    return log2(total)


def matzov_log2(beta, d):
    """log2 of Kyber/MATZOV reduction cost, classical list-decoding model."""
    if beta < 20:
        return chengdu12_log2(beta, d)
    C = 1.0 / (1.0 - 2.0 ** (-MATZOV_A))
    svp_calls = C * max(d - beta, 1)
    beta_ = beta - d4f(beta)
    gate_log2 = log2(C) + MATZOV_A * beta_ + MATZOV_B
    lll = float(d) ** 3
    # svp term dominates overwhelmingly at these sizes; compute exact sum in float space
    svp_term = svp_calls * 2.0 ** gate_log2
    total = lll + svp_term
    return log2(total)


def log_choose(n, k):
    if k < 0 or k > n:
        return -math.inf
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def prob_drop_log(n, h, k, fail=0):
    """log of hypergeometric probability that k sampled components contain exactly `fail` nonzeros."""
    N = n
    K = n - h
    nn = k
    kk = nn - fail
    if kk < 0 or kk > K or (nn - kk) > (N - K) or nn > N:
        return -math.inf
    return log_choose(K, kk) + log_choose(N - K, nn - kk) - log_choose(N, nn)


def prob_drop(n, h, k, fail=0):
    return math.exp(prob_drop_log(n, h, k, fail))


def _betacf(a, b, x):
    """Vectorized continued fraction for incomplete beta (Lentz)."""
    x = np.asarray(x, dtype=np.float64)
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = np.ones_like(x)
    d = 1.0 - qab * x / qap
    d = np.where(np.abs(d) < FPMIN, FPMIN, d)
    d = 1.0 / d
    h = d.copy()
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = np.where(np.abs(d) < FPMIN, FPMIN, d)
        c = 1.0 + aa / c
        c = np.where(np.abs(c) < FPMIN, FPMIN, c)
        d = 1.0 / d
        h = h * d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = np.where(np.abs(d) < FPMIN, FPMIN, d)
        c = 1.0 + aa / c
        c = np.where(np.abs(c) < FPMIN, FPMIN, c)
        d = 1.0 / d
        delta = d * c
        h = h * delta
        if np.max(np.abs(delta - 1.0)) < EPS:
            break
    return h


def betai(a, b, x):
    """Vectorized regularized incomplete beta function I_x(a,b)."""
    x = np.asarray(x, dtype=np.float64)
    x = np.clip(x, 0.0, 1.0)
    bt = np.where(
        (x == 0.0) | (x == 1.0),
        0.0,
        np.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * np.log(np.maximum(x, 1e-300)) + b * np.log(np.maximum(1.0 - x, 1e-300))),
    )
    if _scipy_betainc is not None:
        return np.asarray(_scipy_betainc(a, b, x), dtype=np.float64)
    cf = _betacf(a, b, x)
    cf_flip = _betacf(b, a, 1.0 - x)
    small = x < (a + 1.0) / (a + b + 2.0)
    out = np.where(small, bt * cf / a, 1.0 - bt * cf_flip / b)
    out = np.where(x == 0.0, 0.0, out)
    out = np.where(x == 1.0, 1.0, out)
    return out


def prob_babai_log(d, log2_vol_over_d, log2_delta, norm, tau_false=True):
    """log of prob_babai for GSA profile, computed without overflow.

    r_i = 2^(2*((d-1-2i)*log2delta + logvol2/d)); ratio r_i/(2*norm)^2 computed in log space.
    beta distribution params: a=(len(r)-1)/2=(d-1)/2, b=0.5; factor 1 - I_{1-ratio}(a,0.5) = I_ratio(0.5,a).
    """
    i = np.arange(d, dtype=np.float64)
    log2_r = 2.0 * ((d - 1 - 2.0 * i) * log2_delta + log2_vol_over_d)
    log2_denom = 2.0 * log2(2.0 * norm)
    log2_ratio = log2_r - log2_denom
    ratio = np.exp2(np.minimum(log2_ratio, 0.0))
    ratio = np.where(log2_ratio >= 0.0, 1.0, ratio)
    # factor per coordinate: 1 - I_{1-ratio}(a, 0.5) where a=(d-1)/2, equals I_ratio(0.5, a)
    a = (d - 1) / 2.0
    vals = betai(0.5, a, ratio)
    vals = np.maximum(vals, 1e-300)
    return float(np.sum(np.log(vals)))


def svp_dimension_gsa(d, log_total_vol, log_delta, stddev, homogeneous=False):
    """natural-log version of enhanced fork svp_dimension_gsa."""
    def log_projected_vol(i):
        return (d - i) / d * log_total_vol - i * (d - i) * log_delta

    def ball_log_vol(nn):
        return (nn / 2.0) * log(pi) - lgamma(nn / 2.0 + 1)

    def gh(i, tau):
        if tau is None:
            nn = d - i
            log_vol = 2 * log_projected_vol(i)
        else:
            nn = d - i + 1
            log_vol = 2 * log_projected_vol(i) + 2 * log(tau)
        return (log_vol - 2 * ball_log_vol(nn)) / nn

    min_i = d - 1754 if d > 4096 else 0
    idx = np.arange(min_i, d, dtype=np.float64)
    di = d - idx
    lpv = di / d * log_total_vol - idx * di * log_delta
    if homogeneous:
        nn = di
        log_vol = 2.0 * lpv
        ball = (nn / 2.0) * log(pi) - np.array([lgamma(x / 2.0 + 1) for x in nn])
        ghv = (log_vol - 2.0 * ball) / nn
        thresh = np.log(stddev ** 2 * di)
        hit = np.nonzero(ghv < thresh)[0]
        if len(hit):
            return int(d - (idx[hit[0]] - 1))
        return 2
    else:
        tau = stddev
        nn = di + 1.0
        log_vol = 2.0 * lpv + 2.0 * log(tau)
        ball = (nn / 2.0) * log(pi) - np.array([lgamma(x / 2.0 + 1) for x in nn])
        ghv = (log_vol - 2.0 * ball) / nn
        thresh = np.log(stddev ** 2 * di + tau ** 2)
        hit = np.nonzero(ghv < thresh)[0]
        if len(hit):
            return int(d - (idx[hit[0]] - 1) + 1)
        return 2


class SparseTernaryDist:
    def __init__(self, p, m=None):
        self.p = int(p)
        self.m = int(p if m is None else m)

    def params(self, n):
        p, m = self.p, self.m
        mean = 0.0 if n == 0 else (p - m) / n
        density = 0.0 if n == 0 else (p + m) / n
        stddev = sqrt(density - mean ** 2)
        h = p + m
        base = (0 if m == 0 else -1, 0 if p == 0 else 1)
        return {"mean": mean, "stddev": stddev, "density": density, "h": h, "base": base[1] - base[0]}


class Params:
    def __init__(self, n, log2q, xs_p, xs_m, xe_stddev):
        self.n = n
        self.q_log2 = log2q
        self.xs = SparseTernaryDist(xs_p, xs_m)
        self.xe_stddev = xe_stddev
        sp = self.xs.params(n)
        self.xs_h = sp["h"]
        self.xs_base = sp["base"]
        self.xs_stddev = sp["stddev"]
        self.xi = xe_stddev / self.xs_stddev if self.xs_stddev < xe_stddev else 1.0


def primal_usvp_cost_gsa_log2(beta, params):
    """log2 rop of primal uSVP at integer beta, GSA cost predicate (enhanced fork)."""
    delta = delta_rc(beta)
    n = params.n
    logq = params.q_log2 * LN2
    xi = params.xi
    xe = params.xe_stddev
    m = math.ceil(sqrt(n * logq / log(delta)))
    tau = xe
    a = -log(delta)
    C = log(xe ** 2 * (beta - 1) + tau ** 2) / 2.0
    c = log(tau) + n * log(xi) - (n + 1) * logq
    b = log(delta) * (2 * beta - 1) + logq - C
    if a * n * n + b * n + c >= 0:
        d = n
    else:
        disc = b * b - 4 * a * c
        if disc < 0:
            d = m
        else:
            d1 = (-b + sqrt(disc)) / (2 * a)
            d2 = (-b - sqrt(disc)) / (2 * a)
            if a > 0:
                d = min(m, math.ceil(d2))
            elif n <= d1:
                d = min(m, math.ceil(d1))
            else:
                d = m
    if d < beta:
        d = beta
    if d == beta and d < m:
        d += 1
    lhs = log(sqrt(xe ** 2 * (beta - 1) + tau ** 2))
    rhs = (log(delta) * (2 * beta - d - 1)
           + (log(tau) + log(xi) * n + logq * (d - n - 1)) / d)
    if lhs <= rhs:
        return matzov_log2(beta, d), beta, d
    return math.inf, beta, d


def mitm_babai_prob_log(d, log2_vol_over_d, log2_delta, stddev):
    """log of mitm_babai_probability for GSA profile in float space."""
    i = np.arange(d, dtype=np.float64)
    log2_r = 2.0 * ((d - 1 - 2.0 * i) * log2_delta + log2_vol_over_d)
    lnx = 0.5 * ((log2_r * LN2) - LN2) - log(stddev)
    x = np.exp(np.minimum(lnx, 700.0))
    with np.errstate(under="ignore", invalid="ignore", divide="ignore"):
        f = np.array([math.erf(float(xi)) - (1.0 - math.exp(-float(xi) ** 2)) / (float(xi) * sqrt(pi)) if xi > 1e-8 else 0.0 for xi in x])
    # series for small x: erf(x) ~ 2x/sqrt(pi)(1 - x^2/3), second term ~ x^2/(x sqrt(pi)) = x/sqrt(pi) * x -> use direct difference via series
    small = x <= 1e-8
    if np.any(small):
        xs = x[small]
        f[small] = (2.0 * xs / sqrt(pi)) * (1.0 - xs ** 2 / 3.0) - (xs ** 2) / (xs * sqrt(pi)) * (1.0 - xs ** 2 / 2.0)
    f = np.maximum(f, 1e-300)
    return float(np.sum(np.log(f)))


def hybrid_cost(beta, params, zeta, babai=False, mitm=False, deg_ring=1,
                structure_leverage=False, d_override=None, grover=False,
                union_prob_override=None):
    """Replica of enhanced fork PrimalHybrid.cost, returning dict of log2-scale cost data.

    union_prob_override: if callable f(p_shell, bound) -> amplified probability, replaces independence.
    """
    n = params.n
    logq = params.q_log2 * LN2
    xi = params.xi
    xe = params.xe_stddev
    delta = delta_rc(beta)
    if d_override is not None:
        d = d_override
    else:
        d = max(beta, math.ceil(sqrt((n - zeta) * (logq - log(xi)) / log(delta))))
    if d < beta:
        return None
    bkz_log2 = matzov_log2(beta, d)

    # GSA quantities shared
    nz = n - zeta
    log_total_vol = (d - nz) * logq + nz * log(xi)
    log_delta = log(delta)

    r = None
    if babai:
        eta = 2
        svp_log2 = log2(max(d, 1) ** 2)
    else:
        svp_dim = svp_dimension_gsa(d, log_total_vol, log_delta, xe, False)
        eta = svp_dim - 1
        if eta > d:
            return None
        svp_log2 = matzov_log2(svp_dim, svp_dim)
        lift = max(d - eta, 1) ** 2
        # add lifting cost exactly: svp cost dominates but replicate faithfully
        svp_rop = 2.0 ** svp_log2 + lift
        svp_log2 = log2(svp_rop)

    # shell accumulation
    search_space = 1  # integer, exact
    probability = 0.0
    hw = 0
    bound = 1
    if structure_leverage:
        bound = deg_ring
        ratio = 2.0 ** (bkz_log2 - svp_log2)
        if ratio < bound:
            bound = int(ratio) + 1
    ssf_exp = 0.5 if (mitm or grover) else 1.0
    if zeta:
        h = params.xs_h
        base = params.xs_base
        probability = prob_drop(n, h, zeta, 0)
        hw = 1
        while hw < min(h, zeta):
            new_ss = math.comb(zeta, hw) * base ** hw
            trial_ss = search_space + new_ss
            # cost comparison in log2: log2(trial_ss)*ssf_exp + svp_log2 + log2(bound) >= bkz_log2
            trial_cost = svp_log2 + ssf_exp * log2(trial_ss) + log2(bound)
            if trial_cost >= bkz_log2:
                break
            search_space = trial_ss
            probability += prob_drop(n, h, zeta, hw)
            hw += 1
        hw = hw - 1
        p_shell = probability
        if union_prob_override is not None:
            probability = union_prob_override(p_shell, bound)
        elif structure_leverage:
            probability = 1.0 if p_shell >= 1.0 else -math.expm1(bound * math.log1p(-p_shell))
    svp_total_log2 = svp_log2 + (ssf_exp * log2(search_space) + log2(bound) if zeta else 0.0)

    prob_mitm = 1.0
    if mitm and zeta > 0:
        if babai:
            log2_vol_over_d_m = log_total_vol / LN2 / d
            log2_delta_m = log_delta / LN2
            prob_mitm = math.exp(mitm_babai_prob_log(d, log2_vol_over_d_m, log2_delta_m, xe))
        probability *= prob_mitm

    # babai success probability (both modes when eta <= 20)
    prob_babai = 1.0
    if eta <= 20 and d >= 0:
        log2_vol_over_d = log_total_vol / LN2 / d  # log2(vol)/d
        log2_delta = log_delta / LN2
        norm = sqrt(d) * xe
        pb_log = prob_babai_log(d, log2_vol_over_d, log2_delta, norm)
        prob_babai = math.exp(pb_log)
        probability *= prob_babai

    if probability <= 0 or math.isnan(probability):
        return None
    if probability >= 0.99:
        reps = 1
    else:
        denom = math.log1p(-probability)
        x = log(0.01) / denom if denom != 0.0 else math.inf
        if not math.isfinite(x) or x > 2.0 ** 62:
            return None
        reps = math.ceil(x)
    rop1_log2 = log2(2.0 ** bkz_log2 + 2.0 ** svp_total_log2)
    rop_log2 = rop1_log2 + log2(reps)
    return {
        "rop_log2": rop_log2, "red_log2": bkz_log2 + log2(reps),
        "svp_log2": svp_total_log2 + log2(reps),
        "beta": beta, "eta": eta, "zeta": zeta, "hw": hw, "d": d,
        "search_space": search_space, "prob": probability, "reps": reps,
        "bound": bound, "prob_babai": prob_babai, "prob_mitm": prob_mitm,
        "rop1_log2": rop1_log2, "bkz1_log2": bkz_log2, "svp1_log2": svp_total_log2,
    }


def optimize_beta(params, zeta, beta_hi=None, beta_lo=40, **kw):
    """Integer beta scan replicating local_minimum objective: minimize rop_log2."""
    # baseline beta from usvp optimization
    best = None
    if beta_hi is None:
        # scan broad range then refine; FHE rows beta in the few hundreds
        beta_hi = 600
    for beta in range(beta_lo, beta_hi + 1):
        c = hybrid_cost(beta, params, zeta, **kw)
        if c is not None and (best is None or c["rop_log2"] < best["rop_log2"]):
            best = c
    return best


def optimize_row(params, zeta_step=None, zeta_max=None, beta_lo=40, beta_hi=600, verbose=True, **kw):
    """Two-stage zeta scan replicating the FHE fork driver."""
    n = params.n
    if zeta_step is None:
        zeta_step = max(1, n // 100)
    if zeta_max is None:
        zeta_max = n
    best = None
    for zeta in range(0, zeta_max + 1, zeta_step):
        c = optimize_beta(params, zeta, beta_hi=beta_hi, beta_lo=beta_lo, **kw)
        if c and (best is None or c["rop_log2"] < best["rop_log2"]):
            best = c
        if verbose:
            print(f"zeta={zeta} best_so_far={best['rop_log2'] if best else None}", flush=True)
    if best is not None:
        zc = best["zeta"]
        for zeta in range(max(0, zc - 25), min(zeta_max, zc + 25) + 1, 10):
            c = optimize_beta(params, zeta, beta_hi=beta_hi, beta_lo=beta_lo, **kw)
            if c and c["rop_log2"] < best["rop_log2"]:
                best = c
    return best
