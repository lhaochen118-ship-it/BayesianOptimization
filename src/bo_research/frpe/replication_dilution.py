"""P1: Replication-Dilution bound |cbar_x|/sqrt(vbar_x) <= Z_rep C_x / sqrt(n_x)  (proof: reports/FRPE_THEORY.md)."""
from __future__ import annotations

import math


def replication_dilution_bound(n, c_count, A1, A2, sigma):
    """Z_rep * c_count / sqrt(n).  Takes counts only; never reads masks."""
    if n <= 0:
        raise ValueError("n must be >= 1")
    return math.sqrt(2.0) * max(A1, sigma * A2) * c_count / math.sqrt(n)


def sharp_bound(n, c_count, A1, A2, sigma):
    """The two-case bound before the common envelope: min(A1 sqrt(C), sigma A2 C / sqrt((n-C)) [if C<n])."""
    b1 = A1 * math.sqrt(c_count)
    b2 = sigma * A2 * c_count / math.sqrt(n - c_count) if c_count < n else math.inf
    return min(b1, b2)
