"""Static counterexample to equal minimizers for symmetric/signed design widths.

This is a constructed five-minute algebra check, not a preregistered
experimental cell. No rewards are drawn and no policy is executed.
"""
from __future__ import annotations

from itertools import combinations
import json
import math

import numpy as np

from bo_research.crkpe.signed_envelope import signed_envelope_grouped, symmetric_envelope


def positive_counts(total, arms):
    """Enumerate allocations with each active arm observed at least once."""
    if arms == 1:
        yield (total,)
    else:
        for c in range(1, total - arms + 2):
            for tail in positive_counts(total - c, arms - 1):
                yield (c, *tail)


def fixture():
    x = np.array([0.0, 0.12, 0.34, 0.71], dtype=np.float64)
    ell, n, cap, lam = .45, 8, 2, 1.0
    B, sigma, delta = 1.5, .25, .10
    db = (x[:, None] - x[None, :]) / ell
    G = np.exp(-.5 * db**2)
    F = np.linalg.cholesky(G)
    k = len(F)
    H = np.column_stack([F[i] - F[j] for i, j in combinations(range(k), 2)])
    q = math.sqrt(2 * math.log(4 * k * k / delta))
    L = B + sigma * math.sqrt(2 * math.log(4 * n / delta))
    candidates = []
    for cc in positive_counts(n, k):
        counts = np.asarray(cc, dtype=np.int64)
        R = np.linalg.cholesky(lam * np.eye(k) + (F.T * counts) @ F)
        v = np.linalg.solve(R.T, np.linalg.solve(R, H))
        w = (F @ v).T
        base = B * lam * np.linalg.norm(v, axis=0) + sigma * q * np.sqrt((w * w * counts).sum(axis=1))
        sym = max(symmetric_envelope(np.repeat(a, counts), cap=cap, clip=L, base=b) for a, b in zip(w, base))
        exact = max(signed_envelope_grouped(a, counts, cap=cap, clip=L, base=b) for a, b in zip(w, base))
        candidates.append({"counts": cc, "symmetric": sym, "signed": exact})
    old = min(candidates, key=lambda row: (row["symmetric"], row["counts"]))
    new = min(candidates, key=lambda row: (row["signed"], row["counts"]))
    return {
        "scope": "constructed finite static certificate, no reward or regret",
        "x": x.tolist(), "lengthscale": ell, "n": n, "C": cap, "lambda": lam, "min_offdiag_G": float(G[np.triu_indices(k, 1)].min()),
        "allocations": len(candidates), "symmetric_minimizer": old, "signed_minimizer": new,
        "relative_signed_saving": 1.0 - new["signed"] / old["signed"],
    }


if __name__ == "__main__":
    print(json.dumps(fixture(), sort_keys=True, indent=2))
