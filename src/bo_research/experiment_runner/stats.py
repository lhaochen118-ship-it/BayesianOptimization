"""Paired statistics (00_AGENT_PROTOCOL §4): paired bootstrap 95% CIs (differences and ratios of means),
mean AND median, win rate, Wilcoxon signed-rank p-values and Holm correction."""
from __future__ import annotations

import numpy as np
from scipy.stats import wilcoxon


def paired_summary(a, b, n_boot: int = 10000, seed: int = 0, lower_is_better: bool = True) -> dict:
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    n = len(a)
    if n == 0:
        return {"n": 0}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, (n_boot, n))
    d = a - b
    bd = d[idx].mean(1)
    ma, mb = a[idx].mean(1), b[idx].mean(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        br = ma / mb
    win = (a < b) if lower_is_better else (a > b)
    tie = a == b
    try:
        p = float(wilcoxon(a, b, zero_method="zsplit").pvalue) if np.any(d != 0) else 1.0
    except ValueError:
        p = float("nan")
    return {"n": int(n), "mean_a": float(a.mean()), "mean_b": float(b.mean()), "median_a": float(np.median(a)),
            "median_b": float(np.median(b)), "mean_diff": float(d.mean()),
            "diff_ci": [float(np.quantile(bd, 0.025)), float(np.quantile(bd, 0.975))],
            "median_diff": float(np.median(d)),
            "ratio_of_means": float(a.mean() / b.mean()) if b.mean() != 0 else float("nan"),
            "ratio_ci": [float(np.nanquantile(br, 0.025)), float(np.nanquantile(br, 0.975))],
            "win_rate": float((win.sum() + 0.5 * tie.sum()) / n), "wilcoxon_p": p}


def holm(pvals: dict) -> dict:
    """Holm step-down adjusted p-values for a dict name -> p."""
    items = sorted(((p, k) for k, p in pvals.items() if np.isfinite(p)))
    m = len(items)
    out, running = {}, 0.0
    for r, (p, k) in enumerate(items):
        running = max(running, min(1.0, (m - r) * p))
        out[k] = running
    for k, p in pvals.items():
        out.setdefault(k, float("nan"))
    return out


def boot_ci_mean(x, n_boot=10000, seed=0):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return [float("nan")] * 2
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), (n_boot, len(x)))].mean(1)
    return [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]
