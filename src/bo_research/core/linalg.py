"""SPD linear algebra helpers (float64, Cholesky only, logged jitter policy).

Established: Cholesky solves of SPD systems; no explicit inverses are formed.
"""
from __future__ import annotations

import torch

JITTER_SCHEDULE = (0.0, 1e-12, 1e-10, 1e-8, 1e-6)


class JitterLog:
    """Collects jitter/failed-Cholesky events so numerical failures are never silent."""

    def __init__(self):
        self.events = []

    def add(self, **kw):
        self.events.append(kw)


GLOBAL_LOG = JitterLog()


def safe_cholesky(A: torch.Tensor, log: JitterLog | None = None, tag: str = "") -> torch.Tensor:
    log = log or GLOBAL_LOG
    A = 0.5 * (A + A.transpose(-1, -2))
    scale = A.diagonal(dim1=-2, dim2=-1).abs().mean().clamp_min(1e-300)
    for j in JITTER_SCHEDULE:
        L, info = torch.linalg.cholesky_ex(A + j * scale * torch.eye(A.shape[-1], dtype=A.dtype, device=A.device))
        if int(info.max()) == 0:
            if j > 0:
                log.add(tag=tag, jitter_rel=j, n=A.shape[-1])
            return L
        log.add(tag=tag, failed_jitter_rel=j, n=A.shape[-1])
    raise torch.linalg.LinAlgError(f"Cholesky failed after jitter schedule ({tag})")


def chol_solve(L: torch.Tensor, B: torch.Tensor) -> torch.Tensor:
    vec = B.dim() == 1
    if vec:
        B = B.unsqueeze(-1)
    X = torch.cholesky_solve(B, L)
    return X.squeeze(-1) if vec else X


def solve_spd(S: torch.Tensor, B: torch.Tensor, log: JitterLog | None = None, tag: str = "") -> torch.Tensor:
    return chol_solve(safe_cholesky(S, log, tag), B)


def conditional_covariance(K_AA, K_AB, K_BB, log=None):
    """Schur complement K_AA - K_AB K_BB^{-1} K_BA (K_BB SPD)."""
    L = safe_cholesky(K_BB, log, "cond_cov")
    W = torch.linalg.solve_triangular(L, K_AB.transpose(-1, -2), upper=False)
    return K_AA - W.transpose(-1, -2) @ W


def cond_number(A: torch.Tensor) -> float:
    ev = torch.linalg.eigvalsh(0.5 * (A + A.T))
    return float(ev.max() / ev.min().clamp_min(1e-300)) if float(ev.min()) > 0 else float("inf")
