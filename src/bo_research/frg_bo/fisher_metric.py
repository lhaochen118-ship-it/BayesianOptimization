"""FRG-BO - predictive Fisher pullback metric (Established construction, not novel).

For p(y|x)=N(mu(x), sigma^2(x)) parameterised by (mu, log sigma), the Fisher information is
diag(1/sigma^2, 2), so the pullback metric on inputs is
    G(x) = grad mu grad mu^T / sigma^2 + 2 grad log sigma grad log sigma^T.
`sigma` here is the std of the predictive distribution used (latent or observation; configurable).
"""
from __future__ import annotations

import torch


def fisher_metric(mean_fn, var_fn, x: torch.Tensor, include_noise: float = 0.0):
    """Return (G, grad_mu, grad_log_sigma, mu, sigma) at a single point x (shape (d,))."""
    x = x.detach().clone().requires_grad_(True)
    X = x.unsqueeze(0)
    mu = mean_fn(X)[0]
    var = var_fn(X)[0] + include_noise
    log_sigma = 0.5 * torch.log(var)
    gmu, = torch.autograd.grad(mu, x, retain_graph=True)
    gls, = torch.autograd.grad(log_sigma, x)
    sigma = var.detach().sqrt()
    G = torch.outer(gmu, gmu) / sigma**2 + 2.0 * torch.outer(gls, gls)
    return G, gmu, gls, mu.detach(), sigma


def fd_gradients(mean_fn, var_fn, x: torch.Tensor, h: float = 1e-6, include_noise: float = 0.0):
    d = x.shape[0]
    gmu, gls = torch.zeros(d), torch.zeros(d)
    for i in range(d):
        e = torch.zeros(d)
        e[i] = h
        Xp, Xm = (x + e).unsqueeze(0), (x - e).unsqueeze(0)
        gmu[i] = (mean_fn(Xp)[0] - mean_fn(Xm)[0]) / (2 * h)
        gls[i] = 0.5 * (torch.log(var_fn(Xp)[0] + include_noise) - torch.log(var_fn(Xm)[0] + include_noise)) / (2 * h)
    return gmu, gls


def fisher_metric_model(model, x: torch.Tensor):
    """Full G(x) for any BoTorch-style model with differentiable .posterior (Σ = latent posterior variance)."""
    x = x.detach().clone().requires_grad_(True)
    post = model.posterior(x[None])
    mu = post.mean.reshape(())
    var = post.variance.reshape(()).clamp_min(1e-18)
    gmu, = torch.autograd.grad(mu, x, retain_graph=True)
    gvar, = torch.autograd.grad(var, x)
    G = torch.outer(gmu, gmu) / var + torch.outer(gvar, gvar) / (2 * var**2)
    return G.detach(), float(mu), float(var)


def metric_distortion(G0: torch.Tensor, G1: torch.Tensor, k: int = 2, eps: float = 1e-12):
    """Frobenius & eigenvalue distortion and largest principal angle between leading-k eigenspaces."""
    DG = float((G1 - G0).norm() / (G0.norm() + eps))
    e0, V0 = torch.linalg.eigh(0.5 * (G0 + G0.T))
    e1, V1 = torch.linalg.eigh(0.5 * (G1 + G1.T))
    Dl = float((e1 - e0).norm() / (e0.norm() + eps))
    k = min(k, G0.shape[0])
    s = torch.linalg.svdvals(V0[:, -k:].T @ V1[:, -k:]).clamp(-1, 1)
    angle = float(torch.arccos(s.min()))
    return DG, Dl, angle
