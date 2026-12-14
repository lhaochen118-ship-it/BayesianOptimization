"""J0 analysis: compare two independent Kaggle runs of the unmodified upstream Forrester script."""
import glob, json, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
A, B = sys.argv[1], sys.argv[2]
td = TestDir("J0")
ra = glob.glob(f"{A}/J0/artifacts/*")[0]; rb = glob.glob(f"{B}/J0/artifacts/*")[0]
shutil.copy(f"{ra}/experiment_config.json", td.path("original_config.json"))
shutil.copy(f"{A}/J0/environment.txt", td.path("environment.txt"))
shutil.copy(f"{A}/J0/pytest.log", td.path("upstream_pytest.log"))
for f in ("regret_comparison_multiseed.png", "regret_simple_multiseed.png"):
    shutil.copy(f"{ra}/{f}", td.path(f"figures/{f}"))
rows, diffs = [], []
for fa in sorted(glob.glob(f"{ra}/individual_seeds/*.json")):
    fb = fa.replace(ra, rb)
    a, b = json.load(open(fa)), json.load(open(fb))
    ca, cb = np.array(a["cumulative_regret"]), np.array(b["cumulative_regret"])
    xa, xb = np.array(a["X_values"], dtype=float).ravel(), np.array(b["X_values"], dtype=float).ravel()
    rows.append({"model": a["model_name"], "seed": a["seed"], "final_cum_regret_runA": a["final_cumulative_regret"],
                 "final_cum_regret_runB": b["final_cumulative_regret"], "final_simple_regret_runA": a["final_simple_regret"],
                 "max_abs_X_diff": float(np.abs(xa - xb).max()), "max_abs_cumreg_diff": float(np.abs(ca - cb).max()),
                 "n_corrupted": a["corruption_info"].get("n_corrupted", a["corruption_info"].get("num_corrupted", None)) if isinstance(a["corruption_info"], dict) else None})
import pandas as pd
df = pd.DataFrame(rows); df.to_csv(td.path("individual_runs.csv"), index=False)
summ = {}
for m, s in df.groupby("model"):
    v = s.final_cum_regret_runA.values
    summ[m] = {"n_seeds": len(s), "mean_final_cum_regret": float(v.mean()), "median": float(np.median(v)), "std": float(v.std(ddof=1)),
               "ci95": [float(v.mean() - 1.96 * v.std(ddof=1) / np.sqrt(len(v))), float(v.mean() + 1.96 * v.std(ddof=1) / np.sqrt(len(v)))],
               "mean_final_simple_regret": float(s.final_simple_regret_runA.mean()),
               "bitwise_reproducible_seeds": int((s.max_abs_X_diff == 0).sum()), "max_abs_cumreg_diff_AB": float(s.max_abs_cumreg_diff.max())}
summ["_corruption_info_example"] = json.load(open(glob.glob(f"{ra}/individual_seeds/rcgp_seed_0.json")[0]))["corruption_info"]
td.write_json("summary.json", summ); td.write_json("aggregate_results.json", summ)
print(json.dumps({k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} if k[0] != "_" else v for k, v in summ.items()}, default=str))
