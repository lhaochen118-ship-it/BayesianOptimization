"""F1 - Fisher metric mathematical verification (float64)."""
import csv
import json
import math
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.core.gp import FixedGP, KernelParams, kernel  # noqa: E402
from bo_research.core.linalg import JitterLog  # noqa: E402
from bo_research.experiment_runner.artifacts import TestDir  # noqa: E402
from bo_research.frg_bo.fisher_metric import fisher_metric, fd_gradients  # noqa: E402

torch.set_default_dtype(torch.float64)
CFG = {
    "test_id": "F1", "version": "1.0", "dtype": "float64", "dimensions": [1, 2, 6, 10],
    "seeds": list(range(10)), "n_train": 25, "n_query": 40, "kernels": ["rbf", "matern52"],
    "noise_vars": [1e-2, 1e-4, 1e-6], "sigma_definition": "latent posterior std (noise excluded)",
    "symmetry_tolerance": 1e-8, "psd_tolerance": 1e-8, "fd_step": 1e-6, "fd_rel_tolerance": 1e-5,
    "botorch_crosscheck": True,
    "pass_rule": "symmetric & PSD within tol everywhere; autodiff vs FD rel err < 1e-5 on non-degenerate points; posterior matches BoTorch",
}


def botorch_crosscheck(X, y, kp, nv, Xq):
    from botorch.models import SingleTaskGP
    from gpytorch.kernels import RBFKernel, ScaleKernel, MaternKernel
    from gpytorch.likelihoods import GaussianLikelihood
    base = RBFKernel(ard_num_dims=X.shape[1]) if kp.kind == "rbf" else MaternKernel(nu=2.5, ard_num_dims=X.shape[1])
    cov = ScaleKernel(base)
    from gpytorch.constraints import GreaterThan
    lik = GaussianLikelihood(noise_constraint=GreaterThan(1e-12))
    m = SingleTaskGP(X, y.unsqueeze(-1), covar_module=cov, likelihood=lik, outcome_transform=None)
    m.covar_module.base_kernel.lengthscale = kp.lengthscale.unsqueeze(0)
    m.covar_module.outputscale = torch.tensor(kp.outputscale)
    m.likelihood.noise = torch.tensor([nv])
    m.mean_module.constant.data.fill_(0.0)
    m.eval()
    with torch.no_grad():
        p = m.posterior(Xq)
    return p.mean.squeeze(-1), p.variance.squeeze(-1)


def run():
    td = TestDir("F1")
    td.write_config(CFG)
    rows, log = [], JitterLog()
    xcheck = []
    for d in CFG["dimensions"]:
        for kind in CFG["kernels"]:
            kp = KernelParams(lengthscale=torch.full((d,), 0.3 * math.sqrt(d)), outputscale=1.0, kind=kind)
            for nv in CFG["noise_vars"]:
                for seed in CFG["seeds"]:
                    g = torch.Generator().manual_seed(7919 * d + seed)
                    X = torch.rand(CFG["n_train"], d, generator=g)
                    f = torch.linalg.cholesky(kernel(X, X, kp) + 1e-9 * torch.eye(len(X))) @ torch.randn(len(X), generator=g)
                    y = f + math.sqrt(nv) * torch.randn(len(X), generator=g)
                    gp = FixedGP(X, y, kp, nv, 0.0, log)
                    Q = torch.rand(CFG["n_query"], d, generator=g)
                    Q = torch.cat([Q, X[:3] + 1e-3 * torch.randn(3, d, generator=g)])  # near-data points
                    if seed == 0:
                        mb, vb = botorch_crosscheck(X, y, kp, nv, Q)
                        xcheck.append({"d": d, "kernel": kind, "noise_var": nv,
                                       "max_mean_diff": float((mb - gp.mean(Q)).abs().max()),
                                       "max_var_diff": float((vb - gp.var(Q)).abs().max())})
                    for qi, x in enumerate(Q):
                        try:
                            G, gmu, gls, mu, sig = fisher_metric(gp.mean, gp.var, x)
                            fmu, fls = fd_gradients(gp.mean, gp.var, x, CFG["fd_step"])
                            ev = torch.linalg.eigvalsh(0.5 * (G + G.T))
                            rel = lambda a, b: float((a - b).norm() / (b.norm() + 1e-12))
                            rows.append({
                                "d": d, "kernel": kind, "noise_var": nv, "seed": seed, "q": qi,
                                "near_data": qi >= CFG["n_query"], "sigma": float(sig),
                                "asym": float((G - G.T).abs().max()), "min_eig": float(ev.min()),
                                "max_eig": float(ev.max()), "min_eig_rel": float(ev.min() / ev.max().clamp_min(1e-300)),
                                "rank_tol": int((ev > 1e-10 * ev.max()).sum()), "trace": float(ev.sum()),
                                "fd_rel_err_mu": rel(gmu, fmu), "fd_rel_err_logsig": rel(gls, fls),
                                "grad_norm_mu": float(gmu.norm()), "grad_norm_logsig": float(gls.norm()),
                                "failed": False})
                        except Exception as e:
                            rows.append({"d": d, "kernel": kind, "noise_var": nv, "seed": seed, "q": qi,
                                         "failed": True, "error": repr(e)})
    keys = sorted({k for r in rows for k in r})
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    ok = [r for r in rows if not r["failed"]]
    nondeg = [r for r in ok if r["grad_norm_mu"] > 1e-6 and r["grad_norm_logsig"] > 1e-6]
    agg = {
        "total_points": len(rows), "failed": len(rows) - len(ok),
        "max_asym": max(r["asym"] for r in ok),
        "min_eig_rel_min": min(r["min_eig_rel"] for r in ok),
        "min_eig_abs_min": min(r["min_eig"] for r in ok),
        "max_fd_rel_err_mu_nondeg": max(r["fd_rel_err_mu"] for r in nondeg),
        "max_fd_rel_err_logsig_nondeg": max(r["fd_rel_err_logsig"] for r in nondeg),
        "rank_hist": {str(k): sum(1 for r in ok if r["rank_tol"] == k) for k in sorted({r["rank_tol"] for r in ok})},
        "rank_le_2_fraction": float(np.mean([r["rank_tol"] <= 2 for r in ok])),
        "botorch_crosscheck": xcheck,
        "botorch_max_mean_diff": max(x["max_mean_diff"] for x in xcheck),
        "botorch_max_var_diff": max(x["max_var_diff"] for x in xcheck),
        "by_noise_trace_median": {str(nv): float(np.median([r["trace"] for r in ok if r["noise_var"] == nv])) for nv in CFG["noise_vars"]},
        "by_noise_trace_max_near_data": {str(nv): float(max(r["trace"] for r in ok if r["noise_var"] == nv and r["near_data"])) for nv in CFG["noise_vars"]},
    }
    td.write_json("aggregate_results.json", agg)
    td.write_json("numerical_diagnostics.json", {"n_jitter_events": len(log.events), "jitter_events": log.events[:100]})
    td.write_manifest(0, notes=["CPU local container"])
    return agg


if __name__ == "__main__":
    agg = run()
    print(json.dumps({k: v for k, v in agg.items() if k != "botorch_crosscheck"}, default=float))
