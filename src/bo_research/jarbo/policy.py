"""Sequential BO loop for J5: baselines + JARBO variants, strict policy/logger separation.

All methods share: Sobol init (protocol n_init), the same acquisition optimiser (512 Sobol raw samples +
64 incumbent perturbations, top-10 refined by 30 projected Adam steps), and the upstream theory beta schedule
sqrt_beta_t = max(1, 1.7*sqrt(2 log(t+2))) (upstream TheoryGuidedScheduler; "beta" there multiplies std).
Methods (ORACLE = uses logger-only clean labels; diagnostic only):
  gp_ucb            standard GP (upstream create_gp_model)                         [B-GP, J5-0]
  rcgp_ucb          RCGP, upstream forrester config                                [B-RCGP-S]
  rcgp_adaptive     RCGP, sqrt_beta + sqrt(#outside plateau)  (upstream RCGPScheduler, scale 1)  [B-RCGP-A]
  a2rcgp            upstream A2RCGP config                                         [B-A2]
  jarbo_oracle_clean  mu_R + (sqrt_beta + lam*I) * sigma_U,  I, U oracle            [J5-1, ORACLE]
  jarbo_oracle_rcgp   mu_R + (sqrt_beta + lam*I) * sigma_R,  I oracle               [J5-2, ORACLE]
  jarbo_loo           mu_R + (sqrt_beta + lam*I_loo) * sigma_Uloo                   [J5-3]
  jarbo_rw            mu_R + (sqrt_beta + lam*I_rw) * sigma_Urw                     [J5-4]
  jarbo_count         mu_R + (sqrt_beta + lam*C_hat) * sigma_R                      [J5-5]
  jarbo_pw            mu_R + sqrt_beta*sigma_R + lam*I_rw*geo_rw(x)                 [redesign after J2/J3]
  trimmed_ucb         mu_Urw + sqrt_beta*sigma_Urw  (drop RCGP-flagged points)      [redesign competitor]
"""
from __future__ import annotations

import copy
import math
import time

import torch
from torch.quasirandom import SobolEngine

from ..core.gp import FixedGP, KernelParams
from ..core.linalg import chol_solve, safe_cholesky

torch.set_default_dtype(torch.float64)
ORACLE = {"jarbo_oracle_clean", "jarbo_oracle_rcgp"}
A2RCGP_KWARGS = {
    "inner_param_handling_dict": {"plateau_width": {"method": "manual", "value": 1.5}, "c": {"method": "empirical_std"},
                                  "sigma": {"method": "fit"}, "mean": {"method": "fit"}},
    "outer_param_handling_dict": {"plateau_width": {"method": "manual", "value": 1.5}, "c": {"method": "empirical_std"},
                                  "sigma": {"method": "fit"}, "mean": {"method": "fit"}},
    "fitting_objective_type": "wloo-cv", "optimizer_type": "lbfgs", "standardize": True, "verbose": False,
}


def sqrt_beta(t):
    return max(1.0, 1.7 * math.sqrt(2 * math.log(t + 2)))


def n_init_rule(d):
    return min(20, max(5, 2 * d + 1))


def _gp_fixed(X, y, log):
    """MLL-fitted GP (no outcome transform) exported to a differentiable FixedGP."""
    from botorch.models import SingleTaskGP
    from botorch.fit import fit_gpytorch_mll
    from gpytorch.mlls import ExactMarginalLogLikelihood
    m = SingleTaskGP(X, y[:, None])
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    except Exception as e:
        log.append({"event": "fit_failed", "n": len(y), "err": repr(e)[:120]})
    k = m.covar_module
    base = k.base_kernel if hasattr(k, "base_kernel") else k
    os_ = float(k.outputscale) if hasattr(k, "outputscale") else 1.0
    kind = "matern52" if "Matern" in type(base).__name__ else "rbf"
    kp = KernelParams(base.lengthscale.detach().reshape(-1), os_, kind)
    return FixedGP(X, y, kp, float(m.likelihood.noise), float(m.mean_module.constant)), kp, float(m.likelihood.noise), float(m.mean_module.constant)


def _influence(X, y, sus, kp, nv, mc):
    """Return (I, geo_fn) for suspected set `sus` with hyperparameters (kp, nv, mc) fitted on ~sus."""
    if sus.sum() == 0:
        return 0.0, None
    gpU = FixedGP(X[~sus], y[~sus], kp, nv, mc)
    Xc = X[sus]
    S = gpU.cov(Xc, Xc) + nv * torch.eye(Xc.shape[0])
    L = safe_cholesky(S)
    g = y[sus] - gpU.mean(Xc)
    I = float(torch.sqrt(g @ chol_solve(L, g)))

    def geo(Xq):
        u = gpU.cov(Xc, Xq)
        return torch.sqrt((u * chol_solve(L, u)).sum(0).clamp_min(1e-30))
    return I, geo


def _post(model, Xq):
    p = model.posterior(Xq)
    return p.mean.reshape(-1), p.variance.reshape(-1).clamp_min(1e-18).sqrt()


def optimise(acq, d, gen, incumbent):
    raw = SobolEngine(d, scramble=True, seed=int(torch.randint(1 << 30, (1,), generator=gen))).draw(512).double()
    raw = torch.cat([raw, (incumbent + 0.05 * torch.randn(64, d, generator=gen)).clamp(0, 1)])
    with torch.no_grad():
        v = acq(raw)
    x = raw[torch.topk(v, 10).indices].clone().requires_grad_(True)
    opt = torch.optim.Adam([x], lr=0.01)
    for _ in range(30):
        opt.zero_grad()
        (-acq(x).sum()).backward()
        opt.step()
        with torch.no_grad():
            x.clamp_(0, 1)
    with torch.no_grad():
        vals = acq(x)
        cand = torch.cat([x.detach(), raw[torch.argmax(v)][None]])
        cv = torch.cat([vals, v.max()[None]])
    return cand[torch.argmax(cv)].detach()


def run_sequential(objective, method, T, seed, corruption, lam=1.0, fit_rcgp=None, outliers=None):
    """corruption(t, x, clean_y, history) -> (observed_y, metadata).  Returns logger rows + diagnostics."""
    from bo_framework.models.factory import create_gp_model, create_a2rcgp_model
    d = objective.d
    gen = torch.Generator().manual_seed(seed * 7919 + 1)
    log, rows = [], []
    X = SobolEngine(d, scramble=True, seed=seed).draw(n_init_rule(d)).double()
    Y = torch.empty(0)
    hidden = []  # logger-only: corruption mask
    for i in range(X.shape[0]):
        cy = float(objective.evaluate(X[i][None])[0])
        oy, meta = corruption(i, X[i], cy, rows)
        Y = torch.cat([Y, torch.tensor([oy])]); hidden.append(bool(meta.get("corrupted", False)))
        rows.append({"t": i, "x": X[i].tolist(), "clean_y": cy, "observed_y": oy, **meta})
    for t in range(X.shape[0], T):
        t0 = time.time()
        sb = sqrt_beta(t)
        info = {}
        try:
            if method == "gp_ucb":
                m = create_gp_model(X, Y[:, None], use_botorch_model=True, standardize=True, fit_hyperparameters=True)
                acq = lambda Z, m=m: (lambda ms: ms[0] + sb * ms[1])(_post(m, Z))
            elif method == "a2rcgp":
                m = create_a2rcgp_model(X, Y[:, None], **copy.deepcopy(A2RCGP_KWARGS))
                acq = lambda Z, m=m: (lambda ms: ms[0] + sb * ms[1])(_post(m, Z))
            else:
                R = fit_rcgp(X, Y)
                sus = outliers(R).bool()
                info["C_hat"] = int(sus.sum())
                if method == "rcgp_ucb":
                    acq = lambda Z: (lambda ms: ms[0] + sb * ms[1])(_post(R, Z))
                elif method == "rcgp_adaptive":
                    sb2 = sb + math.sqrt(int(sus.sum()))
                    acq = lambda Z: (lambda ms: ms[0] + sb2 * ms[1])(_post(R, Z))
                elif method == "jarbo_count":
                    w = sb + lam * int(sus.sum())
                    acq = lambda Z: (lambda ms: ms[0] + w * ms[1])(_post(R, Z))
                else:
                    if method in ORACLE:
                        s = torch.tensor(hidden)  # ORACLE: logger-only labels
                    elif method == "jarbo_loo":
                        gF, kpF, nvF, mcF = _gp_fixed(X, Y, log)
                        mu_l, v_l = gF.loo()
                        s = (Y - mu_l).abs() / v_l.sqrt() > 3.0
                    else:  # jarbo_rw, jarbo_pw, trimmed_ucb
                        s = sus
                    if 0 < int(s.sum()) < len(Y) - 3:
                        gU, kp, nv, mc = _gp_fixed(X[~s], Y[~s], log)
                        I, geo = _influence(X, Y, s, kp, nv, mc)
                    else:
                        gU, kp, nv, mc = _gp_fixed(X, Y, log)
                        I, geo = 0.0, None
                    info["I_hat"] = I
                    if method == "jarbo_oracle_rcgp":
                        w = sb + lam * I
                        acq = lambda Z: (lambda ms: ms[0] + w * ms[1])(_post(R, Z))
                    elif method in ("jarbo_oracle_clean", "jarbo_loo", "jarbo_rw"):
                        w = sb + lam * I
                        acq = lambda Z, gU=gU: _post(R, Z)[0] + w * gU.var(Z).sqrt()
                    elif method == "jarbo_pw":
                        acq = lambda Z, geo=geo: (lambda ms: ms[0] + sb * ms[1])(_post(R, Z)) + (lam * I * geo(Z) if geo else 0.0)
                    elif method == "trimmed_ucb":
                        acq = lambda Z, gU=gU: gU.mean(Z) + sb * gU.var(Z).sqrt()
                    else:
                        raise ValueError(method)
            fit_s = time.time() - t0
            x = optimise(acq, d, gen, X[torch.argmax(Y)])
        except Exception as e:  # numerical failure: logged, fall back to a random query (never silent)
            log.append({"event": "step_failed", "t": t, "err": repr(e)[:200]})
            fit_s = time.time() - t0
            x = torch.rand(d, generator=gen)
        cy = float(objective.evaluate(x[None])[0])
        oy, meta = corruption(t, x, cy, rows)
        X = torch.cat([X, x[None]]); Y = torch.cat([Y, torch.tensor([oy])]); hidden.append(bool(meta.get("corrupted", False)))
        rows.append({"t": t, "x": x.tolist(), "clean_y": cy, "observed_y": oy, "fit_s": fit_s,
                     "step_s": time.time() - t0, **info, **meta})
    return rows, log
