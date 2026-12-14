"""Light-weight BO policies for MABO diagnostics (fixed hyperparameters, candidate-set acquisition).

Policies see only (x_t, y_t). Hyperparameters may encode the *assumed* (beta, h, Delta) of an expert;
that is part of the expert definition, not hidden information about the environment.
"""
from __future__ import annotations

import math

import torch

from ..core.gp import FixedGP, KernelParams


class RandomPolicy:
    name = "random"

    def __init__(self, d, T, gen, **_):
        self.d, self.gen = d, gen

    def propose(self, X, y):
        return torch.rand(self.d, generator=self.gen)

    def predictive(self, X, y, x):
        return None


class GPUCBPolicy:
    name = "gp_ucb"

    def __init__(self, d, T, gen, lengthscale, outputscale, noise_var, n_cand=2048, sqrt_beta=2.0,
                 **_):
        self.d, self.gen = d, gen
        self.kp = KernelParams(torch.full((d,), lengthscale), outputscale, "matern52")
        self.nv, self.sb, self.n_cand = noise_var, sqrt_beta, n_cand
        self.n_init = max(2, min(10, 2 * d + 1))

    def _gp(self, X, y):
        return FixedGP(X, y, self.kp, self.nv)

    def propose(self, X, y):
        if X.shape[0] < self.n_init:
            return torch.rand(self.d, generator=self.gen)
        gp = self._gp(X, y)
        C = torch.rand(self.n_cand, self.d, generator=self.gen)
        C = torch.cat([C, X[torch.argmax(y)] + 0.02 * torch.randn(64, self.d, generator=self.gen)]).clamp(0, 1)
        sd = gp.var(C).sqrt()
        acq = gp.mean(C) + self.sb * sd
        return C[torch.argmax(acq)]

    def predictive(self, X, y, x):
        """Predictive N(mean, var + noise) for y at x (used for expert scores in M3)."""
        if X.shape[0] == 0:
            return 0.0, self.kp.outputscale + self.nv
        gp = self._gp(X, y)
        return float(gp.mean(x[None])[0]), float(gp.var(x[None])[0] + self.nv)


class GPTSPolicy(GPUCBPolicy):
    name = "gp_ts"

    def propose(self, X, y):
        if X.shape[0] < self.n_init:
            return torch.rand(self.d, generator=self.gen)
        gp = self._gp(X, y)
        C = torch.rand(min(self.n_cand, 1024), self.d, generator=self.gen)
        cov = gp.cov(C, C) + 1e-9 * torch.eye(C.shape[0])
        L = torch.linalg.cholesky(cov)
        s = gp.mean(C) + L @ torch.randn(C.shape[0], generator=self.gen)
        return C[torch.argmax(s)]
