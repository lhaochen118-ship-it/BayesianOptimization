"""Exploratory (not preregistered W1): archive certificates and soft-lambda."""
import numpy as np

try:
    from .prototype import CRKPE, certificate, epoch_lambda, make_design
except ImportError:
    from crkpe import CRKPE, certificate, epoch_lambda, make_design


def _tol(x):
    return 64 * np.finfo(np.float64).eps * max(1., float(np.max(np.abs(x))))


def gap_closure(upper):
    """Min-plus closure, or None on a negative cycle; used only with valid U."""
    out = np.array(upper, float, copy=True)
    if out.ndim != 2 or out.shape[0] != out.shape[1] or not np.isfinite(out).all():
        raise ValueError("expected finite nonempty square directed upper bounds")
    if not len(out):
        raise ValueError("empty upper bounds")
    tol = _tol(out)
    if (np.diag(out) < -tol).any():
        return None
    np.fill_diagonal(out, 0.)
    for k in range(len(out)):
        rhs = out[:, k:k+1] + out[k:k+1, :] + tol
        out = np.minimum(out, rhs)
        if (np.diag(out) < -tol).any():
            return None
    np.fill_diagonal(out, 0.)
    return out


class ArchiveSigned(CRKPE):
    """Intersect old/new valid bounds and compose paths. No alpha spending needed
    beyond base simultaneous event; not independent evidence of coverage.
    """
    label = "ArchiveSigned"

    def __init__(self, *args, **kwargs):
        if kwargs.get("mode", "signed") != "signed":
            raise ValueError("ArchiveSigned requires signed certificates")
        kwargs["mode"] = "signed"
        super().__init__(*args, **kwargs)
        self.archive_upper = self.B * np.linalg.norm(self.F[:, None] - self.F[None, :], axis=-1)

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
        old = self.archive_upper[np.ix_(prev, prev)]
        meta = {"h": self._epoch, "n": self._pos, "lambda": self._lam, "active_prev": prev,
                "qmax": self._design.qmax, "logdet": self._design.logdet, "design_hash": self._design.digest}
        closure = None
        status = "nan_no_elimination"
        if not np.isnan(self._y).any():
            fresh = certificate(self.F, prev, self._design.actions, self._y, lam=self._lam, B=self.B,
                                sigma=self.sigma, q=self.q, L=self.L, C_cap=self.C_cap, mode="signed",
                                qmax=self._design.qmax)
            U = fresh["upper"]
            pad = _tol(U)
            candidate = np.minimum(old, U + pad)
            np.fill_diagonal(candidate, 0.)
            closure = gap_closure(candidate)
            status = "archive_infeasible_no_elimination"
        if closure is not None:
            tol = _tol(closure)
            keep = np.all(closure >= -tol, axis=1)
            if keep.any():
                self.archive_upper[np.ix_(prev, prev)] = closure
                self.active = prev[keep]
                self._best = int(self.active[np.argmax(fresh["mu"][keep])])
                meta.update(fresh)
                meta.update(upper=closure.copy(), lower=-closure.T.copy(), fresh_upper=U.copy(),
                            active_next=self.active.copy(), commit_status="completed",
                            max_width=float(np.max((closure+closure.T)/2)),
                            archive_gain=float(np.max(old-closure)))
            else:
                status = "archive_empty_no_elimination"
                closure = None
        if closure is None:
            self.failures += 1
            # Reject entire offending epoch; neither state nor active set is changed.
            meta.update(active_next=prev.copy(), commit_status=status)
        self.epochs.append(meta)
        self._design = self._y = None
        self._epoch += 1

    tell = observe


class SoftLambdaSigned(CRKPE):
    """Use sqrt(lambda_n), still a frozen predictable lambda >= 1 by epoch.
    Fixed-design certificate applies; base method's regret rate is not inherited.
    """
    label = "SoftLambdaSigned"

    def __init__(self, *args, **kwargs):
        if kwargs.get("mode", "signed") != "signed":
            raise ValueError("SoftLambdaSigned requires signed certificates")
        kwargs["mode"] = "signed"
        super().__init__(*args, **kwargs)

    def _begin(self):
        n = 2 ** self._epoch
        if self._seen + n > self.T or self.active.size == 1:
            return
        self._lam = np.sqrt(epoch_lambda(n, self.C_cap, self.exponent, self.regularization))
        self._design = make_design(self.F, self.active, n, self._lam)
        self._pos, self._y = 0, np.empty(n, dtype=np.float64)

