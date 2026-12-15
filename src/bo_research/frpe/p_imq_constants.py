"""P0: deterministic P-IMQ influence envelopes (closed form, certified on a dense log-grid).

For a corrupted pseudo-observation, xi = ytilde - f(x) satisfies |xi| <= a + e with a = L + B + sigma^2/c, where
e = (|y - g| - L)_+ and v = sigma^2 (1 + e^2/c^2).  Then
    A1 = sup_e (a+e)/(sigma sqrt(1+e^2/c^2))   attained at e* = c^2/a           ->  A1 = sqrt(a^2+c^2)/sigma
    A2 = sup_e (a+e)/(sigma^2 (1+e^2/c^2))     attained at e* = sqrt(a^2+c^2)-a ->  A2 = (a+sqrt(a^2+c^2))/(2 sigma^2)
and sigma*A2 <= A1, so Z_rep = sqrt(2) max(A1, sigma A2) = sqrt(2) A1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PIMQConstants:
    plateau: float
    shape: float
    sigma: float
    B: float
    A1: float
    A2: float
    Z_rep: float


def envelopes(L, B, c, sigma):
    a = L + B + sigma * sigma / c
    s = math.hypot(a, c)
    return s / sigma, (a + s) / (2.0 * sigma * sigma)


def compute_pimq_constants(plateau, function_deviation_bound, shape, sigma) -> PIMQConstants:
    A1, A2 = envelopes(plateau, function_deviation_bound, shape, sigma)
    return PIMQConstants(float(plateau), float(shape), float(sigma), float(function_deviation_bound), A1, A2,
                         math.sqrt(2.0) * max(A1, sigma * A2))


def best_shape(L, B, sigma):
    """c minimising Z_rep (i.e. a(c)^2 + c^2); deterministic, uses public constants only (golden section on log c)."""
    f = lambda lc: (L + B + sigma * sigma / math.exp(lc)) ** 2 + math.exp(2 * lc)  # noqa: E731
    lo, hi = math.log(1e-4 * sigma), math.log(1e4 * max(sigma, L + B))
    g = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
        if f(m1) < f(m2):
            hi = m2
        else:
            lo = m1
    return math.exp(0.5 * (lo + hi))


def grid_certificate(L, B, c, sigma, n=200001):
    """Dense log-grid check of both suprema (exact |xi| bound with the true correction 2 sigma^2 e/(c^2+e^2))."""
    e = np.concatenate([[0.0], np.geomspace(1e-12 * c, 1e12 * c, n)])
    v = sigma**2 * (1 + (e / c) ** 2)
    xi_env = L + B + e + sigma**2 / c
    xi_exact = L + B + e + 2 * sigma**2 * e / (c * c + e * e)
    A1, A2 = envelopes(L, B, c, sigma)
    return {"grid_max_A1_env": float((xi_env / np.sqrt(v)).max()), "grid_max_A2_env": float((xi_env / v).max()),
            "grid_max_A1_exact": float((xi_exact / np.sqrt(v)).max()), "grid_max_A2_exact": float((xi_exact / v).max()),
            "A1": A1, "A2": A2}
