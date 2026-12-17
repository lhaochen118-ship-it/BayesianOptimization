"""Pure CR-KPE scorer. Evaluator-only clean values must not enter a policy."""
from __future__ import annotations

from collections import Counter
import math

import numpy as np


def _ids(raw, K, key):
    ids = np.asarray(raw)
    if ids.ndim != 1 or not len(ids) or ids.dtype.kind not in "iu":
        raise ValueError(f"{key}: expected nonempty integer IDs")
    if np.any((ids < 0) | (ids >= K)) or len(np.unique(ids)) != len(ids):
        raise ValueError(f"{key}: duplicate or invalid arm")
    return ids


def score_run(f, trace_arms, epochs, final_active, *, normalization_B, tol=1e-10):
    """Score pair (and optional per-arm point) certificates without fitting.

    Lower/upper matrices refer to ordered f[i]-f[j] over active_prev. Failed
    or null epochs never contribute a coverage success. Optimum retention
    accepts *any* tied mathematically optimal arm.
    """
    f = np.asarray(f, dtype=np.float64)
    if f.ndim != 1 or not len(f) or not np.isfinite(f).all():
        raise ValueError("finite 1D objective required")
    if not math.isfinite(normalization_B) or normalization_B <= 0 or not math.isfinite(tol) or tol < 0:
        raise ValueError("invalid scoring normalizer or tolerance")
    K = len(f)
    played = np.asarray(trace_arms)
    if played.ndim != 1 or not len(played) or played.dtype.kind not in "iu" or np.any((played < 0) | (played >= K)):
        raise ValueError("expected a complete nonempty trace of valid integer arms")
    final = set(_ids(final_active, K, "final_active").tolist())
    opt = set(np.flatnonzero(f == f.max()).tolist())
    optimum_retained = bool(opt & final)
    previous = set(range(K))
    pair_blocks, point_blocks, invalid = [], [], 0
    pair_total = pair_missed = point_total = point_missed = 0
    optimum_violations = 0
    for epoch in epochs:
        if epoch.get("commit_status") != "completed":
            invalid += 1
            continue
        a = _ids(epoch["active_prev"], K, "active_prev")
        nxt = set(_ids(epoch["active_next"], K, "active_next").tolist())
        if set(a.tolist()) != previous or not nxt <= previous:
            raise ValueError("active sets do not match committed nested trace")
        previous = nxt
        optimum_violations += int(not bool(nxt & opt))
        lo, hi = np.asarray(epoch["lower"]), np.asarray(epoch["upper"])
        truth = f[a][:, None] - f[a][None, :]
        if lo.shape != truth.shape or hi.shape != truth.shape or not np.isfinite(lo).all() or not np.isfinite(hi).all():
            raise ValueError("invalid completed contrast bounds")
        if np.any(lo > hi + tol):
            raise ValueError("inverted completed contrast bounds")
        misses = (truth < lo - tol) | (truth > hi + tol)
        off_diag = ~np.eye(len(a), dtype=bool)
        pair_total += int(off_diag.sum())
        pair_missed += int(misses[off_diag].sum())
        if int(off_diag.sum()):
            pair_blocks.append(not misses[off_diag].any())
        if "point_lower" in epoch or "point_upper" in epoch:
            pl, pu = np.asarray(epoch["point_lower"]), np.asarray(epoch["point_upper"])
            if (pl.shape != a.shape or pu.shape != a.shape or not np.isfinite(pl).all()
                    or not np.isfinite(pu).all() or np.any(pl > pu + tol)):
                raise ValueError("invalid completed point bounds")
            bad = (f[a] < pl - tol) | (f[a] > pu + tol)
            point_total += len(a)
            point_missed += int(bad.sum())
            point_blocks.append(not bad.any())
    if previous != final:
        raise ValueError("final active set does not match last committed epoch")
    losses = f.max() - f[played]
    T = len(played)
    covered = [*pair_blocks, *point_blocks]
    return {
        "T": T, "regret": float(losses.sum()), "normalized_regret": float(losses.sum() / (2 * normalization_B * T)),
        "optimum_retained": optimum_retained, "optimum_violating_epochs": optimum_violations,
        "joint_coverage": bool(all(covered)) if covered and not invalid else None,
        "pair_block_coverage": None if not pair_blocks else float(np.mean(pair_blocks)),
        "point_block_coverage": None if not point_blocks else float(np.mean(point_blocks)),
        "invalid_epochs": invalid,
        "pair_total": pair_total, "pair_missed": pair_missed,
        "point_total": point_total, "point_missed": point_missed,
    }


def validate_shard_keys(rows, expected_keys, *, key_fields):
    """Reject duplicates, missing rows and unexpected rows before pairing."""
    expected = [tuple(x) for x in expected_keys]
    if len(set(expected)) != len(expected):
        raise ValueError("duplicate expected manifest keys")
    counter = Counter(tuple(row[k] for k in key_fields) for row in rows)
    duplicate = [k for k, n in counter.items() if n != 1]
    missing, extra = set(expected) - set(counter), set(counter) - set(expected)
    if duplicate or missing or extra:
        raise ValueError(f"manifest mismatch: duplicate={len(duplicate)}, missing={len(missing)}, extra={len(extra)}")


def empirical_cvar90(values):
    """Mean of worst exact 10% empirical mass, with fractional boundary."""
    x = np.sort(np.asarray(values, dtype=np.float64))[::-1]
    if x.ndim != 1 or not len(x) or not np.isfinite(x).all():
        raise ValueError("finite 1D nonempty sample required")
    mass = len(x) / 10.0
    m = int(math.floor(mass))
    return float((x[:m].sum() + (mass - m) * x[m]) / mass)


def paired_summary(rows, candidate, baseline, *, key_fields, metric="normalized_regret", tie_tol=1e-12):
    """Pair same declared replicate IDs, never average unpaired seed rows."""
    maps = {candidate: {}, baseline: {}}
    if candidate == baseline or not (math.isfinite(tie_tol) and tie_tol >= 0):
        raise ValueError("invalid comparison")
    for row in rows:
        if row["policy"] not in maps:
            continue
        key = tuple(row[k] for k in key_fields)
        target = maps[row["policy"]]
        if key in target:
            raise ValueError("duplicate paired replicate")
        value = float(row[metric])
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid/nonfinite paired regret")
        target[key] = value
    a, b = maps[candidate], maps[baseline]
    if not a or set(a) != set(b):
        raise ValueError("empty or incomplete matched replicate set")
    keys = list(a)
    av, bv = np.array([a[k] for k in keys]), np.array([b[k] for k in keys])
    d = av - bv
    return {
        "n": len(d), "mean_diff": float(d.mean()), "median_diff": float(np.median(d)),
        "aggregate_ratio": None if bv.sum() == 0 else float(av.sum() / bv.sum()),
        "wins": int((d < -tie_tol).sum()), "ties": int((np.abs(d) <= tie_tol).sum()),
        "cvar90_candidate": empirical_cvar90(av), "cvar90_baseline": empirical_cvar90(bv),
    }
