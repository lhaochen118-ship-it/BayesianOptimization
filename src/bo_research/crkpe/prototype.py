"""Finite, fixed-block CR-KPE. Python 3.10+, NumPy. No environment objects."""
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite, log, sqrt
import numpy as np


def factor_kernel(K):
    K = np.asarray(K, dtype=np.float64)
    if K.ndim != 2 or K.shape[0] != K.shape[1] or not K.shape[0]:
        raise ValueError("Kmat must be a nonempty square matrix")
    if not np.isfinite(K).all() or not np.allclose(K, K.T, atol=1e-12, rtol=1e-12):
        raise ValueError("Kmat must be finite and symmetric")
    if np.max(np.diag(K)) > 1.0 + 1e-12:
        raise ValueError("CR-KPE assumes k(x,x) <= 1")
    evals, evecs = np.linalg.eigh((K + K.T) / 2)
    if evals[0] < -1e-12 * max(1.0, float(evals[-1])):
        raise ValueError("Kmat must be positive semidefinite")
    good = evals > 0.0
    return evecs[:, good] * np.sqrt(evals[good])


def epoch_lambda(n, C_cap, exponent, regularization="adaptive"):
    if n < 1 or C_cap < 0 or not (0 <= exponent < 1):
        raise ValueError("invalid n, cap or exponent")
    if regularization == "fixed":
        return 1.0
    if regularization != "adaptive":
        raise ValueError("unknown regularization")
    ratio = n / max(C_cap, 1)
    m = min(float(n), max(1., ratio ** (2 / (1 + exponent))))
    return n / m


@dataclass(frozen=True)
class Design:
    actions: np.ndarray  # global arm indices, immutable
    qmax: float          # value AFTER the n queries in this design
    logdet: float        # log det(I + K_design/lambda), not half logdet

    @property
    def digest(self):
        return sha256(self.actions.astype("<i8", copy=False).tobytes()).hexdigest()


def make_design(F, active, n, lam):
    """Max marginal variance, exact-tie intent: smallest index among numerical ties."""
    active = np.asarray(active, dtype=np.int64)
    A = F[active]
    cov = A @ A.T / lam
    counts = np.zeros(active.size, dtype=np.int64)
    actions = np.empty(n, dtype=np.int64)
    logdet = 0.0
    eps = np.finfo(np.float64).eps
    for j in range(n):
        scores = np.diag(cov)
        max_q = float(np.max(scores))
        choice = int(np.flatnonzero(scores >= max_q - 16 * eps * max(max_q, 1e-300))[0])
        v = cov[:, choice].copy()
        q2 = max(0.0, float(v[choice]))
        actions[j] = active[choice]
        counts[choice] += 1
        logdet += np.log1p(q2)
        cov -= np.outer(v, v) / (1 + q2)
        if j % 2048 == 2047:
            V = lam * np.eye(F.shape[1]) + A.T @ (counts[:, None] * A)
            cov = A @ np.linalg.solve(V, A.T)
            cov = (cov + cov.T) / 2
    actions.flags.writeable = False
    return Design(actions, sqrt(max(0.0, float(np.max(np.diag(cov))))), float(logdet))


def _weighted_top_abs(vals, counts, cap):
    if not cap:
        return 0.0
    remaining = cap
    s = 0.0
    for idx in np.argsort(-np.abs(vals), kind="stable"):
        take = min(remaining, int(counts[idx]))
        s += take * abs(vals[idx])
        remaining -= take
        if not remaining:
            break
    return s


def _top_sum_nonnegative(x, cap):
    if cap == 0:
        return 0.
    if cap >= len(x):
        return float(np.sum(x))
    return float(np.partition(x, len(x) - cap)[-cap:].sum())


def _tails(clipped, inv, size, cap):
    result = []
    for j in range(size):
        v = clipped[inv == j]
        if cap == 0:
            result.append((v[:0], v[:0]))
        elif len(v) <= cap:
            result.append((v, v))
        else:
            lo = np.partition(v, cap - 1)[:cap]
            hi = np.partition(v, len(v) - cap)[-cap:]
            result.append((lo, hi))
    return result


def certificate(F, active, ids, y, *, lam, B, sigma, q, L, C_cap, mode, qmax=None):
    """Bounds for true f(active[i])-f(active[j]); support compression is exact."""
    if mode not in {"scalar", "contrast", "signed"}:
        raise ValueError("unknown certificate mode")
    n = len(ids)
    if n == 0 or np.shape(y) != (n,):
        raise ValueError("need a complete, nonempty epoch")
    # ±inf are permitted observed replacements, NaN is a hard failure.
    if np.isnan(y).any():
        raise ValueError("NaN observation: no certificate")
    clip = np.clip(y, -L, L)
    support, inv, count = np.unique(ids, return_inverse=True, return_counts=True)
    supp = F[support]
    act = F[active]
    V = lam * np.eye(F.shape[1]) + supp.T @ (count[:, None] * supp)
    chol = np.linalg.cholesky(V)
    Vact = np.linalg.solve(chol.T, np.linalg.solve(chol, act.T))
    groups = supp @ Vact
    sums = np.bincount(inv, weights=clip, minlength=len(support))
    mu = groups.T @ sums
    center = mu[:, None] - mu[None, :]
    upper = center.copy()
    increments = np.zeros_like(center)
    ncap = min(C_cap, n)
    if mode == "scalar":
        # Uniform pair width from two absolute-arm bounds.
        sd = np.sqrt(np.maximum(0., np.sum(act * Vact.T, axis=1)))
        qm = float(np.max(sd)) if qmax is None else max(float(qmax), float(np.max(sd)))
        radius = 2. * (B * sqrt(lam) + sigma * q) * qm + 4. * L * ncap * qm * qm
        increments[:] = radius
        np.fill_diagonal(increments, 0.)
    else:
        tails = _tails(clip, inv, len(support), ncap) if mode == "signed" else None
        for i in range(len(active)):
            for j in range(i):
                v = Vact[:, i] - Vact[:, j]
                coeff = groups[:, i] - groups[:, j]
                base = B * lam * np.linalg.norm(v) + sigma * q * sqrt(float(np.dot(count, coeff * coeff)))
                if mode == "contrast":
                    r = base + 2. * L * _weighted_top_abs(coeff, count, ncap)
                    increments[i, j] = increments[j, i] = r
                elif ncap > 0:
                    plus, minus = [], []
                    for c, (lo, hi) in zip(coeff, tails):
                        if c >= 0:
                            plus.append(np.maximum(0., L * abs(c) - c * lo))
                            minus.append(np.maximum(0., L * abs(c) + c * hi))
                        else:
                            plus.append(np.maximum(0., L * abs(c) - c * hi))
                            minus.append(np.maximum(0., L * abs(c) + c * lo))
                    increments[i, j] = base + _top_sum_nonnegative(np.concatenate(plus), ncap)
                    increments[j, i] = base + _top_sum_nonnegative(np.concatenate(minus), ncap)
                else:
                    increments[i, j] = increments[j, i] = base
    upper += increments
    return {"lower": -upper.T.copy(), "upper": upper, "mu": mu, "n_unique": int(len(support)),
            "max_width": float(increments.max()), "clip_count": int(np.sum(np.abs(y) > L))}


class CRKPE:
    """Box-certificate elimination with public cap; powers 1,2,4,..., no incomplete-block updates."""
    label = "CRKPE"

    def __init__(self, Kmat, sigma, T, *, B=1.5, C_cap=0, delta=.1, exponent=.25,
                 mode="contrast", regularization="adaptive"):
        self.F = factor_kernel(Kmat)
        self.K = self.F.shape[0]
        if int(T) != T or T < 1 or int(C_cap) != C_cap or C_cap < 0:
            raise ValueError("horizon and public corruption cap must be integers")
        if not all(isfinite(float(x)) for x in (B, sigma, delta, exponent)):
            raise ValueError("non-finite parameter")
        if sigma < 0. or B < 0. or not (0. < delta < 1.) or not (0. <= exponent < 1.):
            raise ValueError("require sigma>=0, B>=0, 0<delta<1, 0<=exponent<1")
        if mode not in {"scalar", "contrast", "signed"} or regularization not in {"fixed", "adaptive"}:
            raise ValueError("non-registered mode")
        self.T, self.C_cap = int(T), int(C_cap)
        self.B, self.delta, self.sigma = float(B), float(delta), float(sigma)
        self.exponent, self.mode = float(exponent), mode
        self.regularization = regularization
        self.active = np.arange(self.K, dtype=np.int64)
        self.epochs = []
        self.failures = 0
        self.q = sqrt(2. * log(4. * self.K * self.K * self.T.bit_length() / self.delta))
        self.L = self.B + self.sigma * sqrt(2. * log(4. * self.T / self.delta))
        self._best = 0
        self._design = self._unobserved = None
        self._pos = self._seen = self._epoch = 0
        self._y = None

    def _begin(self):
        n = 2 ** self._epoch
        if self._seen + n > self.T or self.active.size == 1:
            return
        self._lam = epoch_lambda(n, self.C_cap, self.exponent, self.regularization)
        self._design = make_design(self.F, self.active, n, self._lam)
        self._pos, self._y = 0, np.empty(n, dtype=np.float64)

    def select(self, t=None):
        if self._unobserved is not None:
            raise RuntimeError("select called twice without observe")
        if self._seen >= self.T or (t is not None and t != self._seen + 1):
            raise ValueError("round index outside policy sequence")
        if self._design is None:
            self._begin()
        arm = self._best if self._design is None else int(self._design.actions[self._pos])
        self._unobserved = arm
        return arm

    ask = select

    def observe(self, arm, y):
        if self._unobserved is None or int(arm) != self._unobserved:
            raise ValueError("arm does not match pending select")
        self._unobserved = None
        self._seen += 1
        if self._design is None:
            return
        self._y[self._pos] = y
        self._pos += 1
        if self._pos < len(self._y):
            return
        prev = self.active.copy()
        meta = {"h": self._epoch, "n": self._pos, "lambda": self._lam, "active_prev": prev,
                "qmax": self._design.qmax, "logdet": self._design.logdet, "design_hash": self._design.digest}
        if np.isnan(self._y).any():
            self.failures += 1
            meta.update(active_next=prev.copy(), commit_status="nan_no_elimination")
        else:
            b = certificate(self.F, prev, self._design.actions, self._y, lam=self._lam, B=self.B,
                            sigma=self.sigma, q=self.q, L=self.L, C_cap=self.C_cap, mode=self.mode,
                            qmax=self._design.qmax)
            upper = b["upper"]
            tol = 32 * np.finfo(np.float64).eps * max(1., float(np.max(np.abs(upper))))
            keep = np.all(upper >= -tol, axis=1)
            if not keep.any():
                self.failures += 1
                keep[:] = True
                status = "invalid_empty_no_elimination"
            else:
                status = "completed"
            self.active = prev[keep]
            score = b["mu"][keep]
            self._best = int(self.active[np.argmax(score)])
            meta.update(b, active_next=self.active.copy(), commit_status=status)
        self.epochs.append(meta)
        self._design = self._y = None
        self._epoch += 1

    tell = observe

    def recommend(self):
        return self._best

