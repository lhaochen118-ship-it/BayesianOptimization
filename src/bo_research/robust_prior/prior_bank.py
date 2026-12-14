"""Finite prior banks on a 1-D arm grid (branch B).  Each prior = (kernel family, lengthscale, variance), mean 0."""
from __future__ import annotations

import numpy as np

from ..core.finite_gp import kernel

BANKS = {
    # B0/B1: 2 priors (different smoothness families); 4 priors: sparse lengthscale bank
    "two_kernels": [("rbf", 0.15), ("matern12", 0.15)],
    "two_ls": [("rbf", 0.05), ("rbf", 0.3)],
    "M2": [("rbf", 0.05), ("rbf", 0.3)],
    "M4": [("rbf", 0.04), ("rbf", 0.08), ("rbf", 0.16), ("rbf", 0.32)],
    "M8": [("rbf", float(l)) for l in np.geomspace(0.03, 0.4, 8)],
    "M4_mixed": [("rbf", 0.08), ("rbf", 0.25), ("matern32", 0.08), ("matern32", 0.25)],
}


def bank_matrices(X, bank, variance=1.0):
    return [kernel(X, X, k, l, variance) for (k, l) in bank]
