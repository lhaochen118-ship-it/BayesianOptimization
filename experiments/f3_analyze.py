"""F3 analysis."""
import glob, json, os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "F3_shard*.json"), recursive=True)):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td = TestDir(cfg.get("test_id", "F3")); td.write_config(cfg)
df = pd.DataFrame(res); df.to_csv(td.path("raw_results.csv"), index=False)
failed = int(df["failed"].notna().sum()) if "failed" in df else 0
ok = df[df["failed"].isna()] if "failed" in df else df
cells, n_pass = {}, 0
for (b, C, A), s in ok.groupby(["bench", "C", "A"]):
    p = stats.wilcoxon(s.med_rcgp, s.med_gp).pvalue if (s.med_rcgp != s.med_gp).any() else 1.0
    c = {"n": len(s), "DG_gp": float(s.med_gp.median()), "DG_rcgp": float(s.med_rcgp.median()), "DG_rcgp_vs_gpclean": float(s.med_rcgp_vs_gpclean.median()),
         "wilcoxon_p": float(p), "angle_gp": float(s.med_gp_ang.median()), "angle_rcgp": float(s.med_rcgp_ang.median()),
         "boxw_gp": float(s.med_gp_w.median()), "boxw_rcgp": float(s.med_rcgp_w.median()),
         "trace_ratio_gp": float(s.med_tr_ratio_gp.median()), "trace_ratio_rcgp": float(s.med_tr_ratio_rcgp.median()),
         "rmse_gp_corrupt": float(s.rmse_rel_gp_corrupt.median()), "rmse_rcgp_corrupt": float(s.rmse_rel_rcgp_corrupt.median()),
         "rmse_gp_clean": float(s.rmse_rel_gp_clean.median()), "rmse_rcgp_clean": float(s.rmse_rel_rcgp_clean.median())}
    c["pass"] = bool(c["DG_rcgp"] < c["DG_gp"] and p < 0.01 and c["DG_rcgp_vs_gpclean"] < c["DG_gp"])
    n_pass += c["pass"]; cells[f"{b}_C{C}_A{int(A)}"] = c
agg = {"total_runs": len(df), "failed_runs": failed, "cells_pass": n_pass, "n_cells": len(cells), "cells": cells}
td.write_json("aggregate_results.json", agg); td.write_manifest(0, notes=["Kaggle CPU, upstream RCGP env"])
pd.set_option("display.width", 250)
print(pd.DataFrame(cells).T.drop(columns=["n"]).round(3).to_string()); print("pass", n_pass, len(cells), "failed", failed)
