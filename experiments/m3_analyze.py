"""M3 analysis."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "M3_shard*.json"), recursive=True)):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td = TestDir("M3"); td.write_config(cfg)
df = pd.DataFrame(res); df.to_csv(td.path("raw_results.csv"), index=False)
failed = int(df["failed"].notna().sum()) if "failed" in df else 0
ok = df[df["failed"].isna()] if "failed" in df else df
rng = np.random.default_rng(0)
cells = {}
for (nu, C), s in ok.groupby(["nu_true", "C_true"]):
    piv = s.pivot(index="seed", columns="strategy", values="cum_regret")
    c = {"median_R": piv.median().to_dict()}
    for st in ["adapt_beta", "adapt_C", "adapt_both", "fixed"]:
        r = (piv[st] / piv["oracle"]).dropna().values
        bs = [np.median(rng.choice(r, len(r))) for _ in range(2000)]
        c[f"G_{st}_median"] = float(np.median(r)); c[f"G_{st}_ci95"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    c["adapt_both_beats_fixed_median"] = bool(piv["adapt_both"].median() < piv["fixed"].median())
    c["adapt_both_winrate_vs_fixed"] = float((piv["adapt_both"] < piv["fixed"]).mean())
    cells[f"nu{nu}_C{C}"] = c
fw = {}
for (nu, C), s in ok[ok.strategy == "adapt_both"].groupby(["nu_true", "C_true"]):
    W = np.array(s.final_weights.tolist()); fw[f"nu{nu}_C{C}"] = {"mean_final_weights": W.mean(0).round(3).tolist(), "experts": s.experts.iloc[0]}
agg = {"total_runs": len(df), "failed_runs": failed, "cells": cells, "adapt_both_final_weights": fw,
       "median_G_adapt_both_over_cells": float(np.median([c["G_adapt_both_median"] for c in cells.values()])),
       "cells_adapt_both_beats_fixed": int(sum(c["adapt_both_beats_fixed_median"] for c in cells.values()))}
td.write_json("aggregate_results.json", agg); td.write_manifest(0, notes=["Kaggle CPU, 3 shards x 4 processes"])
rows = [{"cell": k, **{kk: round(v, 2) for kk, v in c["median_R"].items()}, "G_both": round(c["G_adapt_both_median"], 2), "G_beta": round(c["G_adapt_beta_median"], 2),
         "G_C": round(c["G_adapt_C_median"], 2), "G_fixed": round(c["G_fixed_median"], 2), "G_both_ci": [round(x, 2) for x in c["G_adapt_both_ci95"]], "win_vs_fixed": c["adapt_both_winrate_vs_fixed"]} for k, c in cells.items()]
pd.set_option("display.width", 250); print(pd.DataFrame(rows).to_string()); print(failed, agg["median_G_adapt_both_over_cells"], agg["cells_adapt_both_beats_fixed"])
print(json.dumps(fw))
