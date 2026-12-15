"""Numerical checks for reports/RCGP_TC0_ROBUSTNESS_THEORY.md ("is FC-RCGP-UCB with T_c := 0 robust?").

Part 1 (Theorem B, counterexample): K=2 independent arms (kappa=1), sigma=0.25, f=(1, 0.5).  A primary (FREQ)
  adversary replaces the first n pulls of the optimal arm by y = g - L (inside the plateau, e = 0).
  Policies: FC-RCGP-UCB[T_c=0] (theory and upstream schedules), GP-UCB (Srinivas), FC-RCGP-UCB[T_c=n, ORACLE]
  (Psi width), and PF-RCGP-UCB[C=n] (the Psi-free known-count width of Theorem A).  Also the analytic lock-out
  condition L n kappa > W_T sigma sqrt(kappa) sqrt(n kappa + sigma^2) for a T grid.
Part 2 (Lemma 1, coverage): RBF kernel, K=64 arms in [0,1], f in the RKHS with known ||f||_k; corruptions of
  three kinds (in-plateau, e ~ c, e ~ 1e6).  Checks max_x |mu_t(x) - f(x)| / sigma_t(x) <= B_k +
  sqrt(log det A_t + 2 log(1/delta)) + sum_j z_j  (and <= ... + Z C_t) at every t.
Part 3 (extras, fast): first horizon T at which the lock-out condition fails (n=1 with B, n=1,2,3 without B),
  the slack of the T_c := 0 theory width over the Lemma-1 width in the K=2 example, and the Theorem-A width at
  K=64 (gamma_T from the greedy upper bound).
Usage: python experiments/rcgp_tc0_theory_check.py [nproc]  ->  results/TC0_THEORY/   (parts 1-3)
       python experiments/rcgp_tc0_theory_check.py extras  ->  results/TC0_THEORY/extras.json  (part 3 only)
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.baselines.finite_policies import GPUCB  # noqa: E402
from bo_research.budget_free.algorithm import FCRCGPUCB  # noqa: E402
from bo_research.budget_free.rcgp_theory_config import RCGPTheory  # noqa: E402
from bo_research.core.finite_gp import ArmPosterior, kernel, pimq_terms  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "TC0_THEORY")
SIGMA, DELTA = 0.25, 0.1


def z_bound(L, B, c, sigma):
    """Z = (L + B + c + sigma^2/c)/sigma: bound on |xi_j|/sqrt(v_j) for ANY observation (magnitude-free)."""
    return (L + B + c + sigma * sigma / c) / sigma


class PsiFreeRCGPUCB:
    """Theorem A policy: FC-RCGP posterior; UCB width B_k + sqrt(log det A_{t-1} + 2 log(1/delta)) + Z*C."""

    def __init__(self, Kmat, sigma, L, c, Bk, kappa, C, delta=DELTA):
        self.post = ArmPosterior(Kmat)
        self.s2, self.L, self.c = sigma * sigma, L, c
        self.Bk, self.C, self.delta = Bk, C, delta
        self.Z = z_bound(L, Bk * math.sqrt(kappa), c, sigma)
        self.logdet = 0.0
        self.name = f"PF-RCGP-UCB[C={C}]"

    def width(self):
        return self.Bk + math.sqrt(self.logdet + 2.0 * math.log(1.0 / self.delta)) + self.Z * self.C

    def select(self, t):
        return int(np.argmax(self.post.mu + self.width() * self.post.sd()))

    def observe(self, i, y):
        yt, v, _, _ = pimq_terms(y, 0.0, self.L, self.c, self.s2)
        self.logdet += math.log1p(self.post.var()[i] / float(v))
        self.post.add(i, float(yt), float(v))


# ---------------------------------------------------------------------------------------------------------------
# Part 1: lock-out counterexample
# ---------------------------------------------------------------------------------------------------------------
F2 = np.array([1.0, 0.5])
K2 = np.eye(2)


def make_policy(name, T, n, rng):
    th = RCGPTheory(2, 1.0, SIGMA, T, DELTA)
    if name == "FC-RCGP-UCB[Tc=0]":
        return FCRCGPUCB(K2, SIGMA, T, rng, DELTA, th, 0, "zero")
    if name == "FC-RCGP-UCB[Tc=0]{upstream}":
        return FCRCGPUCB(K2, SIGMA, T, rng, DELTA, th, 0, "zero", schedule="upstream")
    if name == "GP-UCB":
        return GPUCB(K2, SIGMA, T, rng, DELTA)
    if name == "FC-RCGP-UCB[Tc=n,ORACLE]":
        return FCRCGPUCB(K2, SIGMA, T, rng, DELTA, th, n, "oracle")
    if name == "PF-RCGP-UCB[C=n]":
        return PsiFreeRCGPUCB(K2, SIGMA, th.L_fc, th.c, float(np.linalg.norm(F2)), 1.0, n)
    raise KeyError(name)


POL1 = ["FC-RCGP-UCB[Tc=0]", "FC-RCGP-UCB[Tc=0]{upstream}", "GP-UCB", "FC-RCGP-UCB[Tc=n,ORACLE]",
        "PF-RCGP-UCB[C=n]"]


def run_lockout(args):
    name, T, n, seed = args
    rng = np.random.default_rng([seed, T, n, 7])
    noise = rng.standard_normal(T) * SIGMA
    pol = make_policy(name, T, n, np.random.default_rng([seed, 1]))
    L = RCGPTheory(2, 1.0, SIGMA, T, DELTA).L_fc
    used, pulls0, reg = 0, 0, 0.0
    for t in range(1, T + 1):
        i = pol.select(t)
        if i == 0 and used < n:
            y, used = -L, used + 1          # in-plateau: |y - g| = L, e = 0  -> RCGP weight = GP weight
        else:
            y = F2[i] + noise[t - 1]
        pulls0 += i == 0
        reg += F2.max() - F2[i]
        pol.observe(i, y)
    return {"policy": name, "T": T, "n_corrupt": n, "corruptions_used": used, "seed": seed,
            "regret": reg, "regret_over_T": reg / T, "pulls_opt": int(pulls0)}


def lockout_condition_table():
    rows = []
    for T in [10**k for k in range(2, 13)]:
        th = RCGPTheory(2, 1.0, SIGMA, T, DELTA)
        W = math.sqrt(float(th.beta_prime(T)))
        for n in range(1, 6):
            lhs = th.L_fc * n
            rhs = W * SIGMA * math.sqrt(n + SIGMA**2)
            lhs_noB = th.N * n                                     # worst case B -> 0 (only L >= N used)
            rows.append({"T": T, "n": n, "L": th.L_fc, "N_T": th.N, "W_T": W, "UCB_a_max": -lhs / (n + SIGMA**2)
                         + rhs / (n + SIGMA**2), "lockout": lhs > rhs, "lockout_without_B": lhs_noB > rhs})
    return rows


# ---------------------------------------------------------------------------------------------------------------
# Part 2: coverage of Lemma 1
# ---------------------------------------------------------------------------------------------------------------
def run_coverage(args):
    kind, C, seed, T = args
    rng = np.random.default_rng([seed, C, 31, ("in_plateau", "e_eq_c", "huge").index(kind)])
    X = np.linspace(0, 1, 64)[:, None]
    Km = kernel(X, X, "rbf", 0.2, 1.0)
    alpha = rng.standard_normal(64) * 0.15
    f = Km @ alpha
    Bk = float(math.sqrt(alpha @ Km @ alpha))
    B = Bk                                                   # sup|f - 0| <= ||f||_k sqrt(kappa), kappa = 1
    N = SIGMA * math.sqrt(2 * math.log(2 * T / DELTA))       # P(max_t |eps_t| > N) <= delta
    L = B + N
    c = RCGPTheory(64, 1.0, SIGMA, T, DELTA).c
    Z = z_bound(L, B, c, SIGMA)
    post = ArmPosterior(Km)
    logdet, zsum, Ct, worst_slack, worst_ratio, viol, viol_Z = 0.0, 0.0, 0, np.inf, 0.0, 0, 0
    corrupt_at = set(rng.choice(np.arange(1, T + 1), size=C, replace=False).tolist()) if C else set()
    noise = rng.standard_normal(T) * SIGMA
    for t in range(1, T + 1):
        w = Bk + math.sqrt(logdet + 2 * math.log(1 / DELTA)) + Z * C        # Theorem A selection width
        i = int(np.argmax(post.mu + w * post.sd()))
        if t in corrupt_at:
            s = -1.0 if f[i] >= 0 else 1.0
            y = s * {"in_plateau": L, "e_eq_c": L + c, "huge": L + 1e6}[kind]
            Ct += 1
        else:
            y = f[i] + noise[t - 1]
        yt, v, _, _ = pimq_terms(y, 0.0, L, c, SIGMA**2)
        yt, v = float(yt), float(v)
        if t in corrupt_at:
            xi = yt - f[i]
            zsum += min(abs(xi) / math.sqrt(v), abs(xi) / v)       # z_j = min(Z, sqrt(kappa)|xi|/v), kappa = 1
        logdet += math.log1p(post.var()[i] / v)
        post.add(i, yt, v)
        sd = post.sd()
        ratio = float(np.max(np.abs(post.mu - f) / np.maximum(sd, 1e-300)))
        bound_z = Bk + math.sqrt(logdet + 2 * math.log(1 / DELTA)) + zsum
        bound_Z = Bk + math.sqrt(logdet + 2 * math.log(1 / DELTA)) + Z * Ct
        worst_ratio = max(worst_ratio, ratio)
        worst_slack = min(worst_slack, bound_z - ratio)
        viol += ratio > bound_z
        viol_Z += ratio > bound_Z
    return {"kind": kind, "C": C, "seed": seed, "T": T, "Bk": Bk, "Z": Z, "sum_z": zsum, "max_ratio": worst_ratio,
            "min_slack_z_bound": worst_slack, "steps_violating_z_bound": int(viol),
            "steps_violating_Z_bound": int(viol_Z), "noise_event": bool(np.max(np.abs(noise)) <= N)}


def extras():
    from bo_research.core.finite_gp import gamma_greedy_upper
    out = {"lockout_first_failing_T": {}}
    for n, use_b in [(1, True), (1, False), (2, False), (3, False)]:
        first = None
        for e in np.arange(1.0, 150.0, 0.5):        # t^2 overflows float64 near 1e154
            th = RCGPTheory(2, 1.0, SIGMA, 10**e, DELTA)
            L = th.L_fc if use_b else th.N
            if not L * n > math.sqrt(float(th.beta_prime(10**e))) * SIGMA * math.sqrt(n + SIGMA**2):
                first = float(e)
                break
        out["lockout_first_failing_T"][f"n={n},{'with_B' if use_b else 'B=0'}"] = (
            f"10^{first}" if first is not None else "holds for all T up to 10^149.5 (float64 limit)")
    out["tc0_slack_K2"] = {}
    for T in (1000, 10000):
        th = RCGPTheory(2, 1.0, SIGMA, T, DELTA)
        need = float(np.linalg.norm(F2)) + math.sqrt(2 * math.log1p((T / 2) / SIGMA**2) + 2 * math.log(1 / DELTA))
        sb = math.sqrt(float(th.beta_prime(T)))
        out["tc0_slack_K2"][T] = {"sqrt_beta_prime_T": sb, "lemma1_width_without_corruption_term": need,
                                  "slack": sb - need, "note": "log det A_T <= 2 log(1 + (T/2)/sigma^2), balanced split"}
    X = np.linspace(0, 1, 64)[:, None]
    Km = kernel(X, X, "rbf", 0.2, 1.0)
    g = float(gamma_greedy_upper(Km, 1000, SIGMA**2)[-1])
    th = RCGPTheory(64, 1.0, SIGMA, 1000, DELTA)
    Z = z_bound(th.L_fc, th.B, th.c, SIGMA)
    out["K64_T1000"] = {"gamma_T_upper": g, "Z": Z, "B_k_taken_as_B": th.B,
                        "thmA_width_C1": th.B + math.sqrt(2 * g + 2 * math.log(1 / DELTA)) + Z,
                        "rcgp_psi_width_Tc1": float(th.fc_width(1000, 1))}
    with open(os.path.join(OUT, "extras.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return out


if __name__ == "__main__":
    import pandas as pd
    if len(sys.argv) > 1 and sys.argv[1] == "extras":
        os.makedirs(OUT, exist_ok=True)
        print(json.dumps(extras(), indent=1))
        sys.exit(0)
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    seeds = range(30)
    jobs1 = [(p, T, n, s) for T in (1000, 10000) for n in (0, 1, 3) for p in POL1 for s in seeds]
    jobs2 = [(k, C, s, 300) for k in ("in_plateau", "e_eq_c", "huge") for C in (1, 4, 16) for s in seeds]
    with Pool(nproc) as pool:
        r1 = pool.map(run_lockout, jobs1, chunksize=4)
        r2 = pool.map(run_coverage, jobs2, chunksize=2)
    d1, d2 = pd.DataFrame(r1), pd.DataFrame(r2)
    d1.to_csv(os.path.join(OUT, "lockout_runs.csv"), index=False)
    d2.to_csv(os.path.join(OUT, "coverage_runs.csv"), index=False)
    cond = pd.DataFrame(lockout_condition_table())
    cond.to_csv(os.path.join(OUT, "lockout_condition.csv"), index=False)
    s1 = d1.groupby(["T", "n_corrupt", "policy"]).agg(mean_regret=("regret", "mean"), sd_regret=("regret", "std"),
                                                      mean_regret_over_T=("regret_over_T", "mean"),
                                                      max_pulls_opt=("pulls_opt", "max"),
                                                      min_pulls_opt=("pulls_opt", "min")).reset_index()
    s2 = d2.groupby(["kind", "C"]).agg(Z=("Z", "mean"), mean_sum_z=("sum_z", "mean"), max_ratio=("max_ratio", "max"),
                                       min_slack=("min_slack_z_bound", "min"),
                                       violations_z=("steps_violating_z_bound", "sum"),
                                       violations_Z=("steps_violating_Z_bound", "sum"),
                                       noise_event_rate=("noise_event", "mean")).reset_index()
    s1.to_csv(os.path.join(OUT, "lockout_summary.csv"), index=False)
    s2.to_csv(os.path.join(OUT, "coverage_summary.csv"), index=False)
    th = RCGPTheory(2, 1.0, SIGMA, 1000, DELTA)
    th64 = RCGPTheory(64, 1.0, SIGMA, 1000, DELTA)
    consts = {"K2_T1000": th.summary(), "K64_T1000": th64.summary(),
              "Z_K2_T1000": z_bound(th.L_fc, float(np.linalg.norm(F2)), th.c, SIGMA),
              "Z_K64_T1000_B=gp_sup": z_bound(th64.L_fc, th64.B, th64.c, SIGMA)}
    with open(os.path.join(OUT, "constants.json"), "w") as fh:
        json.dump(consts, fh, indent=1, default=float)
    extras()
    print(json.dumps({"lockout_runs": len(d1), "coverage_runs": len(d2), "elapsed_s": round(time.time() - t0)}))
