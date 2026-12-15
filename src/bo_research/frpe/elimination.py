from __future__ import annotations

import numpy as np


def eliminate(active, mu, sd, width):
    act = np.asarray(active, int)
    ucb, lcb = mu[act] + width * sd[act], mu[act] - width * sd[act]
    keep = ucb >= lcb.max()
    return act[keep], ucb, lcb
