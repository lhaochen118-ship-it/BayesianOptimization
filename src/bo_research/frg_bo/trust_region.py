"""Trust-region BO loop (TuRBO-1 control logic) with pluggable box weights.

weight modes (box half-width along dim j = w_j * length / 2, prod(w)=1):
  euclidean   : w_j = 1
  lengthscale : w_j ∝ lengthscale_j                          (TuRBO, Eriksson et al. 2019)
  fitr        : w_j ∝ (G_jj(x_c) + eps)^(-1/2), eps = mean_j G_jj + 1e-12   (FITR eq. 12, re-implemented
                from the paper text; exact autodiff diagonal instead of the paper's MC score estimate)
Control logic follows the BoTorch TuRBO tutorial / FITR App. C (success_tol=10,
failure_tol=min(max(4,d),20), length in [0.5^7, 1.6], init 0.8). Success = observed improvement.
Deviation (documented): on collapse the TR is re-initialised at the incumbent; data are kept.

The policy only sees (x, observed y). `observe` returns (observed_y, logger_metadata).
"""
from __future__ import annotations

import math
import time
import warnings

import torch
from botorch.acquisition import LogExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.models.transforms.outcome import Standardize
from botorch.optim import optimize_acqf
from gpytorch.mlls import ExactMarginalLogLikelihood
from torch.quasirandom import SobolEngine

torch.set_default_dtype(torch.float64)
warnings.filterwarnings("ignore")


def n_init_rule(d):
    return min(20, max(5, 2 * d + 1))


def fit_gp(X, Y, log):
    model = SingleTaskGP(X, Y[:, None], outcome_transform=Standardize(1))
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
    except Exception as e:  # logged, model keeps prior hyperparameters
        log.append({"event": "fit_failed", "n": int(X.shape[0]), "err": repr(e)[:200]})
    return model


def lengthscales(model):
    k = model.covar_module
    while not hasattr(k, "lengthscale") or k.lengthscale is None:
        k = k.base_kernel
    return k.lengthscale.detach().reshape(-1)


def fisher_diag(model, x):
    """Diagonal of G(x) = ∇μ∇μᵀ/Σ + ∇Σ∇Σᵀ/(2Σ²) (Σ = latent posterior variance, model output scale)."""
    x = x.detach().clone().requires_grad_(True)
    post = model.posterior(x[None])
    mu, var = post.mean.reshape(()), post.variance.reshape(()).clamp_min(1e-18)
    gmu, = torch.autograd.grad(mu, x, retain_graph=True)
    gvar, = torch.autograd.grad(var, x)
    G = gmu**2 / var + gvar**2 / (2 * var**2)
    return G.detach(), gmu.detach(), gvar.detach(), float(var)


def box_weights(mode, model, center, d):
    info = {}
    if mode == "euclidean":
        w = torch.ones(d)
    elif mode == "lengthscale":
        w = lengthscales(model)
    elif mode in ("fitr", "robust_fitr"):
        Gd, _, _, var = fisher_diag(model, center)
        eps = Gd.mean() + 1e-12
        w = (Gd + eps).rsqrt()
        info = {"G_trace": float(Gd.sum()), "G_eps": float(eps), "post_var": var}
    else:
        raise ValueError(mode)
    w = w / w.prod() ** (1.0 / d)
    return w, info


def run_tr_bo(objective, mode, T, seed, observe, model_fn=fit_gp, center_fn=None, restarts=5, raw_samples=256):
    d = objective.d
    log, rows = [], []
    sob = SobolEngine(d, scramble=True, seed=seed)
    gen = torch.Generator().manual_seed(seed + 17)
    n0 = n_init_rule(d)
    X = sob.draw(n0).to(torch.float64)
    Yobs = torch.empty(0)
    for i in range(n0):
        yo, meta = observe(X[i], i)
        Yobs = torch.cat([Yobs, torch.tensor([yo])])
        rows.append({"t": i, "phase": "init", "observed_y": yo, **meta})
    length, Lmin, Lmax = 0.8, 0.5**7, 1.6
    succ_tol, fail_tol = 10, min(max(4, d), 20)
    ns = nf = 0
    best = float(Yobs.max())
    for t in range(n0, T):
        t0 = time.time()
        model = model_fn(X, Yobs, log)
        fit_s = time.time() - t0
        center = center_fn(model, X, Yobs) if center_fn else X[torch.argmax(Yobs)]
        w, winfo = box_weights(mode, model, center, d)
        lb = (center - w * length / 2).clamp(0, 1)
        ub = (center + w * length / 2).clamp(0, 1)
        t1 = time.time()
        acq = LogExpectedImprovement(model, best_f=Yobs.max())  # posterior is on the original scale
        try:
            xn, _ = optimize_acqf(acq, bounds=torch.stack([lb, ub]), q=1, num_restarts=restarts, raw_samples=raw_samples)
            xn = xn[0].detach()
        except Exception as e:
            log.append({"event": "acqopt_failed", "t": t, "err": repr(e)[:200]})
            xn = lb + (ub - lb) * torch.rand(d, generator=gen)
        acq_s = time.time() - t1
        yo, meta = observe(xn, t)
        X = torch.cat([X, xn[None]])
        Yobs = torch.cat([Yobs, torch.tensor([yo])])
        if yo > best + 1e-3 * abs(best):
            ns, nf = ns + 1, 0
        else:
            ns, nf = 0, nf + 1
        best = max(best, yo)
        if ns == succ_tol:
            length, ns = min(2 * length, Lmax), 0
        elif nf == fail_tol:
            length, nf = length / 2, 0
        restarted = False
        if length < Lmin:
            length, ns, nf, restarted = 0.8, 0, 0, True
        rows.append({"t": t, "phase": "bo", "observed_y": yo, "length": length, "fit_s": fit_s, "acq_s": acq_s,
                     "restart": restarted, "w_min": float(w.min()), "w_max": float(w.max()), **winfo, **meta})
    return X, Yobs, rows, log
