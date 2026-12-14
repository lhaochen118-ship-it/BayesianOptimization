"""J5 pilot analysis."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "J5_shard*.json"), recursive=True)):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td = TestDir("J5"); td.write_config(cfg)
df = pd.DataFrame([{k: v for k, v in r.items() if k not in ("inst_regret", "errors")} for r in res])
df.to_csv(td.path("raw_results.csv"), index=False)
failed = int(df["failed"].notna().sum()) if "failed" in df else 0
ok = df[df["failed"].isna()] if "failed" in df else df
rng = np.random.default_rng(0)
ROB = ["rcgp_ucb", "rcgp_adaptive", "a2rcgp"]
DEP = ["jarbo_loo", "jarbo_rw", "jarbo_count", "jarbo_pw", "trimmed_ucb"]
table, wins = {}, {m: [] for m in DEP}
for s_id, s in ok.groupby("setting"):
    piv = s.pivot(index="seed", columns="method", values="cum_regret")
    med = piv.median()
    best_rob = med[ROB].idxmin()
    e = {"median": med.round(2).to_dict(), "best_robust_baseline": best_rob}
    for m in DEP:
        diff = (piv[m] - piv[best_rob]) / piv[best_rob]
        bs = [np.median(rng.choice(diff.values, len(diff))) for _ in range(4000)]
        rel = float((med[m] - med[best_rob]) / med[best_rob])
        e[m] = {"rel_median_vs_best_robust": rel, "paired_rel_diff_median": float(diff.median()),
                "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], "winrate": float((piv[m] < piv[best_rob]).mean())}
        if rel <= -0.10 and e[m]["ci95"][1] < 0 and s_id != "J5-A":
            wins[m].append(s_id)
    table[s_id] = e
clean = ok[ok.setting == "J5-A"].groupby("method").cum_regret.median()
agg = {"total_runs": len(df), "failed_runs": failed, "n_failed_steps_total": int(ok.n_failed_steps.sum()), "settings": table,
       "deployable_wins_ge10pct_ci_excl_0": wins, "clean_ratio_vs_gp_ucb": (clean / clean["gp_ucb"]).round(3).to_dict(),
       "median_seconds": ok.groupby("method").seconds.median().round(1).to_dict()}
td.write_json("aggregate_results.json", agg); td.write_manifest(0, notes=["Kaggle CPU x3, upstream RCGP env"])
pd.set_option("display.width", 250)
print(pd.DataFrame({k: v["median"] for k, v in table.items()}).round(1).to_string())
print(json.dumps({"wins": wins, "clean_ratio": agg["clean_ratio_vs_gp_ucb"], "failed": failed, "failed_steps": agg["n_failed_steps_total"], "sec": agg["median_seconds"]}))
for s_id, e in table.items():
    print(s_id, e["best_robust_baseline"], {m: (round(e[m]["rel_median_vs_best_robust"], 2), [round(x, 2) for x in e[m]["ci95"]]) for m in DEP})
