"""Adapter around the official RCGP implementation (EZZERG/RCGP @ 68bd978), used read-only.

The upstream checkout must be importable (set RCGP_ROOT or put it on sys.path). Upstream files are never modified.
Default configuration = the one used in upstream experiments/synthetic/forrester_adversarial.py (rcgp_kwargs).
"""
from __future__ import annotations

import copy
import os
import sys

import torch

RCGP_ROOT = os.environ.get("RCGP_ROOT")
if RCGP_ROOT and RCGP_ROOT not in sys.path:
    sys.path.insert(0, RCGP_ROOT)

UPSTREAM_RCGP_KWARGS = {
    "param_handling_dict": {
        "plateau_width": {"method": "manual", "value": 0.75},
        "c": {"method": "empirical_std"},
        "sigma": {"method": "fit"},
        "mean": {"method": "fit"},
    },
    "fitting_objective_type": "wloo-cv",
    "optimizer_type": "lbfgs",
    "standardize": True,
    "verbose": False,
}


def fit_rcgp(X: torch.Tensor, y: torch.Tensor, **overrides):
    from bo_framework.models.factory import create_rcgp_model
    kw = copy.deepcopy(UPSTREAM_RCGP_KWARGS)
    kw.update(overrides)
    return create_rcgp_model(X.double(), y.double().reshape(-1, 1), **kw)


def fit_standard_gp(X: torch.Tensor, y: torch.Tensor):
    from bo_framework.models.factory import create_gp_model
    return create_gp_model(X.double(), y.double().reshape(-1, 1), use_botorch_model=True, standardize=True,
                           fit_hyperparameters=True)


def rcgp_weights(model) -> torch.Tensor:
    return model.get_weights().detach().reshape(-1)


def rcgp_outliers(model) -> torch.Tensor:
    return model.detect_corruptions().reshape(-1)


def posterior_mean_var(model, Xq: torch.Tensor):
    model.eval()
    with torch.no_grad():
        p = model.posterior(Xq)
    return p.mean.reshape(-1), p.variance.reshape(-1)
