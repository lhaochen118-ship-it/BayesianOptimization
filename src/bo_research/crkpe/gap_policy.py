"""CR1: fixed-block anchor-contrast design with deterministic MVR guard.

Model/coverage/elimination inherited from the signed CR-KPE prototype. Only
reward-independent schedule construction changes; anchor is chosen from past.
"""
from dataclasses import dataclass

import numpy as np

try:
    from .prototype import CRKPE, Design, epoch_lambda, make_design
except ImportError:  # standalone clone from pinned prototype.py
    from prototype import CRKPE, Design, epoch_lambda, make_design


# Supported design search is bounded independently of measured wall time.
MAX_K, MAX_N, MAX_BATCHES = 32, 8192, 64


@dataclass(frozen=True)
class GapChoice:
    selected: Design
    mvr: Design
    gap: Design | None
    score_mvr: float | None
    score_gap: float | None
    selected_name: str
    reason: str
    ceiling_ref: float | None = None
    worst_all_gap: float | None = None


def _cov(X, counts, lam):
    p = X.shape[1]
    V = lam * np.eye(p) + X.T @ (counts[:, None] * X)
    chol = np.linalg.cholesky(V)
    return np.linalg.solve(chol.T, np.linalg.solve(chol, np.eye(p))), chol


def _top_count_scores(coeff, counts, cap):
    """Batched top-C per observation: support coefficients carry integer multiplicity.
    coeff shape [batch, support, contrast], counts shape [batch, support].
    """
    if not cap:
        return np.zeros((coeff.shape[0], coeff.shape[2]))
    weights = np.abs(coeff)
    order = np.argsort(-weights, axis=1, kind="stable")
    W = np.take_along_axis(weights, order, axis=1)
    N = np.take_along_axis(np.broadcast_to(counts[:, :, None], coeff.shape), order, axis=1)
    before = np.cumsum(N, axis=1) - N
    spent = np.minimum(N, np.maximum(cap - before, 0))
    return np.sum(W * spent, axis=1)


def radii(X, contrasts, inverses_times_contrasts, counts, *, lam, B, sigma_q, L, C):
    """Exact symmetric radii of the listed (nonzero or zero) contrasts."""
    vc = inverses_times_contrasts
    g = X @ vc
    bias = B * lam * np.linalg.norm(vc, axis=1)
    noise = sigma_q * np.sqrt(np.sum(counts[:, :, None] * g * g, axis=1))
    corrupt = 2 * L * _top_count_scores(g, counts, C)
    return bias + noise + corrupt


def _score(X, H, counts, *, lam, B, sigma_q, L, C):
    A, chol = _cov(X, counts, lam)
    ws = radii(X, H, (A @ H)[None, :, :], counts[None, :],
               lam=lam, B=B, sigma_q=sigma_q, L=L, C=C)[0]
    return float(np.max(ws)), A, chol


def choose_gap_design(F, active, anchor, n, lam, *, B, sigma, q, L, C_cap, mode="gap"):
    """Compare guarded minimax-anchor schedule versus MVR using pre-observation bounds.

    A fixed MVR prefix of length ceil(n/2) protects the global max-variance
    rate. Optimize the rest greedily in <=64 contiguous batches. Sign and
    response-dependent clipping bounds are not used to choose the schedule.
    """
    active = np.asarray(active, dtype=np.int64)
    if mode not in {"gap", "mvr"} or active.size < 2 or anchor not in active:
        raise ValueError("need at least two active arms and an active anchor")
    if np.any(active[1:] <= active[:-1]) or n < 1 or lam < 1:
        raise ValueError("active arms must be sorted/unique; n>=1 and lambda>=1")
    mvr = make_design(F, active, n, lam)
    if active.size > MAX_K or n > MAX_N:
        return GapChoice(mvr, mvr, None, None, None, "mvr", "outside_size_cap")
    X = F[active]
    H = (X[active != anchor] - F[anchor]).T
    k = active.size
    C = min(n, C_cap)
    counts_mvr = np.bincount(np.searchsorted(active, mvr.actions), minlength=k)
    opts = dict(lam=lam, B=B, sigma_q=sigma*q, L=L, C=C)
    base_score = None
    try:
        base_score, _, _ = _score(X, H, counts_mvr, **opts)
        if not np.isfinite(base_score):
            raise FloatingPointError("invalid MVR reference radius")
        if mode == "mvr":
            return GapChoice(mvr, mvr, None, base_score, None, "mvr", "mode_mvr")
        n_guard = (n + 1) // 2
        if n < 4:
            return GapChoice(mvr, mvr, None, base_score, None, "mvr", "tiny_block")
        actions = np.empty(n, dtype=np.int64)
        actions[:n_guard] = mvr.actions[:n_guard]
        counts = np.bincount(np.searchsorted(active, actions[:n_guard]), minlength=k)
        R, _ = _cov(X, counts, lam)
        chunk = max(1, (n - n_guard + MAX_BATCHES - 1) // MAX_BATCHES)
        eye = np.eye(k, dtype=np.int64)
        t = n_guard
        while t < n:
            b = min(chunk, n - t)
            Z = R @ X.T
            var = np.maximum(0., np.sum(X * Z.T, axis=1))
            gain = b / (1. + b*var)
            Vh = R @ H
            # Exact rank-one update for adding b repeated observations at each arm.
            all_vh = Vh[None] - (Z.T[:, :, None] * gain[:, None, None]) * (X @ Vh)[:, None, :]
            all_n = counts[None] + b * eye
            all_rad = radii(X, H, all_vh, all_n, **opts)
            if not np.isfinite(all_rad).all():
                raise FloatingPointError("invalid gap-design radius")
            worst = all_rad.max(axis=1)
            # Strict deterministic sort: max radius, average radius, then arm id.
            a = int(np.lexsort((active, all_rad.mean(axis=1), worst))[0])
            actions[t:t+b] = active[a]
            counts[a] += b
            R -= gain[a] * np.outer(Z[:, a], Z[:, a])
            t += b
        score, R, chol = _score(X, H, counts, **opts)
        if not np.isfinite(score):
            raise FloatingPointError("invalid final gap-design radius")
        actions.flags.writeable = False
        qmax = float(np.sqrt(max(0., np.max(np.sum(X * (X@R), axis=1)))))
        logdet = max(0., float(2. * np.log(np.diag(chol)).sum() - X.shape[1] * np.log(lam)))
        gap = Design(actions, qmax, logdet)
        i, j = np.triu_indices(k, 1)
        H_all = (X[i] - X[j]).T
        worst_all = float(radii(X, H_all, (R @ H_all)[None], counts[None], **opts).max())
        # Reference point-radius b_ref: for any x, noise and ridge terms
        # are <= (B sqrt(lambda)+sigma*q) q_mvr, and clip replacements
        # contribute <= 2 L C q_mvr^2. Use twice this point radius as an
        # explicit ceiling on every exact candidate contrast radius.
        ceiling_ref = 2. * (B*np.sqrt(lam)+sigma*q)*mvr.qmax + 4. * L*C*mvr.qmax*mvr.qmax
        ceiling_tol = 1e-11 * max(1., abs(ceiling_ref))
        if not np.isfinite(worst_all) or worst_all > ceiling_ref - ceiling_tol:
            return GapChoice(mvr, mvr, gap, base_score, score, "mvr", "exceeds_all_pair_ceiling",
                             ceiling_ref, worst_all)
        if score < base_score - 1e-11 * max(1., abs(base_score)):
            return GapChoice(gap, mvr, gap, base_score, score, "gap", "lower_worst_anchor_radius",
                             ceiling_ref, worst_all)
        return GapChoice(mvr, mvr, gap, base_score, score, "mvr", "no_radius_gain", ceiling_ref, worst_all)
    except (np.linalg.LinAlgError, FloatingPointError):
        return GapChoice(mvr, mvr, None, base_score if np.isfinite(base_score or 0.) else None,
                         None, "mvr", "numerical_fallback")


class GapDirected(CRKPE):
    """Signed CR-KPE with guarded, fixed-before-y alternative to pure MVR."""
    label = "CR1-Gap-Directed"

    def __init__(self, *args, design_mode="gap", store_shadow_actions=False, **kwargs):
        if design_mode not in {"gap", "mvr"} or kwargs.get("mode", "signed") != "signed":
            raise ValueError("known-cap signed CR-KPE with design_mode gap or mvr")
        kwargs["mode"] = "signed"
        super().__init__(*args, **kwargs)
        self.design_mode = design_mode
        self.store_shadow_actions = bool(store_shadow_actions)
        self._design_record = None

    def _begin(self):
        n = 2 ** self._epoch
        if self._seen+n > self.T or self.active.size == 1:
            return
        self._lam = epoch_lambda(n, self.C_cap, self.exponent, self.regularization)
        anchor = self.recommend()
        pair = choose_gap_design(self.F, self.active, anchor, n, self._lam, B=self.B, sigma=self.sigma,
                                 q=self.q, L=self.L, C_cap=self.C_cap, mode=self.design_mode)
        self._design = pair.selected
        self._design_record = dict(design_selected=pair.selected_name, design_reason=pair.reason, anchor=anchor,
                                   score_mvr=pair.score_mvr, score_gap=pair.score_gap, q_mvr=pair.mvr.qmax,
                                   q_gap=None if pair.gap is None else pair.gap.qmax,
                                   mvr_design_hash=pair.mvr.digest,
                                   gap_design_hash=None if pair.gap is None else pair.gap.digest,
                                   ceiling_ref=pair.ceiling_ref, worst_all_gap=pair.worst_all_gap)
        if self.store_shadow_actions:
            self._design_record["nominal_mvr_actions"] = pair.mvr.actions
            self._design_record["nominal_gap_actions"] = None if pair.gap is None else pair.gap.actions
        self._pos, self._y = 0, np.empty(n, dtype=np.float64)

    def observe(self, arm, y):
        old_len = len(self.epochs)
        super().observe(arm, y)
        if len(self.epochs) > old_len:
            self.epochs[-1].update(self._design_record)
            self._design_record = None

    tell = observe

