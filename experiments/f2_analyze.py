"""F2 analysis: merge Kaggle shards -> artifacts, paired comparisons, figures."""
import glob, json, os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir

src = sys.argv[1]
td = TestDir("F2")
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(src, "**", "F2_shard*.json"), recursive=True)):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td.write_config(cfg)
df = pd.DataFrame([{k: v for k, v in r.items() if k != "traj"} for r in res])
df.to_csv(td.path("raw_results.csv"), index=False)
rng = np.random.default_rng(0)


def paired_boot(a, b, B=5000):
    d = a - b
    bs = [np.median(rng.choice(d, len(d))) for _ in range(B)]
    return float(np.median(d)), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


agg = {"total_runs": len(df), "failed_runs": int(((df.n_fit_failed > 0) | (df.n_acq_failed > 0)).sum()),
       "expected_runs": len(cfg["benchmarks"]) * len(cfg["methods"]) * len(cfg["seeds"]), "per_benchmark": {}}
for b, s in df.groupby("benchmark"):
    piv = s.pivot(index="seed", columns="method", values="simple_regret")
    e = {m: {"median": float(piv[m].median()), "mean": float(piv[m].mean()), "std": float(piv[m].std()),
             "ci95_mean": [float(piv[m].mean() - 1.96 * piv[m].std() / np.sqrt(len(piv))), float(piv[m].mean() + 1.96 * piv[m].std() / np.sqrt(len(piv)))]}
         for m in piv.columns}
    for other in ("lengthscale", "euclidean"):
        if other in piv and "fitr" in piv:
            med, ci = paired_boot(piv["fitr"].values, piv[other].values)
            e[f"fitr_minus_{other}_median_diff"] = med; e[f"fitr_minus_{other}_ci95"] = ci
            e[f"fitr_winrate_vs_{other}"] = float((piv["fitr"] < piv[other]).mean())
    e["median_seconds"] = s.groupby("method").seconds.median().to_dict()
    agg["per_benchmark"][b] = e
td.write_json("aggregate_results.json", agg)
td.write_json("numerical_diagnostics.json", {"fit_failures": int(df.n_fit_failed.sum()), "acq_failures": int(df.n_acq_failed.sum()),
                                            "restarts_median": df.groupby("method").n_restarts.median().to_dict()})
bench = sorted(df.benchmark.unique())
fig, ax = plt.subplots(1, len(bench), figsize=(5 * len(bench), 4))
for i, b in enumerate(bench):
    for m in cfg["methods"]:
        tr = np.array([r["traj"] for r in res if r["benchmark"] == b and r["method"] == m])
        if len(tr):
            med = np.median(tr, 0); ax[i].plot(med, label=m)
            ax[i].fill_between(range(tr.shape[1]), np.percentile(tr, 25, 0), np.percentile(tr, 75, 0), alpha=0.2)
    ax[i].set_yscale("log"); ax[i].set_title(b); ax[i].set_xlabel("evaluations"); ax[i].set_ylabel("simple regret"); ax[i].legend()
plt.tight_layout(); plt.savefig(td.path("figures/simple_regret.png"), dpi=120)
td.write_manifest(0, notes=["Kaggle CPU, 3 shards x 4 processes"])
print(json.dumps(agg, default=float))
