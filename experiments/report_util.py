"""Shared finalisation for spec-v2 tests: aggregate_results.json, status.json, test_report.md, figures.
Figures follow one rule set: one y-scale per panel, a single neutral series colour for dot+CI plots (identity is
carried by the axis labels, not by colour), fixed categorical order when >1 series (max 8), thin marks."""
from __future__ import annotations

import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from bo_research.experiment_runner.artifacts import TestDir  # noqa: E402
from bo_research.experiment_runner.stats import boot_ci_mean, paired_summary  # noqa: E402

CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
EXPL = "EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request)"


def _style(ax):
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)


def _plain_log(ax, axis, ticks=None):
    """Log axis with plain-number labels: major ticks at `ticks` (or a 1-2-5 grid), no minor labels."""
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    a = ax.xaxis if axis == "x" else ax.yaxis
    lo, hi = ax.get_xlim() if axis == "x" else ax.get_ylim()
    if ticks is None:
        ticks = [m * 10.0 ** e for e in range(-6, 9) for m in (1, 2, 5)]
    t = [v for v in ticks if lo <= v <= hi]
    if len(t) > 7:
        t = [v for v in t if f"{v:g}"[0] in "15"]
    a.set_major_locator(FixedLocator(t)); a.set_minor_formatter(NullFormatter())
    a.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))


def dot_ci(path, panels, xlabel, title, logx=False):
    """panels: list of (panel_title, [(label, values array)]).  One dot (mean) + 95% bootstrap CI per label."""
    n = len(panels)
    h = max(2.2, 0.28 * max(len(p[1]) for p in panels) + 1.0)
    fig, axes = plt.subplots(1, n, figsize=(min(4.2 * n, 16), h), squeeze=False, sharey=False)
    for ax, (pt, items) in zip(axes[0], panels):
        for k, (lab, v) in enumerate(items):
            v = np.asarray(v, float); v = v[np.isfinite(v)]
            if not len(v):
                continue
            lo, hi = boot_ci_mean(v)
            ax.plot([lo, hi], [k, k], color=CAT[0], lw=2, solid_capstyle="round")
            ax.plot(v.mean(), k, "o", ms=6, color=CAT[0], mec="white", mew=1.5)
        ax.set_yticks(range(len(items))); ax.set_yticklabels([i[0] for i in items], fontsize=7.5, color=INK)
        ax.invert_yaxis(); ax.set_title(pt, fontsize=9, color=INK); ax.set_xlabel(xlabel, fontsize=8, color=INK2)
        if logx:
            ax.set_xscale("log"); _plain_log(ax, "x")
        _style(ax)
    fig.suptitle(title, fontsize=10, color=INK); fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight"); plt.close(fig)


def lines(path, panels, xlabel, ylabel, title, logx=False, logy=False):
    """panels: list of (panel_title, {series: (x, y_mean, lo, hi)}); <= 8 series, fixed order, end labels."""
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(min(4.6 * n + 1.6, 17), 3.4), squeeze=False)
    for ax, (pt, ser) in zip(axes[0], panels):
        for k, (lab, (x, y, lo, hi)) in enumerate(list(ser.items())[:8]):
            c = CAT[k]
            ax.fill_between(x, lo, hi, color=c, alpha=0.12, lw=0)
            ax.plot(x, y, color=c, lw=2, marker="o", ms=4, mec="white", mew=1, label=lab)
        ax.set_title(pt, fontsize=9, color=INK); ax.set_xlabel(xlabel, fontsize=8, color=INK2)
        ax.set_ylabel(ylabel, fontsize=8, color=INK2)
        xs = sorted({float(v) for (_, (x, *_r)) in ser.items() for v in np.atleast_1d(x)})
        if logx:
            ax.set_xscale("log"); _plain_log(ax, "x", xs if len(xs) <= 8 else None)
        if logy:
            ax.set_yscale("log"); _plain_log(ax, "y")
        ax.grid(color=GRID, lw=0.8); _style(ax)
    axes[0][-1].legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1.0))
    fig.suptitle(title, fontsize=10, color=INK); fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight"); plt.close(fig)


def paired(df, key_cols, a_sel, b_sel, metric="cum_regret", by="seed"):
    """Paired summary of metric between two row selections (dict col->value) sharing key_cols+by."""
    A = df
    for k, v in a_sel.items():
        A = A[A[k] == v]
    B = df
    for k, v in b_sel.items():
        B = B[B[k] == v]
    m = A[key_cols + [by, metric]].merge(B[key_cols + [by, metric]], on=key_cols + [by], suffixes=("_a", "_b"))
    if not len(m):
        return {"n": 0}
    return paired_summary(m[metric + "_a"].values, m[metric + "_b"].values)


def md_table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(_fmt(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def _fmt(v):
    if isinstance(v, float):
        if not np.isfinite(v):
            return "nan"
        return f"{v:.3g}" if abs(v) < 1e4 else f"{v:.3e}"
    if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, float) for x in v):
        return f"[{v[0]:.3g}, {v[1]:.3g}]"
    return str(v)


def finalize(test_id, status, hypothesis, model, seeds, total_runs, failed_runs, primary_metric, pass_rule,
             limitations, next_jobs, aggregate, report_body, label=EXPL, extra=None, interpretation=""):
    td = TestDir.__new__(TestDir)
    td.test_id = test_id
    td.dir = os.path.join(os.path.dirname(__file__), "..", "results", test_id)
    td.dir = os.path.abspath(td.dir)
    os.makedirs(os.path.join(td.dir, "figures"), exist_ok=True)
    aggregate = {"label": label, **aggregate}
    with open(os.path.join(td.dir, "aggregate_results.json"), "w") as fh:
        json.dump(aggregate, fh, indent=1, default=_jd)
    rep = [f"# {test_id} - test report", "", f"**Status: {status}**  ({label})", "",
           f"**Hypothesis (frozen before the run).** {hypothesis}", "", f"**Corruption model.** {model}", "",
           f"**Primary metric.** {primary_metric}", "", f"**Pass rule (frozen before the run).** {pass_rule}", "",
           f"**Runs.** {total_runs} total, {failed_runs} failed; seeds: {seeds}.", "",
           *(["## Interpretation", "", interpretation, ""] if interpretation else []), report_body, "",
           "## Limitations", ""] + [f"- {x}" for x in limitations] + ["", "## Next jobs allowed", ""] + \
          [f"- {x}" for x in next_jobs] + [""]
    with open(os.path.join(td.dir, "test_report.md"), "w") as fh:
        fh.write("\n".join(rep))
    td.start = None
    return td.write_status(status, hypothesis, seeds, total_runs, failed_runs, limitations, next_jobs,
                           model=model, primary_metric=primary_metric, pass_rule=pass_rule, label=label,
                           **(extra or {}))


def _jd(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)
