"""MABO - KL of the full adaptive observation process (Gaussian noise).

Established (divergence decomposition / chain rule, e.g. Lattimore & Szepesvári 2020, Lemma 15.1 analogue):
if the policy maps history (+ its own independent randomness) to x_t and y_t = f(x_t) + N(0, s^2),
    KL(P_j^T || P_0^T) = E_{P_j}[ sum_t (f_j(x_t) - f_0(x_t))^2 ] / (2 s^2),
where the expectation is over trajectories generated under f_j. The policy kernels cancel because they
are identical under both environments. This is NOT the fixed-design expression: the query locations are random
and their distribution depends on f_j.

We also give the Monte-Carlo log-likelihood-ratio estimate E_{P_j}[log dP_j/dP_0] as an independent check.
"""
from __future__ import annotations


def trajectory_kl_terms(fj_vals, f0_vals, y_vals, sigma):
    """Per-trajectory (i) quadratic-chain-rule term and (ii) log-likelihood ratio."""
    quad = float(((fj_vals - f0_vals) ** 2).sum() / (2 * sigma**2))
    llr = float((-(y_vals - fj_vals) ** 2 + (y_vals - f0_vals) ** 2).sum() / (2 * sigma**2))
    return quad, llr


def fano_error_lower_bound(avg_kl: float, M: int) -> float:
    """Fano (with reference P_0): P(error) >= 1 - (avg_kl + log 2)/log M  (Established; Tsybakov 2009 Thm 2.5 style)."""
    import math
    if M < 2:
        return 0.0
    return max(0.0, 1.0 - (avg_kl + math.log(2)) / math.log(M))
