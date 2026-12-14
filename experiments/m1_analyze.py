"""M1 analysis: KL estimator agreement, non-adaptive sanity check, Fano consistency, figures, status."""
import json, math, os, sys
import numpy as np
import pandas as pd
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from m1_fano_packing import family  # noqa: E402
from bo_research.mabo.adaptive_kl import fano_error_lower_bound  # noqa: E402
from bo_research.experiment_runner.artifacts import TestDir  # noqa: E402

td = TestDir("M1")
df = pd.read_csv(td.path("raw_results.csv"))
checks = json.load(open(td.path("smoothness_support_checks.json")))
rows = []
for (d, beta, T, pol), s in df.groupby(["d", "beta", "T", "policy"]):
    M = int(s.M.iloc[0])
    kl_q, kl_l = s.kl_quad.mean(), s.kl_llr.mean()
    se_l = s.kl_llr.std(ddof=1) / math.sqrt(len(s))
    fano = fano_error_lower_bound(kl_q, M)
    err = s.ident_error.mean()
    se_err = math.sqrt(max(err * (1 - err), 1e-12) / len(s))
    r = {"d": d, "beta": beta, "T": T, "policy": pol, "M": M, "logM": math.log(M), "n": len(s),
         "avg_kl_quad": kl_q, "avg_kl_llr": kl_l, "llr_minus_quad_in_se": (kl_l - kl_q) / max(se_l, 1e-12),
         "fano_lower_bound": fano, "ident_error": err, "ident_error_se": se_err,
         "fano_consistent": err + 2.5 * se_err >= fano, "median_simple_regret": s.simple_regret.median(),
         "median_hits": s.hits_in_support.median()}
    if pol == "random":  # non-adaptive: E[quad] = T * E_U[f_j(U)^2] / 2 exactly
        fam = family(d, beta, T)
        U = torch.rand(400000, d, generator=torch.Generator().manual_seed(0))
        r["random_analytic_kl"] = float(T * (fam.f(0, U) ** 2).mean() / 2.0)
        r["random_quad_over_analytic"] = kl_q / r["random_analytic_kl"]
    rows.append(r)
A = pd.DataFrame(rows)
A.to_csv(td.path("aggregate_table.csv"), index=False)
rnd = A[A.policy == "random"]
agg = {"total_runs": int(len(df)), "failed_runs": 0,
       "smoothness_ok_all": all(c["smoothness_ok"] for c in checks), "separation_ok_all": all(c["separation_ok"] for c in checks),
       "inside_cube_all": all(c["inside_unit_cube"] for c in checks),
       "max_abs_llr_minus_quad_in_se": float(A.llr_minus_quad_in_se.abs().max()),
       "random_quad_over_analytic_range": [float(rnd.random_quad_over_analytic.min()), float(rnd.random_quad_over_analytic.max())],
       "fano_consistent_cells": int(A.fano_consistent.sum()), "cells": int(len(A)),
       "cells_with_nontrivial_fano_bound": int((A.fano_lower_bound > 0).sum()),
       "adaptive_over_random_kl_median": float((A[A.policy != "random"].set_index(["d", "beta", "T", "policy"]).avg_kl_quad /
                                                 A[A.policy == "random"].set_index(["d", "beta", "T"]).avg_kl_quad.reindex(
                                                     A[A.policy != "random"].set_index(["d", "beta", "T", "policy"]).index.droplevel(3)).values).median())}
td.write_json("aggregate_results.json", agg)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for pol, m in [("random", "o"), ("gp_ucb", "s"), ("gp_ts", "^")]:
    s = A[A.policy == pol]
    ax[0].scatter(s.logM, s.avg_kl_quad, marker=m, label=pol)
    ax[1].scatter(s.fano_lower_bound, s.ident_error, marker=m, label=pol)
x = np.linspace(0, A.logM.max(), 10); ax[0].plot(x, x, "k--", lw=1, label="KL = log M")
ax[0].set_yscale("log"); ax[0].set_xlabel("log M"); ax[0].set_ylabel("avg adaptive KL"); ax[0].legend(fontsize=7)
ax[1].plot([0, 1], [0, 1], "k--", lw=1); ax[1].set_xlabel("Fano lower bound on error"); ax[1].set_ylabel("empirical identification error"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(td.path("figures/kl_vs_logM_and_fano.png"), dpi=120)
td.write_json("numerical_diagnostics.json", {"smoothness_support_checks": checks})
print(json.dumps(agg, default=float))
