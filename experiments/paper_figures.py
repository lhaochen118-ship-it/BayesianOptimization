"""Figures for the merged workshop paper (reports/WORKSHOP_PAPER_MERGED.md).

Figures 1-4 are drawn here from phase-1 raw results (J2/J2R, J4R, J5, F3/F3R).
Figures 5-8 are copied from existing spec-v2 test outputs (A7, B8, C3, C5), already produced by the analysis scripts.

Rules (same as report_util): one scale per axis, fixed categorical order, legend outside the data, thin marks,
text in ink colours.  Usage:  python experiments/paper_figures.py
"""
from __future__ import annotations

import os
import shutil

import numpy as np
import pandas as pd

from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

from report_util import CAT, GRID, INK, INK2, _style, plt

_FMT = FuncFormatter(lambda v, _: f"{v:g}")


def _logticks(ax, axis="x", ticks=(0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100)):
    """Readable log axis: plain-number major labels at a fixed 1-2-5 grid, no minor labels."""
    a = ax.xaxis if axis == "x" else ax.yaxis
    lo, hi = (ax.get_xlim() if axis == "x" else ax.get_ylim())
    a.set_major_locator(FixedLocator([t for t in ticks if lo <= t <= hi]))
    a.set_major_formatter(_FMT); a.set_minor_formatter(NullFormatter())

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "results")
OUT = os.path.join(ROOT, "reports", "paper_figures")


def _save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig1_influence():
    """J2 + J2R: scalar influence vs damage (anti-correlated) and the pointwise product (correlated)."""
    d = pd.concat([pd.read_csv(os.path.join(RES, t, "raw_results.csv")).assign(src=t) for t in ("J2", "J2R")])
    d["prod"] = d.oracle_influence * d.mean_geometric_factor
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4))
    for ax, col, lab in ((axes[0], "oracle_influence", "scalar influence I"),
                         (axes[1], "prod", "pointwise I × geometric factor")):
        for k, dim in enumerate(sorted(d.d.unique())):
            g = d[d.d == dim]
            ax.scatter(g[col], g.rms_mean_distortion, s=12, color=CAT[k], alpha=0.75, lw=0.4, edgecolor="white",
                       label=f"d = {dim}")
        rho = d[[col, "rms_mean_distortion"]].corr("spearman").iloc[0, 1]
        ax.set_xscale("log"); ax.set_yscale("log"); _style(ax); ax.grid(axis="y", color=GRID, lw=0.8)
        _logticks(ax, "x", (3, 10, 30, 100, 300, 1000, 3000)); _logticks(ax, "y", (3, 10, 30, 100))
        ax.set_xlabel(lab, fontsize=8, color=INK2)
        ax.set_title(f"Spearman ρ (pooled, J2 + J2R) = {rho:+.2f}", fontsize=9, color=INK)
    axes[0].set_ylabel("RMS posterior-mean distortion", fontsize=8, color=INK2)
    axes[1].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    fig.suptitle("Figure 1. The scalar influence measures the wrong thing; the pointwise product tracks damage",
                 fontsize=9.5, color=INK)
    _save(fig, "fig1_influence_vs_distortion.png")


def fig2_coverage_width():
    """J4R corrupted runs: coverage vs median width per band."""
    d = pd.read_csv(os.path.join(RES, "J4R", "raw_results.csv"))
    d = d[d.C > 0]
    bands = [("gp_ucb", "GP-UCB"), ("rcgp", "RCGP posterior"), ("count_infl", "count-inflated"),
             ("scalar_jarbo", "scalar-influence band"), ("pointwise", "pointwise certificate"),
             ("oracle_pw", "ORACLE pointwise"), ("trimmed", "trimmed GP")]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for b, lab in bands:
        x, y = d[b + "_width"].median(), d[b + "_cov"].mean()
        ax.plot(x, y, "o", ms=7, color=CAT[0], mec="white", mew=1.5)
        off = {"oracle_pw": (-6, 8, "right"), "pointwise": (6, -12, "left")}.get(b, (6, -3, "left"))
        ax.annotate(lab, (x, y), xytext=off[:2], textcoords="offset points", fontsize=7.5, color=INK, ha=off[2])
    ax.set_xscale("log"); ax.set_xlim(0.3, 600); ax.set_ylim(0.4, 1.06); _style(ax)
    _logticks(ax, "x", (0.3, 1, 3, 10, 30, 100, 300))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_xlabel("median band width (log scale)", fontsize=8, color=INK2)
    ax.set_ylabel("coverage of f", fontsize=8, color=INK2)
    ax.set_title(f"Figure 2. Certification vs trimming (J4-R, {len(d)} corrupted runs)", fontsize=9.5, color=INK)
    _save(fig, "fig2_coverage_vs_width.png")


def fig3_j5():
    """J5: median cumulative regret relative to GP-UCB, per setting."""
    d = pd.read_csv(os.path.join(RES, "J5", "raw_results.csv"))
    meth = [("rcgp_ucb", "RCGP-UCB"), ("a2rcgp", "A2RCGP"), ("trimmed_ucb", "trimmed UCB"),
            ("jarbo_loo", "JARBO-LOO"), ("jarbo_count", "JARBO-count"), ("jarbo_pw", "JARBO-pointwise"),
            ("jarbo_rw", "JARBO-reweight"), ("jarbo_oracle_clean", "ORACLE JARBO (clean I)")]
    settings = list(d.groupby(["setting", "bench", "regime"]).size().index)
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 5.6), sharey=True)
    for ax, (s, bench, regime) in zip(axes.ravel(), settings):
        g = d[d.setting == s]
        base = g[g.method == "gp_ucb"].cum_regret.median()
        for k, (m, lab) in enumerate(meth):
            r = g[g.method == m].cum_regret.median() / base
            ax.plot([1, r], [k, k], color=GRID, lw=1.5)
            ax.plot(r, k, "o", ms=6, color=CAT[0], mec="white", mew=1.5)
        ax.axvline(1, color=INK2, lw=0.8)
        rs = [g[g.method == m].cum_regret.median() / base for m, _ in meth] + [1.0]
        if max(rs) / min(rs) > 1.5:
            ax.set_xscale("log"); _style(ax); _logticks(ax, "x")
            ax.set_xlabel("median regret / GP-UCB (log)", fontsize=7.5, color=INK2)
        else:
            _style(ax); ax.xaxis.set_major_formatter(_FMT)
            ax.set_xlabel("median regret / GP-UCB", fontsize=7.5, color=INK2)
        ax.set_yticks(range(len(meth))); ax.set_yticklabels([m[1] for m in meth], fontsize=7.5, color=INK)
        ax.invert_yaxis()
        ax.set_title(f"{bench}, {regime}", fontsize=8.5, color=INK)
    fig.suptitle("Figure 3. Influence-aware acquisitions vs robust baselines (J5 pilot, 5 paired seeds, T = 100)",
                 fontsize=9.5, color=INK)
    fig.tight_layout()
    _save(fig, "fig3_j5_regret_ratio.png")


def fig4_fisher():
    """F3/F3-R: per-cell median trace ratio corrupt/clean."""
    rows = []
    for t, col, lab in (("F3", "med_tr_ratio_gp", "GP"), ("F3", "med_tr_ratio_rcgp", "RCGP"),
                        ("F3R", "med_tr_ratio_rcgp", "RCGP + median/MAD scaling")):
        f = pd.read_csv(os.path.join(RES, t, "raw_results.csv"))
        g = f.groupby(["bench", "C", "A"])[col].median()
        rows.append((lab, g.values))
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    rng = np.random.default_rng(0)
    for k, (lab, v) in enumerate(rows):
        ax.scatter(v, k + rng.uniform(-0.12, 0.12, len(v)), s=16, color=CAT[0], alpha=0.8, lw=0.5, edgecolor="white")
        ax.plot(np.median(v), k, "|", ms=18, mew=2, color=INK)
    ax.axvline(1, color=INK2, lw=0.8)
    ax.set_xscale("log"); _style(ax); _logticks(ax, "x", (1e-4, 1e-3, 1e-2, 1e-1, 1))
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8, color=INK)
    ax.invert_yaxis(); ax.set_xlabel("trace ratio of the Fisher metric, corrupted / clean (log; 1 = unchanged)",
                                     fontsize=8, color=INK2)
    ax.set_title("Figure 4. The Fisher geometry collapses under corruption (18 cells each; bar = median)",
                 fontsize=9.5, color=INK)
    _save(fig, "fig4_fisher_trace_ratio.png")


COPIES = [("A7", "clean_regret_vs_T.png", "fig5_A7_clean_regret_vs_T.png"),
          ("B8", "cum_regret.png", "fig6_B8_surrogate_ablation.png"),
          ("C3", "shift_per_corruption.png", "fig7_C3_shift_per_corruption.png"),
          ("C5", "abs_dR_vs_T.png", "fig8_C5_abs_dR_vs_T.png")]


def main():
    fig1_influence(); fig2_coverage_width(); fig3_j5(); fig4_fisher()
    for t, src, dst in COPIES:
        shutil.copyfile(os.path.join(RES, t, "figures", src), os.path.join(OUT, dst))
    print(sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
