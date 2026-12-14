"""Shared harness for branch-A experiments (finite arms).  Instrumented runs: the EXPERIMENTER (not the policy)
compares the policy's confidence bands and candidate sets with the true f to measure coverage, optimum retention
and per-layer corruption exposure.  Policies only ever see (arm, y)."""
from __future__ import annotations

import functools
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bo_research.baselines.finite_policies import GPTS, GPUCB, RGPPE  # noqa: E402
from bo_research.budget_free.algorithm import A2RCGPUCB, FCRCGPUCB, ms_frcgp  # noqa: E402
from bo_research.budget_free.fast_slow import FSAlg1, fs_alg3  # noqa: E402
from bo_research.budget_free.layered import LayeredElimination  # noqa: E402
from bo_research.budget_free.rcgp_theory_config import RCGPTheory  # noqa: E402
from bo_research.core.finite_gp import gamma_greedy_upper, kernel, make_arms  # noqa: E402
from bo_research.corruption.freq_env import (ADVERSARIES, FiniteEnv, TAG_ADVERSARY, TAG_NOISE, TAG_OBJECTIVE,  # noqa: E402
                                             TAG_POLICY, detection_metrics, regret_metrics, stream)

SIGMA, DELTA = 0.25, 0.1
LS = {1: 0.1, 2: 0.2, 4: 0.35}


def problem(seed, d=1, K=64, kind="rbf", ls=None, objective="gp", true_kind=None, B=2.0, n_centres=8):
    """Arms, model kernel matrix and clean objective f, all from the OBJECTIVE stream of `seed`.
    objective="gp": f ~ GP(0, k_true) on the arms (RCGP-UCB Case 1).
    objective="rkhs": f = sum_j alpha_j k(., z_j) rescaled to ||f||_k = B exactly (Fast-Slow setting)."""
    rng = stream(seed, TAG_OBJECTIVE)
    ls = ls or LS[d]
    X = make_arms(d, K, rng)
    Km = kernel(X, X, kind, ls)
    Kt = kernel(X, X, true_kind or kind, ls)
    if objective == "gp":
        w, V = np.linalg.eigh(Kt)
        f = V @ (np.sqrt(np.clip(w, 0, None)) * rng.standard_normal(K))
    else:
        J = rng.choice(K, n_centres, replace=False)
        a = rng.standard_normal(n_centres)
        a *= B / math.sqrt(a @ Km[np.ix_(J, J)] @ a)
        f = Km[:, J] @ a
    return X, Km, f


@functools.lru_cache(maxsize=64)
def theory(K, kappa, T, delta=DELTA, sigma=SIGMA):
    return RCGPTheory(K, kappa, sigma, T, delta)


_GAMMA = {}


def gamma_for(Km, T, lam):
    key = (Km.shape[0], float(Km[0, 1]), float(Km[0, -1]), T, lam)
    if key not in _GAMMA:
        _GAMMA[key] = gamma_greedy_upper(Km, T, lam)
    return _GAMMA[key]


def make_policy(name, Km, T, seed, Tc=0, A=0.0, B=2.0, C_add=0.0, set_update="intersect"):
    rng = stream(seed, TAG_POLICY)
    K = Km.shape[0]
    th = theory(K, float(np.max(np.diag(Km))), T)
    if name == "GP-UCB":
        return GPUCB(Km, SIGMA, T, rng, DELTA)
    if name == "GP-UCB[d/3]":   # beta_t = beta'_t(delta/3): the GP-UCB that FC[0] must reproduce exactly
        return GPUCB(Km, SIGMA, T, rng, DELTA / 3)
    if name == "GP-UCB{u}":
        return GPUCB(Km, SIGMA, T, rng, DELTA, schedule="upstream")
    if name == "FC{u}[0]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc_mode="zero", schedule="upstream")
    if name == "FC{u}[count]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc_mode="plateau_count", schedule="upstream")
    if name == "FC{u}[oracle]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc=Tc, Tc_mode="oracle", schedule="upstream")
    if name == "MS-FRCGP{u}":
        return ms_frcgp(Km, SIGMA, T, rng, DELTA, set_update=set_update, schedule="upstream")
    if name == "GP-TS":
        return GPTS(Km, SIGMA, T, rng, DELTA)
    if name == "FC[oracle]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc=Tc, Tc_mode="oracle")
    if name == "FC[0]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc_mode="zero")
    if name == "FC[count]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc_mode="plateau_count")
    if name == "A2[oracle]":
        return A2RCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc=Tc, Tc_mode="oracle")
    if name == "A2[0]":
        return A2RCGPUCB(Km, SIGMA, T, rng, DELTA, th, Tc_mode="zero")
    if name == "MS-FRCGP":
        return ms_frcgp(Km, SIGMA, T, rng, DELTA, set_update=set_update, keep_masks=False)
    if name == "RGP-PE[oracle]":
        return RGPPE(Km, SIGMA, T, rng, DELTA, C=Tc * A if C_add == 0 else C_add)
    if name == "FS-Alg3":
        return fs_alg3(Km, SIGMA, T, rng, DELTA, B=B, B0=B * math.sqrt(float(Km[0, 0])), lam=1.0,
                       gamma=gamma_for(Km, T, 1.0), set_update=set_update)
    if name == "FS-Alg1[oracle]":
        return FSAlg1(Km, SIGMA, T, rng, DELTA, B=B, C=C_add, lam=1.0, gamma=gamma_for(Km, T, 1.0))
    if name == "GP-UCB[FS-beta]":
        return FSAlg1(Km, SIGMA, T, rng, DELTA, B=B, C=0.0, lam=1.0, gamma=gamma_for(Km, T, 1.0))
    raise ValueError(name)


ORACLE = {"FC[oracle]", "A2[oracle]", "RGP-PE[oracle]", "FS-Alg1[oracle]", "FC{u}[oracle]"}


def make_adversary(adv, seed, budget, magnitude, T):
    cls = ADVERSARIES[adv]
    return cls(budget=budget, magnitude=magnitude, rng=stream(seed, TAG_ADVERSARY), T=T)


def instrumented_run(pol, f, T, seed, adv, budget, magnitude, layer_budgets=None, uc_coverage=False):
    """Run one policy; returns metrics and experimenter-side diagnostics.
    uc_coverage: also track the E_conf event of RCGP-UCB on the UNCORRUPTED subsequence,
    |f - mu_uc| <= sqrt(beta'_{t+1}(delta/3)) sigma_uc for all arms and rounds (Case-1 constant)."""
    from bo_research.core.finite_gp import ArmPosterior
    uc = None
    if uc_coverage:
        Kfull = pol.Kmat
        uc = ArmPosterior(Kfull)
        th_uc = theory(Kfull.shape[0], float(np.max(np.diag(Kfull))), T)
        uc_all, uc_steps = True, 0
    env = FiniteEnv(f, SIGMA, T, make_adversary(adv, seed, budget, magnitude, T), stream(seed, TAG_NOISE))
    needs_pi = adv == "add_dist_aware"
    xstar = int(np.argmax(f))
    layered = isinstance(pol, LayeredElimination)
    single_bound = hasattr(pol, "bound") and not layered
    cov_steps = 0
    cov_all = True
    if layered:
        nL = pol.nL
        lay_cov = np.ones(nL, bool)
        lay_keep = np.ones(nL, bool)
        lay_abs_c = np.zeros(nL)
        lay_ncorr = np.zeros(nL, int)
        lay_nobs = np.zeros(nL, int)
        nest_ok = True
        mono_ok = True
        prevM = pol.M.copy()
        layer_seq = []
    t0 = time.perf_counter()
    for t in range(1, T + 1):
        pi = pol.action_distribution(t) if needs_pi else None
        i = int(pol.select(t))
        y = env.query(t, i, pi)
        pol.observe(i, y)
        c = env.logger.rows[-1]["c"]
        if uc is not None:
            if c == 0.0:
                uc.add(i, y, SIGMA**2)
            if t < T:
                okuc = bool(np.all(np.abs(f - uc.mu) <= np.sqrt(th_uc.beta_prime(t + 1)) * uc.sd() + 1e-9))
                uc_all &= okuc
                uc_steps += okuc
        if single_bound and t < T:
            mu, hw = pol.bound(t + 1)
            ok = bool(np.all(np.abs(f - mu) <= hw + 1e-9))
            cov_steps += ok
            cov_all &= ok
        if layered:
            l, used, upd, fail = pol._cur
            layer_seq.append((l, used, upd))
            if upd:
                lay_abs_c[l] += abs(c)
                lay_ncorr[l] += c != 0
                lay_nobs[l] += 1
                lay_cov[l] &= bool(np.all((pol.lcb_1[l] <= f + 1e-9) & (f <= pol.ucb_1[l] + 1e-9)))
            lay_keep &= pol.M[:, xstar]
            M = pol.M
            nest_ok &= not np.any(M[:-1] & ~M[1:])
            mono_ok &= not np.any(M & ~prevM)
            prevM = M.copy()
    wall = time.perf_counter() - t0
    env.check_model()
    lg = env.logger
    fx, corr = lg.column("f"), lg.column("corrupted")
    row = regret_metrics(f, fx)
    row.update({"policy": pol.name, "corruptions_used": int(corr.sum()),
                "abs_corruption_total": float(np.abs(lg.column("c")).sum()),
                "policy_failures": int(getattr(pol, "failures", 0)), "wall_s": wall,
                "x_star_queries": int((lg.column("arm") == xstar).sum())})
    if uc is not None:
        row.update({"uc_econf_all_steps": bool(uc_all), "uc_econf_step_frac": uc_steps / max(T - 1, 1)})
    if single_bound:
        row.update({"coverage_all_steps": bool(cov_all), "coverage_step_frac": cov_steps / max(T - 1, 1)})
    model = getattr(pol, "model", None)
    if model is not None and hasattr(model, "flags") and len(model.flags) == T:
        dm = detection_metrics(np.array(model.flags), corr)
        row.update({f"det_{k}": v for k, v in dm.items()})
        row["Tc_hat_final"] = int(np.sum(model.flags))
        mu = model.post.mu
        row["rec_simple_regret"] = float(f.max() - f[int(np.argmax(mu))])
    elif hasattr(pol, "post"):
        row["rec_simple_regret"] = float(f.max() - f[int(np.argmax(pol.post.mu))])
    if layered:
        lb = layer_budgets if layer_budgets is not None else getattr(pol, "m", [2 ** (l + 1) for l in range(nL)])
        robust = np.array([m >= budget for m in lb])
        row.update({"fallbacks": int(pol.fallbacks), "nest_ok": bool(nest_ok), "monotone_ok": bool(mono_ok),
                    "robust_layers": int(robust.sum()),
                    "robust_cov_all": bool(lay_cov[robust].all()) if robust.any() else None,
                    "robust_keep_xstar": bool(lay_keep[robust].all()) if robust.any() else None,
                    "first_robust_layer": int(np.argmax(robust)) + 1 if robust.any() else None,
                    "frl_keep_xstar": bool(lay_keep[int(np.argmax(robust))]) if robust.any() else None,
                    "frl_cov_all": bool(lay_cov[int(np.argmax(robust))]) if robust.any() else None,
                    "frl_abs_corruption": float(lay_abs_c[int(np.argmax(robust))]) if robust.any() else None,
                    "frl_n_corrupted": int(lay_ncorr[int(np.argmax(robust))]) if robust.any() else None,
                    "frl_nobs": int(lay_nobs[int(np.argmax(robust))]) if robust.any() else None,
                    "all_layers_keep_xstar": bool(lay_keep.all()),
                    "layer_nobs": lay_nobs.tolist(), "layer_ncorr": lay_ncorr.tolist(),
                    "layer_abs_c": [round(float(v), 6) for v in lay_abs_c],
                    "layer_cov": lay_cov.tolist(), "layer_keep_xstar": lay_keep.tolist(),
                    "final_M_sizes": pol.M.sum(1).tolist()})
    return row, lg


def to_csv(path, rows):
    import csv
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in keys})
