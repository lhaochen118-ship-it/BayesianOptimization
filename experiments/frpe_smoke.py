"""FRPE-RCGP Wave-1 smoke tests S0-S8 (handoff_v3/05_EXPERIMENT_EXECUTION_PLAN.md).
Usage: python experiments/frpe_smoke.py S2 [nproc]      (S0 needs RCGP_ROOT=<upstream checkout @68bd978> and torch)
Results: results/FRPE/<S#>/{config.json, raw_results.csv, aggregate_results.json, test_report.md, status.json}"""
from __future__ import annotations

import gc
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from bo_research.core.finite_gp import ArmPosterior, gamma_greedy_upper, kernel, make_arms, pimq_terms  # noqa: E402
from bo_research.corruption.freq_env import FiniteEnv, FreqQueryAdaptive, Logger, NoAdversary, stream  # noqa: E402
from bo_research.frpe import FRPERCGP, compute_pimq_constants  # noqa: E402
from bo_research.frpe.algorithm import plateau  # noqa: E402
from bo_research.frpe.design_schedule import rare_switching_design  # noqa: E402
from bo_research.frpe.p_imq_constants import best_shape, grid_certificate  # noqa: E402
from bo_research.frpe.replication_dilution import replication_dilution_bound, sharp_bound  # noqa: E402
from report_util import finalize  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "results", "FRPE")
SIGMA, DELTA, BK = 0.25, 0.1, 1.5
LBL = "EXPLORATORY (smoke)"


def out_dir(tid):
    d = os.path.join(ROOT, tid)
    os.makedirs(os.path.join(d, "figures"), exist_ok=True)
    return d


def save(tid, cfg, rows):
    d = out_dir(tid)
    with open(os.path.join(d, "config.json"), "w") as fh:
        json.dump(cfg, fh, indent=1, default=float)
    pd.DataFrame(rows).to_csv(os.path.join(d, "raw_results.csv"), index=False)


def rkhs_objective(K, rng, Bk=BK, m=None):
    """f = K alpha on a random anchor subset, rescaled to ||f||_k = Bk exactly (so |f| <= Bk sqrt(kappa))."""
    n = K.shape[0]
    m = m or max(4, n // 4)
    idx = rng.choice(n, m, replace=False)
    al = np.zeros(n)
    al[idx] = rng.standard_normal(m)
    nrm = math.sqrt(float(al @ K @ al))
    return K @ al * (Bk / nrm)


def consts(T):
    B = BK
    L = plateau(B, SIGMA, T, DELTA)
    c = best_shape(L, B, SIGMA)
    return compute_pimq_constants(L, B, c, SIGMA)


# ---------------------------------------------------------------------------------------------------------------
def S0():
    """Exact FRPE epoch posterior (precision-aggregated pseudo-observations) vs pinned upstream RobustConjugateGP."""
    import gpytorch
    import torch
    sys.path.insert(0, os.environ["RCGP_ROOT"])
    from rcgp.models.robust_gp import RobustConjugateGP
    from rcgp.weighting.plateau_imq import PlateauIMQ
    from bo_research.frpe.epoch_posterior import EpochPosterior
    torch.set_default_dtype(torch.float64)
    rows = []
    for seed in range(5):
        for regime in ("inside", "outside"):
            rng = np.random.default_rng([seed, 0 if regime == "inside" else 1])
            K, n, ls, L, c = 32, 1000, 0.1, 1.5, 0.4
            X = make_arms(1, K)
            Km = kernel(X, X, "rbf", ls)
            f = np.linalg.cholesky(Km + 1e-10 * np.eye(K)) @ rng.standard_normal(K) * 0.3
            arms = rng.integers(0, K, n)
            y = f[arms] + SIGMA * np.clip(rng.normal(size=n), -3, 3)
            if regime == "outside":
                k = rng.choice(n, 60, replace=False)
                y[k] += rng.choice([-1, 1], 60) * rng.uniform(2, 1e4, 60)
            lik = gpytorch.likelihoods.GaussianLikelihood()
            lik.noise = SIGMA**2
            cov = gpytorch.kernels.ScaleKernel(gpytorch.kernels.RBFKernel())
            cov.base_kernel.lengthscale = ls
            cov.outputscale = 1.0
            m = RobustConjugateGP(torch.tensor(X[arms]), torch.tensor(y), PlateauIMQ(plateau_width=L, c=c),
                                  likelihood=lik, mean_module=gpytorch.means.ZeroMean(), covar_module=cov,
                                  outcome_transform=None)
            m.eval()
            with torch.no_grad():
                post = m._compute_robust_posterior(torch.tensor(X))
            mu_up, var_up = post.mean.numpy(), post.covariance_matrix.diagonal().numpy() - 1e-6
            ep = EpochPosterior(Km, SIGMA**2, L, c)
            for a, yy in zip(arms, y):
                ep.add(int(a), float(yy))
            p = ep.posterior()
            _, v, ins, _ = pimq_terms(y, 0.0, L, c, SIGMA**2)
            rows.append({"seed": seed, "regime": regime, "n_obs": n, "n_outside_plateau": int((~ins).sum()),
                         "max_abs_mean_diff": float(np.abs(p.mu - mu_up).max()),
                         "max_abs_var_diff": float(np.abs(p.var() - var_up).max())})
    d = pd.DataFrame(rows)
    ok = bool((d.max_abs_mean_diff < 1e-6).all() and (d.max_abs_var_diff < 1e-9).all())
    save("S0", {"K": 32, "n": 1000, "L": 1.5, "c": 0.4, "sigma": SIGMA, "upstream": "EZZERG/RCGP@68bd978"}, rows)
    return finalize("FRPE/S0", "PASS" if ok else "FAIL",
                    "The FRPE epoch posterior (precision-aggregated P-IMQ pseudo-observations, 1000 repeated "
                    "observations on 32 arms) equals the pinned upstream RobustConjugateGP posterior.",
                    "CLEAN (inside) and FREQ gross outliers (outside, |c| up to 1e4)", 5, len(rows), 0,
                    "max |mean diff|, max |var diff| (upstream 1e-6 predictive jitter removed)",
                    "mean diff < 1e-6 and var diff < 1e-9 for every seed and regime",
                    ["Fixed hyperparameters, zero prior mean, no outcome transform (as in results/checks)."],
                    ["S1-S8"], {"max_mean_diff": float(d.max_abs_mean_diff.max()),
                                "max_var_diff": float(d.max_abs_var_diff.max())},
                    d.to_markdown(index=False), label=LBL)


def S1():
    rows, cert = [], []
    for T in (128, 256, 512, 1000, 10**4):
        k = consts(T)
        L, B, c, s = k.plateau, k.B, k.shape, SIGMA
        g = grid_certificate(L, B, c, s)
        cert.append({"T": T, "L": L, "c": c, **g, "Z_rep": k.Z_rep, "Z_old_TC0": (L + B + c + s * s / c) / s,
                     "sigmaA2_le_A1": s * k.A2 <= k.A1})
        for mult in (0.0, 1.0, 10.0, 1e3, 1e6):
            e = mult * c
            v = s * s * (1 + (e / c) ** 2)
            xi = L + B + e + 2 * s * s * e / (c * c + e * e)
            rows.append({"T": T, "e_over_c": mult, "xi_over_sqrt_v": xi / math.sqrt(v), "xi_over_v": xi / v,
                         "A1": k.A1, "A2": k.A2, "ok": xi / math.sqrt(v) <= k.A1 * (1 + 1e-12) and xi / v <= k.A2 * (1 + 1e-12)})
    d, cd = pd.DataFrame(rows), pd.DataFrame(cert)
    ok = bool(d.ok.all() and (cd.grid_max_A1_env <= cd.A1 * (1 + 1e-9)).all()
              and (cd.grid_max_A2_env <= cd.A2 * (1 + 1e-9)).all() and (cd.grid_max_A1_env >= cd.A1 * (1 - 1e-6)).all())
    save("S1", {"sigma": SIGMA, "B": BK, "delta": DELTA, "T": [128, 256, 512, 1000, 10000]}, rows)
    cd.to_csv(os.path.join(out_dir("S1"), "certificate.csv"), index=False)
    return finalize("FRPE/S1", "PASS" if ok else "FAIL",
                    "A1 = sqrt(a^2+c^2)/sigma and A2 = (a+sqrt(a^2+c^2))/(2 sigma^2), a = L+B+sigma^2/c, are the exact "
                    "suprema of the P-IMQ influence envelopes; sigma A2 <= A1, so Z_rep = sqrt(2) A1.",
                    "single corrupted observation, e in {0, c, 10c, 1e3 c, 1e6 c} + 2e5-point log grid on [1e-12c, 1e12c]",
                    0, len(rows) + len(cert), 0, "max over e of the envelopes vs closed form",
                    "closed form dominates every e (grid and listed points) and is attained to 1e-6",
                    ["The exact |xi| (with 2 sigma^2 e/(c^2+e^2)) is below the envelope (with sigma^2/c); both reported."],
                    ["S2"], {"certificate": cd.to_dict("records")},
                    "### Certificate\n\n" + cd.round(6).to_markdown(index=False) + "\n\n### Listed points\n\n"
                    + d.round(6).to_markdown(index=False), label=LBL)


# ---------------------------------------------------------------------------------------------------------------
def _s2_case(args):
    seed, n = args
    rng = np.random.default_rng([seed, n, 2])
    T = 512
    k = consts(T)
    L, B, c = k.plateau, k.B, k.shape
    N = L - B
    out = []
    Cs = sorted(set([0, 1, n // 2, (n + 1) // 2, n] + rng.integers(0, n + 1, 4).tolist()))
    for C in Cs:
        for mode in ("in_plateau", "argmax_A1", "argmax_A2", "mixed", "huge"):
            f = rng.choice([-B, B, rng.uniform(-B, B)])
            eps = rng.uniform(-N, N, n - C)                       # clean event: |eps| <= N
            eps[: min(2, eps.size)] = np.sign(rng.standard_normal(min(2, eps.size))) * N  # plateau edge
            a = L + B + SIGMA**2 / c
            s = math.hypot(a, c)
            if mode == "in_plateau":
                ycor = -np.sign(f) * L * np.ones(C) if f != 0 else -L * np.ones(C)
            elif mode == "argmax_A1":
                ycor = -np.sign(f + 1e-300) * (L + c * c / a) * np.ones(C)
            elif mode == "argmax_A2":
                ycor = -np.sign(f + 1e-300) * (L + s - a) * np.ones(C)
            elif mode == "huge":
                ycor = rng.choice([-1, 1], C) * (L + 10 ** rng.uniform(2, 8, C))
            else:
                ycor = rng.choice([-1, 1], C) * (L + rng.exponential(c, C) * rng.choice([0, 1, 10], C))
            y = np.concatenate([f + eps, ycor])
            yt, v, ins, _ = pimq_terms(y, 0.0, L, c, SIGMA**2)
            assert np.all(ins[: n - C]), "clean observation outside the plateau on the clean event"
            S = float((1 / v).sum())
            cbar_norm = abs(float(((yt[n - C:] - f) / v[n - C:]).sum())) / math.sqrt(S)
            bound = replication_dilution_bound(n, C, k.A1, k.A2, SIGMA)
            sb = sharp_bound(n, C, k.A1, k.A2, SIGMA)
            out.append({"seed": seed, "n": n, "C": C, "mode": mode, "stat": cbar_norm, "bound": bound,
                        "sharp_bound": sb, "violation": cbar_norm > bound * (1 + 1e-12),
                        "sharp_violation": cbar_norm > sb * (1 + 1e-12), "ratio": cbar_norm / bound if bound > 0 else 0.0})
    return out


def S2(nproc=4):
    jobs = [(s, n) for s in range(10) for n in range(1, 129)]
    with Pool(nproc) as p:
        rows = [r for rr in p.map(_s2_case, jobs, chunksize=16) for r in rr]
    d = pd.DataFrame(rows)
    nviol, nsharp = int(d.violation.sum()), int(d.sharp_violation.sum())
    allc = int((d.C == d.n).sum())
    ok = nviol == 0 and len(d) >= 10000 and allc > 0
    save("S2", {"n": "1..128", "seeds": 10, "T_for_constants": 512, "modes": ["in_plateau", "argmax_A1", "argmax_A2",
                                                                              "mixed", "huge"]}, rows)
    agg = d.groupby("mode").agg(cases=("stat", "size"), max_ratio=("ratio", "max"), violations=("violation", "sum"),
                                sharp_violations=("sharp_violation", "sum")).reset_index()
    return finalize("FRPE/S2", "PASS" if ok else "FAIL",
                    "Replication-Dilution: |cbar_x|/sqrt(vbar_x) <= Z_rep C_x/sqrt(n_x) for all n_x, C_x (incl. C_x = 0, "
                    "C_x = n_x, n_x = 1), heterogeneous corruption values, on the clean event |eps| <= N.",
                    "FREQ, one arm; corrupted values in-plateau, at the two envelope maximisers, mixed, huge (1e2..1e8)",
                    10, len(d), 0, "max stat/bound", "zero violations over >= 10,000 cases including all-corrupted",
                    ["Clean noise drawn uniformly inside the clean event (|eps| <= N), plus plateau-edge values; the "
                     "lemma is deterministic given the clean event, so the noise law is irrelevant."],
                    ["S3-S8"], {"cases": len(d), "violations": nviol, "sharp_violations": nsharp,
                                "all_corrupted_cases": allc, "max_ratio": float(d.ratio.max())},
                    agg.to_markdown(index=False), label=LBL)


def S3():
    rows = []
    rng = np.random.default_rng(3)
    for batch in range(1000):
        K = int(rng.choice([8, 32, 64]))
        X = make_arms(1, K)
        Km = kernel(X, X, "rbf", 0.15)
        n = int(rng.integers(5, 200))
        arms = rng.integers(0, K, n)
        yt = rng.normal(size=n) * rng.choice([1, 100], n)
        v = SIGMA**2 * (1 + rng.exponential(5, n) ** 2 * rng.integers(0, 2, n))
        p1 = ArmPosterior(Km, refresh=10**9)
        for a, y_, vv in zip(arms, yt, v):
            p1.add(int(a), float(y_), float(vv))
        p2 = ArmPosterior(Km)
        p2.set_stats(np.bincount(arms, 1 / v, K), np.bincount(arms, yt / v, K), n)
        rows.append({"batch": batch, "K": K, "n": n, "mean_err": float(np.abs(p1.mu - p2.mu).max()),
                     "cov_err": float(np.abs(p1.S - p2.S).max())})
    d = pd.DataFrame(rows)
    ok = bool((d.mean_err <= 1e-9).all() and (d.cov_err <= 1e-9).all())
    save("S3", {"batches": 1000}, rows)
    return finalize("FRPE/S3", "PASS" if ok else "FAIL",
                    "Individual sequential conditioning on (ytilde_i, v_i) equals the grouped precision-aggregated "
                    "posterior (a_x = sum 1/v_i, b_x = sum ytilde_i/v_i).", "heterogeneous v (1x to ~1e3x sigma^2)",
                    1, len(d), 0, "max abs error of mean and covariance", "<= 1e-9 for all 1000 batches",
                    ["Values up to 100 in magnitude; rank-1 path without periodic refresh."], ["S4"],
                    {"max_mean_err": float(d.mean_err.max()), "max_cov_err": float(d.cov_err.max())},
                    d.describe().round(12).to_markdown(), label=LBL)


# ---------------------------------------------------------------------------------------------------------------
def _run_frpe(K, f, T, seed, adv, C_cap, **kw):
    pol = FRPERCGP(K, SIGMA, T, stream(seed, 44), DELTA, Bk=BK, C_cap=C_cap, **kw)
    env = FiniteEnv(f, SIGMA, T, adv, stream(seed, 22))
    for t in range(1, T + 1):
        i = pol.select(t)
        pol.observe(i, env.query(t, i))
    env.check_model()
    return pol, env


def _s4(args):
    K, seed = args
    rng = stream(seed, 11)
    X = make_arms(1, K)
    Km = kernel(X, X, "rbf", 0.2)
    f = rkhs_objective(Km, rng)
    T = 512
    pol, env = _run_frpe(Km, f, T, seed, NoAdversary(), 0)
    out = []
    for e in pol.epochs:
        r = np.abs(e["mu"] - f) / np.maximum(e["sd"], 1e-300)
        out.append({"K": K, "seed": seed, "h": e["h"], "max_ratio_all_arms": float(r.max()), "beta": e["beta"],
                    "covered": bool(r.max() <= e["beta"])})
    return out


def S4(nproc=4):
    with Pool(nproc) as p:
        rows = [r for rr in p.map(_s4, [(K, s) for K in (32, 64) for s in range(30)]) for r in rr]
    d = pd.DataFrame(rows)
    runs = d.groupby(["K", "seed"]).covered.all()
    miss = float(1 - runs.mean())
    ok = miss <= DELTA
    save("S4", {"K": [32, 64], "T": 512, "seeds": 30, "kernel": "rbf 0.2", "Bk": BK, "sigma": SIGMA}, rows)
    return finalize("FRPE/S4", "PASS" if ok else "FAIL",
                    "Clean epoch-wise confidence |mu_h - f| <= beta_h sd_h holds simultaneously over all arms and epochs "
                    "in at least 1 - delta of runs (adaptive-across-epoch design).", "CLEAN", 30, int(runs.size), 0,
                    "fraction of runs with any uncovered (arm, epoch)", f"<= delta = {DELTA}",
                    ["beta_h uses the computable design log det (>= clean log det)."], ["S5-S8"],
                    {"runs": int(runs.size), "miss_rate": miss, "max_ratio_over_beta": float((d.max_ratio_all_arms / d.beta).max())},
                    d.groupby("K").agg(max_ratio=("max_ratio_all_arms", "max"), mean_beta=("beta", "mean"),
                                       epochs=("h", "size")).to_markdown(), label=LBL)


def _s56(args):
    ratio, n, C, seed = args
    rng = np.random.default_rng([seed, n, C, int(ratio * 1000) % 10**9])
    T = 512
    k = consts(T)
    L, B, c = k.plateau, k.B, k.shape
    f = B * rng.uniform(0.5, 1.0)
    eps = np.clip(rng.standard_normal(n - C) * SIGMA, -(L - B), L - B)
    ycor = f - ratio * L * np.ones(C) if ratio < 1 else -ratio * L * np.ones(C)   # in-plateau shift / far outlier
    y = np.concatenate([f + eps, ycor])
    yt, v, ins, _ = pimq_terms(y, 0.0, L, c, SIGMA**2)
    S = float((1 / v).sum())
    stat = abs(float(((yt[n - C:] - f) / v[n - C:]).sum())) / math.sqrt(S)
    ok = bool(np.all(np.isfinite(yt)) and np.all(np.isfinite(v)))
    return {"ratio": ratio, "n": n, "C": C, "seed": seed, "stat": stat,
            "bound": replication_dilution_bound(n, C, k.A1, k.A2, SIGMA), "finite": ok,
            "C_over_sqrt_n": C / math.sqrt(n)}


def S5(nproc=4, ratios=(0.1, 0.5, 0.9), tid="S5"):
    jobs = [(r, n, C, s) for r in ratios for n in (1, 2, 4, 8, 16, 32, 64) for C in (1, 2, 4) if C <= n
            for s in range(20)]
    with Pool(nproc) as p:
        rows = p.map(_s56, jobs, chunksize=32)
    d = pd.DataFrame(rows)
    d["within"] = d.stat <= d.bound * (1 + 1e-12)
    fits = []
    for (r, C), g in d[d.n >= 2 * d.C].groupby(["ratio", "C"]):
        gg = g.groupby("n").stat.mean()
        sl = float(np.polyfit(np.log(gg.index.values), np.log(gg.values + 1e-300), 1)[0]) if len(gg) >= 3 else float("nan")
        fits.append({"ratio": r, "C": C, "loglog_slope_vs_n": sl})
    fd = pd.DataFrame(fits)
    if tid == "S5":
        ok = bool(d.within.all() and (fd.loglog_slope_vs_n.between(-0.75, -0.25)).all())
        hyp = ("In-plateau corruption: the normalised aggregate bias |cbar|/sqrt(vbar) follows the C/sqrt(n) envelope "
               "(log-log slope in n between -0.75 and -0.25 for fixed C, n >= 2C).")
        rule = "zero envelope violations and slope in [-0.75, -0.25] for every (a/L, C)"
    else:
        ok = bool(d.within.all() and d.finite.all())
        hyp = "Far outliers (a/L >= 2): no silent numerical failure; influence within the envelope and far below it."
        rule = "all values finite and zero envelope violations"
    save(tid, {"ratios": list(ratios), "n": [1, 2, 4, 8, 16, 32, 64], "C": [1, 2, 4], "seeds": 20}, rows)
    fd.to_csv(os.path.join(out_dir(tid), "slopes.csv"), index=False)
    agg = d.groupby(["ratio", "C"]).agg(max_stat_over_bound=("stat", lambda s: float((s / d.loc[s.index, "bound"]).max())),
                                        violations=("within", lambda s: int((~s).sum()))).reset_index()
    return finalize(f"FRPE/{tid}", "PASS" if ok else "FAIL", hyp, "FREQ, one arm, C corrupted out of n",
                    20, len(d), 0, "stat vs Z_rep C/sqrt(n); log-log slope", rule,
                    ["Single-arm aggregate (the lemma's object); the bandit-level effect is in F2/F3."], ["F1-F3"],
                    {"violations": int((~d.within).sum()), "slopes": fd.to_dict("records")},
                    agg.round(4).to_markdown(index=False) + "\n\n" + fd.round(3).to_markdown(index=False), label=LBL)


def S6(nproc=4):
    return S5(nproc, ratios=(2.0, 10.0, 1e2, 1e4, 1e8), tid="S6")


def _s7(args):
    K, eta, seed, scramble = args
    rng = stream(seed, 11)
    X = make_arms(1, K)
    Km = kernel(X, X, "rbf", 0.2)
    f = rkhs_objective(Km, rng)
    T = 512
    pol = FRPERCGP(Km, SIGMA, T, stream(seed, 44), DELTA, Bk=BK, C_cap=2, eta=eta)
    env = FiniteEnv(f, SIGMA, T, FreqQueryAdaptive(budget=2, magnitude=1.0), stream(seed, 22))
    plans, prev_active = [], set(range(K))
    for t in range(1, T + 1):
        if pol.queue is not None and pol.pos == 0:
            plans.append((pol.h, tuple(pol.queue)))
        i = pol.select(t)
        y = env.query(t, i)
        if scramble and pol.queue is not None:
            y = y + 7.0 * math.sin(t)          # perturb current-epoch rewards only after the plan is fixed
        pol.observe(i, y)
    out = []
    g = gamma_greedy_upper(Km, T, SIGMA**2)
    for e in pol.epochs:
        l = e["l"]
        out.append({"K": K, "eta": eta, "seed": seed, "scramble": scramble, "h": e["h"], "n_min": e["n_min"],
                    "n_min_ok": e["n_min"] >= max(1, math.ceil(l * pol.psi - 1e-12)),
                    "switch_ok": e["switches"] <= 2 * g[l] / math.log(eta) + 1e-9,
                    "distinct_ok": e["n_distinct"] <= e["switches"] + 1,
                    "len_ok": e["epoch_len"] <= l * (1 + e["n_distinct"] * pol.psi) + e["n_distinct"],
                    "nested_ok": e["active_after"] <= e["active_before"]})
    return out, plans


def S7(nproc=4):
    jobs = [(K, eta, s, sc) for K in (32, 64) for eta in (1.5, 2.0) for s in range(5) for sc in (False, True)]
    with Pool(nproc) as p:
        res = p.map(_s7, jobs)
    rows = [r for rr, _ in res for r in rr]
    d = pd.DataFrame(rows)
    # within-epoch design independence: an epoch's plan is a function of the history BEFORE the epoch only;
    # compare the FIRST epoch plan after any perturbation: plans of epoch 0 must coincide, and every plan in the
    # scrambled run must equal the plan recomputed from its own pre-epoch active set (checked by construction)
    same0 = all(res[2 * j][1][0] == res[2 * j + 1][1][0] for j in range(len(jobs) // 2))
    ok = bool(d[[c for c in d.columns if c.endswith("_ok")]].all().all() and same0)
    save("S7", {"K": [32, 64], "eta": [1.5, 2.0], "seeds": 5, "T": 512}, rows)
    return finalize("FRPE/S7", "PASS" if ok else "FAIL",
                    "Rare-switching invariants: n_min >= ceil(l psi); switches <= 2 gamma_l/ln eta; distinct <= switches+1; "
                    "epoch length <= l(1+|S|psi)+|S|; nested active sets; epoch plan fixed before its rewards.",
                    "CLEAN/FREQ (query-adaptive, C=2)", 5, len(jobs), 0, "invariant checks", "all hold",
                    ["Plan independence is enforced by construction (plan computed at epoch start, observe() asserts "
                     "the planned arm); the scramble run perturbs current-epoch rewards."], ["F1"],
                    {"all_invariants": ok, "epoch_records": len(d)},
                    d.drop(columns=["seed", "h"]).groupby(["K", "eta", "scramble"]).all().to_markdown(), label=LBL)


def _s8(seed):
    K, T = 32, 128
    rng = stream(seed, 11)
    X = make_arms(1, K)
    Km = kernel(X, X, "rbf", 0.2)
    f = rkhs_objective(Km, rng)
    trajs = []
    for scramble in (False, True, False):
        pol = FRPERCGP(Km, SIGMA, T, stream(seed, 44), DELTA, Bk=BK, C_cap=2)
        env = FiniteEnv(f, SIGMA, T, FreqQueryAdaptive(budget=2, magnitude=2.0), stream(seed, 22))
        for t in range(1, T + 1):
            i = pol.select(t)
            y = env.query(t, i)
            if scramble:
                env.logger.rows[-1].update(f=1e9, eps=-1e9, c=123.0, corrupted=not env.logger.rows[-1]["corrupted"])
            pol.observe(i, y)
        trajs.append(env.logger.column("arm"))
    seen, stack, reach = set(), [pol], False
    while stack:
        o = stack.pop()
        if id(o) in seen:
            continue
        seen.add(id(o))
        if isinstance(o, (Logger, FiniteEnv)):
            reach = True
        if isinstance(o, (np.ndarray, str, bytes, int, float, np.random.Generator)):
            continue
        stack.extend(gc.get_referents(o))
    return {"seed": seed, "identical": bool(np.array_equal(trajs[0], trajs[1]) and np.array_equal(trajs[0], trajs[2])),
            "logger_reachable": reach}


def S8(nproc=4):
    rows = [_s8(s) for s in range(5)]
    d = pd.DataFrame(rows)
    ok = bool(d.identical.all() and not d.logger_reachable.any())
    save("S8", {"K": 32, "T": 128, "seeds": 5}, rows)
    return finalize("FRPE/S8", "PASS" if ok else "FAIL",
                    "FRPE trajectories are bit-identical when logger metadata (clean value, noise, mask, c) is scrambled, "
                    "and no Logger/FiniteEnv is reachable from the policy object graph.", "FREQ query-adaptive C=2",
                    5, len(d), 0, "trajectory identity, reachability", "identical and unreachable for every seed",
                    [], ["F1"], {"identical": bool(d.identical.all()), "reachable": bool(d.logger_reachable.any())},
                    d.to_markdown(index=False), label=LBL)


if __name__ == "__main__":
    tid = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    t0 = time.time()
    fn = globals()[tid]
    st = fn(nproc) if fn.__code__.co_argcount else fn()
    print(json.dumps({"test": tid, "elapsed_s": round(time.time() - t0, 1)}))
