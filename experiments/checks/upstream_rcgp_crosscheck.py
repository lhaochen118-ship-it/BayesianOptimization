"""Cross-check of the finite-arm RCGP posterior against the pinned upstream RobustConjugateGP (EZZERG/RCGP@68bd978).
Run with the upstream venv:  RCGP_ROOT=<checkout> <rcgp-venv>/bin/python experiments/checks/upstream_rcgp_crosscheck.py
Fixed hyperparameters (no fitting), zero prior mean, no outcome transform, fixed centre g=0."""
import json, os, sys
import numpy as np
import torch, gpytorch
sys.path.insert(0, os.environ["RCGP_ROOT"])
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from rcgp.models.robust_gp import RobustConjugateGP
from rcgp.weighting.plateau_imq import PlateauIMQ
from bo_research.core.finite_gp import ArmPosterior, kernel, make_arms, pimq_terms

torch.set_default_dtype(torch.float64)
out = []
for seed in range(5):
    rng = np.random.default_rng(seed)
    K, n, ls, s2, L, c = 32, 40, 0.1, 0.0625, 1.5, 0.4
    X = make_arms(1, K); Km = kernel(X, X, "rbf", ls)
    f = np.linalg.cholesky(Km + 1e-10 * np.eye(K)) @ rng.standard_normal(K)
    arms = rng.integers(0, K, n); y = f[arms] + 0.25 * rng.normal(size=n)
    y[rng.choice(n, 4, replace=False)] += rng.choice([-1, 1], 4) * rng.uniform(2, 50, 4)
    lik = gpytorch.likelihoods.GaussianLikelihood(); lik.noise = s2
    cov = gpytorch.kernels.ScaleKernel(gpytorch.kernels.RBFKernel()); cov.base_kernel.lengthscale = ls; cov.outputscale = 1.0
    m = RobustConjugateGP(torch.tensor(X[arms]), torch.tensor(y), PlateauIMQ(plateau_width=L, c=c), likelihood=lik,
                          mean_module=gpytorch.means.ZeroMean(), covar_module=cov, outcome_transform=None)
    m.eval()
    with torch.no_grad():
        post = m._compute_robust_posterior(torch.tensor(X))
    mu_up, var_up = post.mean.numpy(), post.covariance_matrix.diagonal().numpy() - 1e-6
    yt, v, ins, w = pimq_terms(y, 0.0, L, c, s2)
    p = ArmPosterior(Km)
    for i, a in enumerate(arms):
        p.add(int(a), yt[i], v[i])
    out.append({"seed": seed, "max_abs_mean_diff": float(np.abs(p.mu - mu_up).max()),
                "max_abs_var_diff": float(np.abs(p.var() - var_up).max()), "n_outside_plateau": int((~ins).sum())})
print(json.dumps(out, indent=1))
