"""MABO - compactly supported bump packing for Hölder-type classes.

psi(u) = exp(1 - 1/(1-|u|^2)) for |u|<1, 0 otherwise: C^inf, supp = closed unit ball, psi(0)=1.
f_j(x) = Delta * psi((x - z_j)/h). Smoothness normalisation (stated, then verified numerically):
  beta=1 (Lipschitz, constant L):          Delta = L h   / Lip(psi)
  beta=2 (C^1 with L-Lipschitz gradient):   Delta = L h^2 / sup ||Hess psi||_op
Centers lie on a grid of spacing 2h (+ margin) so open supports are pairwise disjoint and inside [0,1]^d.
"""
from __future__ import annotations

import itertools
import math

import torch


def psi(U: torch.Tensor) -> torch.Tensor:
    r2 = U.pow(2).sum(-1)
    inside = r2 < 1.0
    out = torch.zeros_like(r2)
    out[inside] = torch.exp(1.0 - 1.0 / (1.0 - r2[inside]))
    return out


def psi_constants(d: int, n: int = 20001):
    """Radial profile constants: Lip(psi) = max |p'(r)|, sup||Hess||_op = max(|p''(r)|, |p'(r)/r|)."""
    r = torch.linspace(1e-6, 1 - 1e-6, n, dtype=torch.float64).requires_grad_(True)
    p = torch.exp(1.0 - 1.0 / (1.0 - r**2))
    dp, = torch.autograd.grad(p.sum(), r, create_graph=True)
    d2p, = torch.autograd.grad(dp.sum(), r)
    lip = float(dp.abs().max())
    hess = float(torch.maximum(d2p.abs(), (dp / r).abs()).max())
    return lip, hess


class BumpFamily:
    def __init__(self, d: int, beta: float, h: float, L: float = 1.0):
        self.d, self.beta, self.h, self.L = d, beta, h, L
        lip, hess = psi_constants(d)
        self.lip_psi, self.hess_psi = lip, hess
        self.delta = L * h / lip if beta == 1 else L * h**2 / hess
        k = int(math.floor(1.0 / (2.0 * h)))
        if k < 1:
            raise ValueError("h too large for one bump")
        grid = [(i + 0.5) / k for i in range(k)]  # spacing 1/k >= 2h, margin >= h
        self.centers = torch.tensor(list(itertools.product(grid, repeat=d)), dtype=torch.float64)
        self.M = self.centers.shape[0]

    def f(self, j: int, X: torch.Tensor) -> torch.Tensor:
        if j < 0:  # reference function f_0 = 0
            return torch.zeros(X.shape[:-1], dtype=X.dtype)
        return self.delta * psi((X - self.centers[j]) / self.h)

    def in_support(self, j: int, X: torch.Tensor) -> torch.Tensor:
        return ((X - self.centers[j]) / self.h).pow(2).sum(-1) < 1.0

    def verify(self, n: int = 4000, seed: int = 0) -> dict:
        """Numerical smoothness + support checks on f_0 (all bumps are translates)."""
        g = torch.Generator().manual_seed(seed)
        c = self.centers[0]
        X = c + self.h * (2 * torch.rand(n, self.d, generator=g) - 1)
        Y = c + self.h * (2 * torch.rand(n, self.d, generator=g) - 1)
        fx, fy = self.f(0, X), self.f(0, Y)
        lip_emp = float(((fx - fy).abs() / (X - Y).norm(dim=-1)).max())
        res = {"lip_emp": lip_emp, "lip_bound": self.delta * self.lip_psi / self.h}
        if self.beta == 2:
            Xg = X[:400].clone().requires_grad_(True)
            gx, = torch.autograd.grad(self.f(0, Xg).sum(), Xg)
            Yg = Y[:400].clone().requires_grad_(True)
            gy, = torch.autograd.grad(self.f(0, Yg).sum(), Yg)
            res["grad_lip_emp"] = float(((gx - gy).norm(dim=-1) / (Xg - Yg).detach().norm(dim=-1)).max())
            res["grad_lip_bound"] = self.L
        dist = torch.cdist(self.centers, self.centers) + 1e9 * torch.eye(self.M)
        res["min_center_dist_over_2h"] = float(dist.min() / (2 * self.h)) if self.M > 1 else float("inf")
        res["inside_unit_cube"] = bool(((self.centers - self.h) >= -1e-12).all() and ((self.centers + self.h) <= 1 + 1e-12).all())
        res["smoothness_ok"] = res["lip_emp"] <= self.L * (1 + 1e-6) if self.beta == 1 else res["grad_lip_emp"] <= self.L * (1 + 1e-6)
        res["separation_ok"] = res["min_center_dist_over_2h"] >= 1 - 1e-12
        return res
