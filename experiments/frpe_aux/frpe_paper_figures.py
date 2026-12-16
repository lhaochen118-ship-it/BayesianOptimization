"""FRPE paper figures from saved raw results (no new runs). Run from the repo root.
Writes reports/paper_figures/frpe_fig{1,2,3}_*.png.
  fig1: regret ratio vs FC[0] against T at C = 64 (F16, 30 paired seeds, both kernels), paired-bootstrap 95% CI.
  fig2: per-seed ratio policy / FC[0] (log scale): rbf 2e5 C = 8 (60 seeds, F16 + F18) vs rbf 5e5 C = 64 (30 seeds, F16).
  fig3: lock-out (F12): regret / T against T, n = 3 corrupted pulls of the best arm, 10 seeds.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter

OUT = "reports/paper_figures"
COL = {"FRPE-Med": "#257de0", "hybrid rc=5": "#f47230", "D15 (rc=1, ra=5)": "#00b894",
       "FC[0]": "#4a4a4a", "GP-UCB": "#9c9c9c", "FRPE": "#ee7fac"}
NAME = {"FRPE-Med[psi x1]": "FRPE-Med", "HYB[FC0+Med,rho=0.25,rc=5]": "hybrid rc=5",
        "HYB[FC0+Med,rho=0.25,rc=1,ra=5]": "D15 (rc=1, ra=5)", "FC[0]": "FC[0]", "GP-UCB": "GP-UCB",
        "FRPE[C,KNOWN-CAP]": "FRPE", "FRPE-Med[C,KNOWN-CAP]": "FRPE-Med"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9c9c9c", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
rng = np.random.default_rng(0)


def boot(x, y, n=2000):
    i = rng.integers(0, len(x), (n, len(x)))
    r = x[i].mean(1) / y[i].mean(1)
    return x.mean() / y.mean(), *np.quantile(r, [0.025, 0.975])


def fig1():
    d = pd.read_csv("results/FRPE/F16/raw_results.csv")
    d = d[d.C == 64]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, k, title in zip(axes, ["rbf", "matern32"], ["RBF", "Matérn-3/2"]):
        g = d[d.kernel == k]
        for p in ["FRPE-Med[psi x1]", "HYB[FC0+Med,rho=0.25,rc=5]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]:
            pts = []
            for T, h in g.groupby("T"):
                pv = h.pivot_table(index="seed", columns="policy", values="regret")
                pts.append((T, *boot(pv[p].values, pv["FC[0]"].values)))
            a = np.array(pts)
            ax.plot(a[:, 0], a[:, 1], "-o", color=COL[NAME[p]], lw=2, ms=4, label=NAME[p])
            ax.fill_between(a[:, 0], a[:, 2], a[:, 3], color=COL[NAME[p]], alpha=0.15, lw=0)
        ax.axhline(1, color="#4a4a4a", lw=1, ls="--")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xticks([5e4, 2e5, 5e5]); ax.set_xticklabels(["5e4", "2e5", "5e5"])
        ax.set_yticks([0.25, 0.5, 1, 2]); ax.set_yticklabels(["0.25", "0.5", "1", "2"])
        ax.xaxis.set_minor_formatter(NullFormatter()); ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_title(f"{title}, C = 64", fontsize=9); ax.set_xlabel("horizon T")
    axes[0].set_ylabel("regret / FC[0] regret\n(ratio of means, 95% CI)")
    axes[1].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Below 1 = better than FC[0]. F16, 30 paired seeds, K = 32, plateau-target adversary", fontsize=8,
                 color="#4a4a4a", y=0.99)
    fig.tight_layout(); fig.savefig(f"{OUT}/frpe_fig1_ratio_vs_T_C64.png", dpi=200); plt.close(fig)


def fig2():
    f16 = pd.read_csv("results/FRPE/F16/raw_results.csv"); f16 = f16[f16.kernel == "rbf"]
    a = pd.concat([pd.read_csv("results/FRPE/F18/raw_results.csv"), f16[(f16["T"] == 200000) & (f16.C == 8)]])
    b = f16[(f16["T"] == 500000) & (f16.C == 64)]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, g, title in zip(axes, [a, b], ["rbf, T = 2e5, C = 8 (60 seeds)", "rbf, T = 5e5, C = 64 (30 seeds)"]):
        pv = g.pivot_table(index="seed", columns="policy", values="regret")
        pols = [p for p in ["FRPE-Med[psi x1]", "HYB[FC0+Med,rho=0.25,rc=5]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"] if p in pv]
        for j, p in enumerate(pols):
            r = (pv[p] / pv["FC[0]"]).values
            x = j + rng.uniform(-0.18, 0.18, len(r))
            ax.scatter(x, r, s=10, color=COL[NAME[p]], alpha=0.7, lw=0)
            ax.plot([j - 0.28, j + 0.28], [np.median(r)] * 2, color="#1a1a1a", lw=2)
            mr = pv[p].mean() / pv["FC[0]"].mean()
            ax.plot(j + 0.34, mr, marker="D", color="#1a1a1a", ms=5, mfc="white")
        ax.axhline(1, color="#4a4a4a", lw=1, ls="--")
        ax.set_yscale("log"); ax.set_xticks(range(len(pols))); ax.set_xticklabels([NAME[p] for p in pols], fontsize=8)
        ax.set_title(title, fontsize=9)
    axes[0].set_ylabel("per-seed regret / FC[0] regret")
    axes[1].text(0.98, 0.02, "bar = median per-seed ratio\n◇ = ratio of means", transform=axes[1].transAxes,
                 ha="right", va="bottom", fontsize=7.5, color="#4a4a4a")
    fig.suptitle("Small C: the mean win comes from FC[0]'s heavy tail. Long T, C = 64: the win holds seed by seed",
                 fontsize=8, color="#4a4a4a", y=0.99)
    fig.tight_layout(); fig.savefig(f"{OUT}/frpe_fig2_per_seed_ratios.png", dpi=200); plt.close(fig)


def fig3():
    d = pd.read_csv("results/FRPE/F12/raw_results.csv")
    d = d[d.n_corrupt == 3]
    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    for p in ["FC[0]", "GP-UCB", "FRPE[C,KNOWN-CAP]", "FRPE-Med[C,KNOWN-CAP]", "HYB[FC0+Med,rho=0.25,rc=5]",
              "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]:
        g = d[d.policy == p].groupby("T").regret_over_T.mean()
        ls = "--" if p == "GP-UCB" else "-"
        ax.plot(g.index, g.values, ls, marker="o", ms=4, lw=2, color=COL[NAME[p]], label=NAME[p])
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("horizon T"); ax.set_ylabel("regret / T (10 seeds)")
    ax.annotate("FC[0] and GP-UCB overlap: 0.5 (linear)", (1e3, 0.5), xytext=(1.3e3, 0.28), fontsize=7.5, color="#4a4a4a")
    ax.set_title("Lock-out (F12): 3 in-plateau replacements of the best arm", fontsize=9)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left", bbox_to_anchor=(0, 0.02))
    fig.tight_layout(); fig.savefig(f"{OUT}/frpe_fig3_lockout.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig1(); fig2(); fig3()
    print("written:", sorted(f for f in os.listdir(OUT) if f.startswith("frpe_")))
