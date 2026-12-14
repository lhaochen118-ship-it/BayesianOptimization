"""JARBO - exact Gaussian conditioning influence decomposition (fixed hyperparameters).

Derived/Established: for a GP with fixed kernel, mean and Gaussian noise, partition data into
clean U and corrupted C. With S = K_CC|U + s2 I, g = y_C - mu_U(X_C), u(x) = k_{C,x|U}:
    mu_{U∪C}(x) - mu_U(x) = u(x)^T S^{-1} g                       (block conditioning)
    |Δmu(x)| <= sqrt(g^T S^{-1} g) * sqrt(u(x)^T S^{-1} u(x))     (Cauchy-Schwarz in S^{-1})
The partition is ORACLE information; this module is for diagnostics/tests only.
"""
from __future__ import annotations

import torch

from ..core.gp import FixedGP
from ..core.linalg import safe_cholesky, chol_solve


def influence_decomposition(X, y, mask_c, Xq, kp, noise_var, mean_const=0.0, log=None):
    Xu, yu, Xc, yc = X[~mask_c], y[~mask_c], X[mask_c], y[mask_c]
    gp_u = FixedGP(Xu, yu, kp, noise_var, mean_const, log)
    gp_full = FixedGP(X, y, kp, noise_var, mean_const, log)
    delta_actual = gp_full.mean(Xq) - gp_u.mean(Xq)

    S = gp_u.cov(Xc, Xc) + noise_var * torch.eye(Xc.shape[0])
    g = yc - gp_u.mean(Xc)
    u = gp_u.cov(Xc, Xq)  # (|C|, nq)
    L = safe_cholesky(S, log, "S")
    Sg = chol_solve(L, g)
    delta_pred = u.T @ Sg
    influence = torch.sqrt(g @ Sg)
    geo = torch.sqrt((u * chol_solve(L, u)).sum(0).clamp_min(0))
    bound = influence * geo
    return {
        "delta_actual": delta_actual,
        "delta_pred": delta_pred,
        "influence": influence,
        "geometric_factor": geo,
        "bound": bound,
        "S": S,
    }
