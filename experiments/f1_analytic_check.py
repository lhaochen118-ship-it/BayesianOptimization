"""F1 supplement: autodiff vs closed-form gradients (RBF) — avoids FD round-off at small sigma."""
import json, math, os, sys
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.core.gp import FixedGP, KernelParams, kernel
from bo_research.core.linalg import chol_solve
from bo_research.frg_bo.fisher_metric import fisher_metric
torch.set_default_dtype(torch.float64)
worst = {"mu": 0.0, "logsig": 0.0, "G": 0.0}
for d in [1, 2, 6, 10]:
    for nv in [1e-2, 1e-4, 1e-6]:
        for seed in range(10):
            g = torch.Generator().manual_seed(7919 * d + seed)
            kp = KernelParams(torch.full((d,), 0.3 * math.sqrt(d)), 1.0, "rbf")
            X = torch.rand(25, d, generator=g)
            y = torch.linalg.cholesky(kernel(X, X, kp) + 1e-9 * torch.eye(25)) @ torch.randn(25, generator=g)
            gp = FixedGP(X, y, kp, nv)
            for x in torch.cat([torch.rand(40, d, generator=g), X[:3] + 1e-3 * torch.randn(3, d, generator=g)]):
                G, gmu, gls, mu, sig = fisher_metric(gp.mean, gp.var, x)
                k = kernel(x[None], X, kp)[0]                      # (n,)
                dk = -(k[:, None] * (x[None] - X) / kp.lengthscale**2)  # (n,d)
                amu = dk.T @ gp.alpha
                v = chol_solve(gp.L, k)
                dvar = -2 * dk.T @ v
                als = 0.5 * dvar / sig**2
                AG = torch.outer(amu, amu) / sig**2 + 2 * torch.outer(als, als)
                r = lambda a, b: float((a - b).norm() / (b.norm() + 1e-300))
                worst["mu"] = max(worst["mu"], r(gmu, amu)); worst["logsig"] = max(worst["logsig"], r(gls, als)); worst["G"] = max(worst["G"], r(G, AG))
json.dump(worst, open("results/F1/analytic_gradient_check.json", "w"), indent=1)
print(json.dumps(worst))
