"""Exact GP with FIXED hyperparameters (float64), differentiable in the query input.

Used for identity checks (J1), Fisher metric (F1) and as a light-weight surrogate.
Hyperparameters are never re-fitted inside this class.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import torch

from .linalg import JitterLog, chol_solve, safe_cholesky

torch.set_default_dtype(torch.float64)


@dataclass
class KernelParams:
    lengthscale: torch.Tensor  # (d,) ARD
    outputscale: float = 1.0
    kind: str = "rbf"  # "rbf" | "matern52"


def kernel(X1: torch.Tensor, X2: torch.Tensor, p: KernelParams) -> torch.Tensor:
    ls = torch.as_tensor(p.lengthscale, dtype=X1.dtype)
    A, B = X1 / ls, X2 / ls
    d2 = (A.unsqueeze(-2) - B.unsqueeze(-3)).pow(2).sum(-1)
    if p.kind == "rbf":
        return p.outputscale * torch.exp(-0.5 * d2)
    if p.kind == "matern52":
        r = torch.sqrt(d2.clamp_min(1e-30))
        s5 = math.sqrt(5.0) * r
        return p.outputscale * (1 + s5 + 5.0 / 3.0 * d2) * torch.exp(-s5)
    raise ValueError(p.kind)


class FixedGP:
    """Posterior of a zero/constant-mean GP with Gaussian noise; fixed hyperparameters."""

    def __init__(self, X, y, kp: KernelParams, noise_var: float, mean_const: float = 0.0, log: JitterLog | None = None):
        self.X, self.y = X, y
        self.kp, self.noise_var, self.m = kp, float(noise_var), float(mean_const)
        self.log = log
        n = X.shape[0]
        if n == 0:
            self.L = None
            self.alpha = None
            return
        K = kernel(X, X, kp) + self.noise_var * torch.eye(n)
        self.L = safe_cholesky(K, log, "FixedGP")
        self.alpha = chol_solve(self.L, y - self.m)

    def mean(self, Xq):
        if self.L is None:
            return torch.full((Xq.shape[0],), self.m)
        return self.m + kernel(Xq, self.X, self.kp) @ self.alpha

    def cov(self, Xa, Xb):
        """Posterior covariance of latent f between Xa and Xb."""
        Kab = kernel(Xa, Xb, self.kp)
        if self.L is None:
            return Kab
        Wa = torch.linalg.solve_triangular(self.L, kernel(self.X, Xa, self.kp), upper=False)
        Wb = torch.linalg.solve_triangular(self.L, kernel(self.X, Xb, self.kp), upper=False)
        return Kab - Wa.T @ Wb

    def var(self, Xq):
        kqq = torch.full((Xq.shape[0],), self.kp.outputscale)
        if self.L is None:
            return kqq
        W = torch.linalg.solve_triangular(self.L, kernel(self.X, Xq, self.kp), upper=False)
        return (kqq - W.pow(2).sum(0)).clamp_min(1e-300)

    def loo(self):
        """Exact closed-form LOO predictive mean/var of y_i (Rasmussen & Williams eq. 5.12).

        Established result: mu_{-i} = y_i - alpha_i/[K^-1]_ii, var_{-i} = 1/[K^-1]_ii (includes noise).
        """
        n = self.X.shape[0]
        Kinv_diag = chol_solve(self.L, torch.eye(n)).diagonal()
        mu = self.y - self.alpha / Kinv_diag
        v = 1.0 / Kinv_diag
        return mu, v  # v is predictive variance of y (latent + noise)
