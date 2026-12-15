"""P3 confidence radius: beta_h + Delta_h with beta_h = B_k + sqrt(logdet_design + 2 log(2 H_max/delta)) and
Delta_h = Z_rep * C_cap / sqrt(n_min,h)."""
from __future__ import annotations

import math

import numpy as np


def epoch_logdet(Kmat, counts, sigma2):
    """log det(I + sigma^-2 K_multiset) for the epoch's repeated design (computable, >= clean-only log det)."""
    idx = np.flatnonzero(counts > 0)
    if idx.size == 0:
        return 0.0
    r = np.sqrt(counts[idx].astype(float))
    M = np.eye(idx.size) + (r[:, None] * Kmat[np.ix_(idx, idx)] * r[None, :]) / sigma2
    return float(np.linalg.slogdet(M)[1])


def beta_h(Bk, logdet, H_max, delta):
    return Bk + math.sqrt(logdet + 2.0 * math.log(2.0 * H_max / delta))


def delta_h(Z_rep, C_cap, n_min):
    return Z_rep * C_cap / math.sqrt(max(n_min, 1))
