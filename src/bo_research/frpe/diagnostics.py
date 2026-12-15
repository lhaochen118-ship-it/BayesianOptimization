"""Epoch diagnostics helpers (coverage of the epoch confidence bands, read from the logger side only)."""
from __future__ import annotations

import numpy as np


def epoch_coverage(policy, f):
    """For each completed epoch: max over the previous active set of |mu - f| / sd versus the width used."""
    out = []
    for e in policy.epochs:
        act = e["active_prev"]
        r = np.abs(e["mu"][act] - f[act]) / np.maximum(e["sd"][act], 1e-300)
        out.append({"h": e["h"], "max_ratio": float(r.max()), "width": e["width"], "covered": bool(r.max() <= e["width"]),
                    "opt_retained": bool(int(np.argmax(f)) in set(policy.active.tolist()) or e is not policy.epochs[-1])})
    return out
