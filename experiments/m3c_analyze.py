"""M3C (W3-B confirmation) analysis. Oracle = single expert with true (nu, C); fixed = single_3 (nu=2.5, C=0).
H_T(per-seed hindsight) = R(adapt_both)/min_i R(single_i) on the same seed; H_cell = R(adapt_both)/R(best single by median in the cell)."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "M3C_shard*.json"), recursive=True)):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td = TestDir("M3C"); td.write_config(cfg)
df = pd.DataFrame(res); df.to_csv(td.path("raw_results.csv"), index=False)
failed = int(df["failed"].notna().sum()) if "failed" in df else 0
ok = df[df["failed"].isna()] if "failed" in df else df
rng = np.random.default_rng(0)
def boot_med(r):
    bs = [np.median(rng.choice(r, len(r))) for _ in range(2000)]
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
cidx = {0: 0, 1: 1, 3: 2}
cells, rows = {}, []
for (nu, C), s in ok.groupby(["nu_true", "C_true"]):
    piv = s.pivot(index="seed", columns="strategy", values="cum_regret").dropna()
    singles = [f"single_{i}" for i in range(6)]
    orc = f"single_{(0 if nu == 1.5 else 3) + cidx[int(C)]}"
    G = (piv["adapt_both"] / piv[orc]).values
    H = (piv["adapt_both"] / piv[singles].min(axis=1)).values
    best_cell = piv[singles].median().idxmin()
    Hc = (piv["adapt_both"] / piv[best_cell]).values
    Gf = (piv["single_3"] / piv[orc]).values
    used = s[s.strategy == "adapt_both"].corruptions_used.mean()
    c = {"n_seeds": len(piv), "oracle": orc, "best_single_by_median": best_cell, "median_R": piv.median().round(2).to_dict(),
         "G_both_median": float(np.median(G)), "G_both_ci95": boot_med(G), "G_fixed_median": float(np.median(Gf)),
         "H_seed_median": float(np.median(H)), "H_seed_ci95": boot_med(H), "H_cell_median": float(np.median(Hc)), "H_cell_ci95": boot_med(Hc),
         "oracle_is_best_single": bool(best_cell == orc),
         "adapt_both_beats_fixed_median": bool(piv["adapt_both"].median() < piv["single_3"].median()),
         "adapt_both_winrate_vs_fixed": float((piv["adapt_both"] < piv["single_3"]).mean()),
         "mean_corruptions_used_adapt_both": float(used)}
    W = np.array(s[s.strategy == "adapt_both"].final_weights.tolist()); c["mean_final_weights"] = W.mean(0).round(3).tolist()
    cells[f"nu{nu}_C{int(C)}"] = c
    rows.append({"cell": f"nu{nu}_C{int(C)}", "orc": round(piv[orc].median(), 1), "both": round(piv["adapt_both"].median(), 1), "fixed": round(piv["single_3"].median(), 1),
                 "best": best_cell, "G": round(c["G_both_median"], 2), "G_ci": [round(x, 2) for x in c["G_both_ci95"]], "H_seed": round(c["H_seed_median"], 2),
                 "H_seed_ci": [round(x, 2) for x in c["H_seed_ci95"]], "H_cell": round(c["H_cell_median"], 2), "H_cell_ci": [round(x, 2) for x in c["H_cell_ci95"]],
                 "win_fixed": round(c["adapt_both_winrate_vs_fixed"], 2), "used": round(used, 2), "w": c["mean_final_weights"]})
agg = {"total_runs": len(df), "failed_runs": failed, "cells": cells,
       "median_G_adapt_both_over_cells": float(np.median([c["G_both_median"] for c in cells.values()])),
       "cells_adapt_both_beats_fixed": int(sum(c["adapt_both_beats_fixed_median"] for c in cells.values())),
       "cells_G_ci_excludes_1_above": int(sum(c["G_both_ci95"][0] > 1 for c in cells.values())),
       "cells_H_cell_ci_excludes_1_above": int(sum(c["H_cell_ci95"][0] > 1 for c in cells.values()))}
td.write_json("aggregate_results.json", agg); td.write_manifest(200, notes=["Kaggle CPU, 6 shards x 4 processes (3 accounts x 2 sessions)"])
pd.set_option("display.width", 300); print(pd.DataFrame(rows).to_string())
print({k: v for k, v in agg.items() if k != "cells"})
