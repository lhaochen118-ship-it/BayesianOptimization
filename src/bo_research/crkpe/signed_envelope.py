"""Exact pre-observation envelope of the signed clipping-box half-width.

Fix n weights w, clipping radius L, corruption count cap C, and a nonnegative
precomputed bias+noise radius A. With S_C the sum of largest C entries,
the realized half-width at clipped observations z is

    A + [S_C(L |w| - w*z) + S_C(L |w| + w*z)] / 2.

The supremum over z in [-L,L]^n is A + L S_min(2C,n)(|w|). For any z, take the
union of the two maximizing supports (<=2C indices); an index contributes
at most 2 L |w_i| to their sum, even if selected by both. For attainment,
split the top min(2C,n) indices into disjoint sets of size <=C, then choose
each coordinate's endpoint sign to realize 2 L |w_i| in its assigned sum.

This is exact for the clipping-box relaxation of a fixed design and fixed
contrast, not for a joint RKHS/noise feasible set or a post-y choice of
weights. It extends to a maximum over finitely many fixed contrasts by
commuting the two maxima, not to simultaneous attainability or a mean over
contrasts. It does not change the coverage event, solve design optimality,
or imply regret gains. Forced-bad or coordinate-dependent clips are outside
the interface. Zero counts and cap larger than the available sample saturate
as expected.
"""
from __future__ import annotations

from numbers import Integral
import math

import numpy as np


def _cap(value: int) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral) or value < 0:
        raise ValueError("cap must be a nonnegative integer")
    return int(value)


def _radius(name, value):
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a nonnegative finite scalar")
    return value


def _vector(name, values):
    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim != 1 or not np.isfinite(arr).all():
        raise ValueError(f"{name} must be a finite 1D array")
    return arr


def _top(values: np.ndarray, count: int) -> float:
    if count == 0 or len(values) == 0:
        return 0.0
    if count >= len(values):
        return float(values.sum(dtype=np.float64))
    return float(np.partition(values, len(values) - count)[-count:].sum(dtype=np.float64))


def _finite_result(result: float) -> float:
    if not math.isfinite(result):
        raise OverflowError("half-width is not representable in float64")
    return result


def signed_half_width(weights, observations, *, cap: int, clip: float, base: float = 0.0) -> float:
    """Reference half-width after clipped observations, for tests/audits."""
    w = _vector("weights", weights)
    z = _vector("observations", observations)
    C, L, A = _cap(cap), _radius("clip", clip), _radius("base", base)
    if w.shape != z.shape or np.any(np.abs(z) > L):
        raise ValueError("observations must match weights and be within the clipping box")
    if C == 0 or L == 0:
        return A
    bound = L * np.abs(w)
    prod = w * z
    return _finite_result(A + .5 * _top(bound - prod, C) + .5 * _top(bound + prod, C))


def signed_envelope(weights, *, cap: int, clip: float, base: float = 0.0) -> float:
    """Exact pre-y max signed half-width over observations in the clip box."""
    w = _vector("weights", weights)
    C, L, A = _cap(cap), _radius("clip", clip), _radius("base", base)
    if C == 0 or L == 0:
        return A
    return _finite_result(A + L * _top(np.abs(w), min(2 * C, len(w))))


def symmetric_envelope(weights, *, cap: int, clip: float, base: float = 0.0) -> float:
    """Existing two-sided symmetric top-C radius, for diagnostics only."""
    w = _vector("weights", weights)
    C, L, A = _cap(cap), _radius("clip", clip), _radius("base", base)
    if C == 0 or L == 0:
        return A
    return _finite_result(A + L * (2.0 * _top(np.abs(w), min(C, len(w)))))


def signed_envelope_grouped(group_weights, counts, *, cap: int, clip: float, base: float = 0.0) -> float:
    """Same exact envelope with repeated observations represented by counts.

    A unique design arm may represent many independent clipped observations.
    Each occurrence spends one of the 2*C slots, not one slot per unique arm.
    """
    w = _vector("group_weights", group_weights)
    counts = np.asarray(counts)
    if counts.shape != w.shape or counts.dtype.kind not in "iu" or np.any(counts < 0):
        raise ValueError("counts must be matching nonnegative integer multiplicities")
    C, L, A = _cap(cap), _radius("clip", clip), _radius("base", base)
    if C == 0 or L == 0:
        return A
    remaining, top = 2 * C, 0.0
    size = np.abs(w)
    for i in np.argsort(-size, kind="stable"):
        use = min(int(counts[i]), remaining)
        top += use * float(size[i])
        remaining -= use
        if not remaining:
            break
    return _finite_result(A + L * top)
