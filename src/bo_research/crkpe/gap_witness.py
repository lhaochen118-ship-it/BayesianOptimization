"""Fixed-design grouped linear contrast certificates (NumPy, SciPy).
All group coefficients are totals, i.e. each of n_j repetitions has w_j=v_j/n_j.
A candidate's exact certificate is recomputed; SciPy's objective is not trusted.
The SLSQP epigraph solver is heuristic numerically, never a proof of optimality.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.optimize import minimize


@dataclass(frozen=True)
class Witness:
    weights: np.ndarray
    width: float
    source: str
    solver_success: bool
    solver_message: str
    bias: float
    noise: float
    attack: float


def _top(repeat_value, counts, cap):
    """Sum the cap largest nonnegative values with multiplicity counts."""
    left = cap
    total = 0.
    for j in np.argsort(-repeat_value, kind="stable"):
        if left == 0:
            break
        k = min(left, int(counts[j]))
        total += k * float(repeat_value[j])
        left -= k
    return total


def _validate(F, counts, h, C, B, noise_coeff, L, lam):
    F = np.asarray(F, dtype=float)
    counts = np.asarray(counts)
    h = np.asarray(h, dtype=float)
    if (F.ndim != 2 or F.shape[0] == 0 or counts.shape != (len(F),)
            or counts.dtype.kind not in "iu" or np.any(counts <= 0)
            or h.shape != (F.shape[1],) or not np.isfinite(F).all()
            or not np.isfinite(h).all()):
        raise ValueError("expected finite m×rank features, h of length rank, and positive integer counts")
    if not isinstance(C, (int, np.integer)) or isinstance(C, (bool, np.bool_)) or C < 0:
        raise ValueError("C must be a nonnegative integer")
    if not all(math.isfinite(x) and x >= 0 for x in (B, noise_coeff, L)) or not math.isfinite(lam) or lam <= 0:
        raise ValueError("invalid certificate constants")
    C = min(C, sum(map(int, counts)))
    return F, counts, h, C


def width(F, counts, h, w, C, B, noise_coeff, L):
    """Return (full width, bias, noise, attack); w is a vector of group totals."""
    w = np.asarray(w, float)
    bias = B * float(np.linalg.norm(h - F.T @ w))
    noise = noise_coeff * float(np.linalg.norm(w / np.sqrt(counts)))
    attack = 2 * L * _top(np.abs(w) / counts, counts, C)
    return bias + noise + attack, bias, noise, attack


def solve_witness(F, counts, h, C, B, noise_coeff, L, lam=1., *, maxiter=300):
    """SLSQP epigraph solve plus verified KRR/zero fallback.

    Used at block start, before any current-block rewards. `noise_coeff=sigma*q`.
    `solver_success` is not a certificate of near-optimality. `width` always
    reports the feasible witness's radius, never a trust in primal/dual status.
    """
    F, counts, h, C = _validate(F, counts, h, C, B, noise_coeff, L, lam)
    m = len(F)
    n = counts.astype(float)
    sqrt_n = np.sqrt(n)
    zero = np.zeros(m)
    gram = lam * np.eye(F.shape[1]) + (F.T * n) @ F
    krr = n * (F @ np.linalg.solve(gram, h))
    candidates = [("zero", zero), ("krr", krr)]
    if not np.any(h) or not (B and (noise_coeff or (C and L))):
        if B and not np.any(h):
            candidates = [("zero", zero)]
        elif B and not (noise_coeff or (C and L)):
            candidates += [("least_squares", np.linalg.lstsq(F.T, h, rcond=None)[0])]
        name, v = min(candidates, key=lambda nv: width(F, n, h, nv[1], C, B, noise_coeff, L)[0])
        val, bias, noise, attack = width(F, n, h, v, C, B, noise_coeff, L)
        return Witness(v, val, name, True, "degenerate analytic case", bias, noise, attack)
    attack_on = bool(C and L)
    size = m+2 + (1+m if attack_on else 0)
    tc = m+2
    s = slice(m+3, None)
    cost = np.zeros(size)
    cost[m:m+2] = (B, noise_coeff)
    if attack_on:
        cost[tc] = 2*L*C
        cost[s] = 2*L
    x0 = np.zeros(size)
    x0[:m] = krr
    x0[m] = np.linalg.norm(h - F.T @ krr)
    x0[m+1] = np.linalg.norm(krr / sqrt_n)
    if attack_on:
        # tau at the C-th largest per-observation magnitude, duplicates included.
        left = C
        for j in np.argsort(-np.abs(krr)/n, kind="stable"):
            if left <= counts[j]:
                x0[tc] = abs(krr[j])/n[j]
                break
            left -= counts[j]
        x0[s] = np.maximum(0., np.abs(krr)-n*x0[tc])

    def g(x):
        v = x[:m]
        out = [x[m]-np.linalg.norm(h-F.T@v), x[m+1]-np.linalg.norm(v/sqrt_n)]
        if attack_on:
            z = x[s]+n*x[tc]
            return np.r_[out, z-v, z+v]
        return np.asarray(out)

    def jac(x):
        v = x[:m]
        out = np.zeros((2+2*m*attack_on, size))
        d = h-F.T@v
        a = np.linalg.norm(d)
        bb = np.linalg.norm(v/sqrt_n)
        if a:
            out[0, :m] = F@d/a
        if bb:
            out[1, :m] = -v/n/bb
        out[0, m] = out[1, m+1] = 1.
        if attack_on:
            I = np.eye(m)
            out[2:2+m, :m] = -I
            out[2+m:, :m] = I
            out[2:, tc] = np.tile(n, 2)
            out[2:2+m, s] = out[2+m:, s] = I
        return out

    result = minimize(lambda x: np.dot(cost,x), x0, jac=lambda x: cost,
                      constraints={"type":"ineq","fun":g,"jac":jac},
                      bounds=[(None,None)]*m+[(0,None)]*(size-m),
                      method="SLSQP", options=dict(maxiter=maxiter,ftol=1e-11))
    if result.x.shape == (size,) and np.isfinite(result.x[:m]).all():
        candidates += [("slsqp", result.x[:m].copy())]
    name, v = min(candidates, key=lambda nv: width(F, n, h, nv[1], C, B, noise_coeff, L)[0])
    val, bias, noise, attack = width(F, n, h, v, C, B, noise_coeff, L)
    return Witness(v, val, name, bool(result.success), str(result.message), bias, noise, attack)

