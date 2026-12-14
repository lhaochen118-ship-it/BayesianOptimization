"""J3 - Observable influence estimation (labels hidden from estimators).

Run with the upstream RCGP environment:  RCGP_ROOT=<rcgp> PYTHONPATH=src <rcgp>/.venv/bin/python experiments/j3_observable_influence.py <shard> <nshards> <out>

Pipeline per run (estimators see only (X, y)):
  1. Fit a standard GP (BoTorch, MLL) on all data -> exact closed-form LOO standardized residuals z_i.
  2. Suspected set:  loo: z_i > 3 ;  threshold: z_i > tau_n = sqrt(2 log(2n/delta)), delta=0.05 ;
                     robust_weights: RCGP (upstream config) points outside the plateau.
  3. Refit a GP on the estimated-clean set (MLL), compute S_hat, g_hat, I_hat and pointwise geo_hat(x).
ORACLE (analysis only): GP fitted on the true clean set U; I, geo(x) and actual Δμ(x)=μ_{U∪C}(x)-μ_U(x)
with the same (clean-fitted) hyperparameters.
Count-only proxy: |C_hat| (estimated count from RCGP) and, as an oracle reference, the true |C|.
"""
import json, math, os, sys, time
from multiprocessing import Pool
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

torch.set_default_dtype(torch.float64)
CFG = {"test_id": "J3", "version": "1.0", "dimensions": [1, 2, 6], "n_points": 40, "noise_std": 0.1,
       "objective": "synthetic GP prior sample (RBF, l=0.25 sqrt(d), outputscale 1), values on design only",
       "budgets": [0, 2, 4], "magnitudes": [10.0, 100.0], "regimes": ["random_sparse", "leverage_targeted"],
       "seeds": list(range(20)), "estimators": ["loo", "threshold", "robust_weights"], "delta": 0.05,
       "n_query": 1000,
       "primary_metric": "Spearman over corrupted runs between estimated pointwise bound summary (I_hat * mean geo_hat) and oracle RMS distortion, vs count-only proxy",
       "secondary": ["Spearman(I_hat, I_oracle)", "underestimation frequency I_hat < I", "precision/recall/F1/AUPRC",
                     "false-positive rate on clean (C=0) runs", "pointwise coverage of |Δμ(x)| by I_hat*geo_hat(x)"],
       "pass_rule": "some estimator beats count-only proxy on the primary metric in >= 4 of 6 (d x regime) cells, with underestimation frequency reported"}


def gp_fit(X, y):
    from botorch.models import SingleTaskGP
    from botorch.fit import fit_gpytorch_mll
    from gpytorch.mlls import ExactMarginalLogLikelihood
    m = SingleTaskGP(X, y[:, None])  # no outcome transform: keep raw scale for the identity algebra
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
        ok = True
    except Exception:
        ok = False
    return m, ok


def hyper(m):
    from bo_research.core.gp import KernelParams
    k = m.covar_module
    os_ = float(k.outputscale) if hasattr(k, "outputscale") else 1.0
    base = k.base_kernel if hasattr(k, "base_kernel") else k
    kind = "matern52" if "Matern" in type(base).__name__ else "rbf"
    return KernelParams(base.lengthscale.detach().reshape(-1), os_, kind), float(m.likelihood.noise), float(m.mean_module.constant)


def decomposition(X, y, mask_c, Xq, kp, nv, mc):
    from bo_research.jarbo.gaussian_conditioning import influence_decomposition
    if mask_c.sum() == 0:
        return 0.0, torch.zeros(Xq.shape[0]), torch.zeros(Xq.shape[0])
    r = influence_decomposition(X, y, mask_c, Xq, kp, nv, mc)
    return float(r["influence"]), r["geometric_factor"], r["delta_actual"]


def one(args):
    d, C, A, regime, seed = args
    torch.set_num_threads(1)
    from bo_research.core.gp import FixedGP, KernelParams, kernel
    from bo_research.baselines.rcgp_adapter import fit_rcgp, rcgp_outliers
    from sklearn.metrics import average_precision_score
    g = torch.Generator().manual_seed(hash((d, seed)) % 2**31)
    n = CFG["n_points"]
    kp0 = KernelParams(torch.full((d,), 0.25 * math.sqrt(d)), 1.0, "rbf")
    X = torch.rand(n, d, generator=g)
    f = torch.linalg.cholesky(kernel(X, X, kp0) + 1e-10 * torch.eye(n)) @ torch.randn(n, generator=g)
    y = f + CFG["noise_std"] * torch.randn(n, generator=g)
    mask = torch.zeros(n, dtype=torch.bool)
    if C > 0:
        if regime == "random_sparse":
            idx = torch.randperm(n, generator=g)[:C]
        else:  # leverage-targeted diagnostic: corrupt the highest-leverage design points
            K = kernel(X, X, kp0)
            lev = torch.linalg.solve(K + CFG["noise_std"] ** 2 * torch.eye(n), K).diagonal()
            idx = torch.argsort(lev)[-C:]
        mask[idx] = True
        y = y.clone()
        y[idx] += A * torch.where(torch.rand(C, generator=g) < 0.5, -1.0, 1.0)
    Xq = torch.rand(CFG["n_query"], d, generator=g)
    out = {"d": d, "C": C, "A": A, "regime": regime, "seed": seed}
    t0 = time.time()
    # ---- ORACLE (analysis only) ----
    if C > 0:
        mU, okU = gp_fit(X[~mask], y[~mask])
        kpU, nvU, mcU = hyper(mU)
        I, geo, dmu = decomposition(X, y, mask, Xq, kpU, nvU, mcU)
        out.update({"I_oracle": I, "rms_distortion_oracle": float(dmu.pow(2).mean().sqrt()),
                    "mean_geo_oracle": float(geo.mean())})
    # ---- observable: full-data GP + exact LOO ----
    mF, okF = gp_fit(X, y)
    kpF, nvF, mcF = hyper(mF)
    gpF = FixedGP(X, y, kpF, nvF, mcF)
    mu_loo, v_loo = gpF.loo()
    z = ((y - mu_loo).abs() / v_loo.sqrt())
    tau = math.sqrt(2 * math.log(2 * n / CFG["delta"]))
    rc = fit_rcgp(X, y)
    sus = {"loo": z > 3.0, "threshold": z > tau, "robust_weights": rcgp_outliers(rc).bool()}
    out["count_hat_rcgp"] = int(sus["robust_weights"].sum())
    if C > 0:
        out["auprc_loo"] = float(average_precision_score(mask.numpy(), z.numpy()))
    for name, s in sus.items():
        tp = int((s & mask).sum()); fp = int((s & ~mask).sum()); fn = int((~s & mask).sum())
        out[f"{name}_tp"], out[f"{name}_fp"], out[f"{name}_fn"] = tp, fp, fn
        if s.sum() == 0 or s.sum() >= n - 3:
            out[f"{name}_I_hat"] = 0.0
            out[f"{name}_geo_hat_mean"] = 0.0
            out[f"{name}_cov_pointwise"] = None
            continue
        mU_hat, ok = gp_fit(X[~s], y[~s])
        kpH, nvH, mcH = hyper(mU_hat)
        Ih, geoh, dmuh = decomposition(X, y, s, Xq, kpH, nvH, mcH)
        out[f"{name}_I_hat"] = Ih
        out[f"{name}_geo_hat_mean"] = float(geoh.mean())
        if C > 0:  # does the estimated pointwise bound cover the oracle actual distortion?
            out[f"{name}_cov_pointwise"] = float((dmu.abs() <= Ih * geoh + 1e-9).double().mean())
    out["seconds"] = time.time() - t0
    return out


def safe_one(a):
    try:
        return one(a)
    except Exception as e:  # never silently drop: record failure
        return {"d": a[0], "C": a[1], "A": a[2], "regime": a[3], "seed": a[4], "failed": repr(e)[:300]}


def all_jobs():
    jobs = []
    for d in CFG["dimensions"]:
        for seed in CFG["seeds"]:
            jobs.append((d, 0, 0.0, "random_sparse", seed))
            for regime in CFG["regimes"]:
                for C in CFG["budgets"][1:]:
                    for A in CFG["magnitudes"]:
                        jobs.append((d, C, A, regime, seed))
    return jobs


if __name__ == "__main__":
    shard, nsh, outdir = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    jobs = all_jobs()[shard::nsh]
    os.makedirs(outdir, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(safe_one, jobs, chunksize=1)
    json.dump({"config": CFG, "results": res}, open(os.path.join(outdir, f"J3_shard{shard}.json"), "w"), default=float)
