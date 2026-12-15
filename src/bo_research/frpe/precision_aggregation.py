"""Exact precision aggregation of heteroscedastic pseudo-observations per arm."""
from __future__ import annotations

import numpy as np


def precision_aggregate(y_tilde, variance, arm_ids, n_arms):
    """Returns (a, b, counts): a_x = sum 1/v_i, b_x = sum ytilde_i/v_i, n_x.  vbar = 1/a, ybar = b/a."""
    arm_ids = np.asarray(arm_ids, int)
    v = np.asarray(variance, float)
    a = np.bincount(arm_ids, weights=1.0 / v, minlength=n_arms)
    b = np.bincount(arm_ids, weights=np.asarray(y_tilde, float) / v, minlength=n_arms)
    return a, b, np.bincount(arm_ids, minlength=n_arms)
