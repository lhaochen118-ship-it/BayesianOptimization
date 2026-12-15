"""Input-only rare-switching design (RGP-PE Algorithm 1 lines 4-13) on the active set; no rewards are used."""
from __future__ import annotations

import math

import numpy as np


def rare_switching_design(Kmat, active, l, sigma2, eta, psi):
    """Returns dict with design sequence, distinct set S, repeat counts n(x) = ceil(l max(xi(x), psi)),
    number of switches, design log-det and the input-only design sd over the active set after the l design points.
    Determinant rule: switch reference when det(I + K_design/sigma2) > eta * det(at reference)."""
    act = np.asarray(active, int)
    Ka = Kmat[np.ix_(act, act)].copy()
    S = Ka.copy()                       # current design covariance over the active set
    sd_ref = np.sqrt(np.clip(np.diag(S), 0, None))
    ld, ld_ref, switches = 0.0, 0.0, 0
    seq = []
    for _ in range(l):
        j = int(np.argmax(sd_ref))      # frozen reference sd; ties -> lowest index (deterministic)
        seq.append(int(act[j]))
        k = S[:, j].copy()
        s = k[j] + sigma2
        ld += math.log1p(max(k[j], 0.0) / sigma2)
        S -= np.outer(k, k / s)
        if ld > math.log(eta) + ld_ref:
            ld_ref = ld
            sd_ref = np.sqrt(np.clip(np.diag(S), 0, None))
            switches += 1
    uniq, cnt = np.unique(seq, return_counts=True)
    m = max(1, math.ceil(l * psi - 1e-12))
    n = {int(x): int(max(c, m)) for x, c in zip(uniq, cnt)}
    return {"seq": seq, "S": [int(x) for x in uniq], "n": n, "n_min": min(n.values()), "switches": switches,
            "design_logdet": ld, "design_sd_active": np.sqrt(np.clip(np.diag(S), 0, None)),
            "epoch_len": int(sum(n.values()))}
