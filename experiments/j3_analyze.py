"""J3 analysis."""
import glob, json, os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
src = sys.argv[1]
td = TestDir("J3")
res, cfg = [], None
for f in sorted(glob.glob(os.path.join(src, "J3_shard*.json"))):
    j = json.load(open(f)); cfg = j["config"]; res += j["results"]
td.write_config(cfg)
df = pd.DataFrame(res); df.to_csv(td.path("raw_results.csv"), index=False)
failed = int(df.get("failed", pd.Series(dtype=object)).notna().sum()) if "failed" in df else 0
ok = df[df.get("failed").isna()] if "failed" in df else df
E = cfg["estimators"]
cor = ok[ok.C > 0].copy(); clean = ok[ok.C == 0]
for e in E:
    cor[f"{e}_pw"] = cor[f"{e}_I_hat"] * cor[f"{e}_geo_hat_mean"]
cells, wins = {}, {e: 0 for e in E}
sp = lambda a, b: float(stats.spearmanr(a, b).statistic) if np.std(a) > 0 and np.std(b) > 0 else float("nan")
for (d, reg), s in cor.groupby(["d", "regime"]):
    c = {"n": len(s), "count_proxy_rho": sp(s.count_hat_rcgp, s.rms_distortion_oracle),
         "true_count_rho": sp(s.C, s.rms_distortion_oracle)}
    for e in E:
        c[f"{e}_pointwise_rho"] = sp(s[f"{e}_pw"], s.rms_distortion_oracle)
        c[f"{e}_scalarI_rho_vs_Ioracle"] = sp(s[f"{e}_I_hat"], s.I_oracle)
        c[f"{e}_underestimation_freq"] = float((s[f"{e}_I_hat"] < s.I_oracle * (1 - 1e-9)).mean())
        c[f"{e}_median_rel_err_I"] = float(((s[f"{e}_I_hat"] - s.I_oracle).abs() / s.I_oracle).median())
        cv = s[f"{e}_cov_pointwise"].dropna()
        c[f"{e}_pointwise_coverage_median"] = float(cv.median()) if len(cv) else None
        c[f"{e}_pointwise_coverage_frac_ge_0.95"] = float((cv >= 0.95).mean()) if len(cv) else None
        tp, fp, fn = s[f"{e}_tp"].sum(), s[f"{e}_fp"].sum(), s[f"{e}_fn"].sum()
        c[f"{e}_precision"] = float(tp / max(tp + fp, 1)); c[f"{e}_recall"] = float(tp / max(tp + fn, 1))
        c[f"{e}_f1"] = float(2 * tp / max(2 * tp + fp + fn, 1))
        if c[f"{e}_pointwise_rho"] > max(c["count_proxy_rho"], c["true_count_rho"]):
            wins[e] += 1
    c["auprc_loo_mean"] = float(s.auprc_loo.mean())
    cells[f"d{d}_{reg}"] = c
agg = {"total_runs": len(df), "failed_runs": failed, "cells": cells, "wins_vs_count_proxy": wins,
       "clean_false_positive_rate": {e: float(clean[f"{e}_fp"].sum() / (len(clean) * cfg["n_points"])) for e in E},
       "clean_any_flag_frac": {e: float((clean[f"{e}_fp"] > 0).mean()) for e in E}}
td.write_json("aggregate_results.json", agg)
td.write_json("numerical_diagnostics.json", {"failed_examples": df[df.get("failed").notna()].head(5).to_dict("records") if "failed" in df else []})
td.write_manifest(0, notes=["local CPU, upstream RCGP uv env (torch 2.8, botorch 0.15.1)"])
print(json.dumps({"wins": wins, "fp": agg["clean_false_positive_rate"], "anyflag": agg["clean_any_flag_frac"], "failed": failed}))
rows = []
for k, c in cells.items():
    rows.append({"cell": k, "count": round(c["count_proxy_rho"], 2), "trueC": round(c["true_count_rho"], 2),
                 **{f"{e[:4]}_pw": round(c[f"{e}_pointwise_rho"], 2) for e in E},
                 **{f"{e[:4]}_under": round(c[f"{e}_underestimation_freq"], 2) for e in E},
                 **{f"{e[:4]}_cov": c[f"{e}_pointwise_coverage_median"] for e in E},
                 **{f"{e[:4]}_F1": round(c[f"{e}_f1"], 2) for e in E}})
print(pd.DataFrame(rows).to_string())
