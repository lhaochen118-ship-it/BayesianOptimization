"""Exact single-observation influence of FC-RCGP (fixed centre) on the UCB acquisition (branch C, §C.5).

Setting: finite arms; posterior at round t built from pseudo-observations (ytilde_i, v_i); for a FIXED centre g
the terms of the other observations do not depend on y_s.  Let the leave-s-out posterior be (mu_-, S_-), the
corrupted observation sit at arm a, m = mu_-(a), s2 = S_-(a,a), k(x) = S_-(x,a).  Then (exact rank-1 algebra)
    mu(x; y_s)      = mu_-(x) + k(x) * psi(y_s),       psi(y) = (ytilde(y) - m) / (s2 + v(y))
    sigma^2(x; y_s) = S_-(x,x) - k(x)^2 * phi(y_s),    phi(y) = 1 / (s2 + v(y))  in (0, 1/(s2+sigma^2)]
so for two values y, y' of observation s:
    |a(x;y) - a(x;y')| <= |k(x)| |psi(y)-psi(y')| + sqrt(beta) |sigma(x;y) - sigma(x;y')|
                        <= |k(x)| rho_psi + sqrt(beta) * (sqrt(S_-(x,x)) - sqrt(S_-(x,x) - k(x)^2/(s2+sigma^2)))
with rho_psi = sup_y psi - inf_y psi.  For the P-IMQ, psi is bounded (|ytilde - m| grows like e while s2 + v grows
like e^2), so rho_psi < inf: a MAGNITUDE-FREE L_{t,s} rho.  For a standard GP, v = sigma^2 constant and
psi(y) - psi(y') = (y - y')/(s2 + sigma^2): influence grows linearly in |c_s|.
Limitation (stated, not hidden): for A2 (adaptive centre) the other observations' weights depend on y_s through
the anchor mean, so this formula does not apply (no closed form derived).
"""
from __future__ import annotations

import math

import numpy as np

from ..core.finite_gp import ArmPosterior, pimq_terms


def leave_one_out(post: ArmPosterior, arm: int, ytilde: float, v: float) -> ArmPosterior:
    p = post.copy()
    p.a[arm] -= 1.0 / v
    p.b[arm] -= ytilde / v
    if p.a[arm] < 1e-300 * max(1.0, abs(p.b[arm])):
        p.a[arm], p.b[arm] = 0.0, 0.0
    p.recompute()
    return p


def psi_phi(y, m, s2, sigma2, center=None, L=None, c=None):
    """psi, phi for RCGP (center/L/c given) or GP (center None)."""
    y = np.asarray(y, float)
    if center is None:
        yt, v = y, np.full_like(y, sigma2)
    else:
        yt, v, _, _ = pimq_terms(y, center, L, c, sigma2)
    return (yt - m) / (s2 + v), 1.0 / (s2 + v)


def rho_psi(m, s2, sigma2, center, L, c):
    """sup_y psi - inf_y psi for the P-IMQ (dense grid + analytic tails: psi -> 0 as |y| -> inf)."""
    scale = max(abs(center - m) + L, c, 1.0)
    y = center + np.concatenate([-np.geomspace(1e9 * scale, 1e-9, 20001), [0.0], np.geomspace(1e-9, 1e9 * scale, 20001)])
    ps, _ = psi_phi(y, m, s2, sigma2, center, L, c)
    return float(max(ps.max(), 0.0) - min(ps.min(), 0.0))


def acquisition_given(post_minus: ArmPosterior, arm, y, sqrt_beta, sigma2, center=None, L=None, c=None):
    m, s2 = post_minus.mu[arm], post_minus.S[arm, arm]
    ps, ph = psi_phi(np.atleast_1d(y), m, s2, sigma2, center, L, c)
    k = post_minus.S[:, arm]
    mu = post_minus.mu[None, :] + ps[:, None] * k[None, :]
    var = np.clip(np.diag(post_minus.S)[None, :] - ph[:, None] * (k * k)[None, :], 0.0, None)
    return mu + sqrt_beta * np.sqrt(var)


def magnitude_free_bound(post_minus: ArmPosterior, arm, sqrt_beta, sigma2, center, L, c):
    """Lambda_{t,s} = sup_x [ |k(x)| rho_psi + sqrt(beta) (sqrt(S_-(x,x)) - sqrt(S_-(x,x) - k^2/(s2+sigma^2))) ]."""
    m, s2 = post_minus.mu[arm], post_minus.S[arm, arm]
    k = post_minus.S[:, arm]
    dvar = np.diag(post_minus.S)
    rp = rho_psi(m, s2, sigma2, center, L, c)
    dsig = np.sqrt(np.clip(dvar, 0, None)) - np.sqrt(np.clip(dvar - k * k / (s2 + sigma2), 0, None))
    return float(np.max(np.abs(k) * rp + sqrt_beta * dsig)), rp
