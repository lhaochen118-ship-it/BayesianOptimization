"""M4 analysis: log-log slope of mean simple regret vs T per (d,beta,a,policy), per-T bootstrap CI (1000)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.experiment_runner.artifacts import TestDir
td = TestDir("M4"); d = pd.read_csv(td.path("raw_results.csv")); d["a"] = d.a.round(3)
rng = np.random.default_rng(0); rows = []
for (dd, b, a, p), s in d.groupby(["d", "beta", "a", "policy"]):
    Ts = sorted(s["T"].unique()); lt = np.log(Ts)
    def slope(col, s=s):
        m = [s[s["T"] == T][col].mean() for T in Ts]; return np.polyfit(lt, np.log(np.maximum(m, 1e-12)), 1)[0]
    sl = slope("simple_regret"); bs = []
    for _ in range(1000):
        ss = pd.concat([g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))) for _, g in s.groupby("T")]); bs.append(slope("simple_regret", ss))
    lo, hi = np.percentile(bs, [2.5, 97.5]); ref = -b / (2 * b + dd)
    rows.append(dict(d=int(dd), beta=int(b), a=float(a), policy=p, slope=round(float(sl), 3), ci=[round(float(lo), 3), round(float(hi), 3)], ref=round(ref, 3),
                     contains_ref=bool(lo <= ref <= hi), err_T=[round(float(s[s["T"] == T].ident_error.mean()), 2) for T in Ts],
                     kl_T=[round(float(s[s["T"] == T].kl.mean()), 2) for T in Ts]))
R = pd.DataFrame(rows); a0 = R[R.a == 0]
td.write_json("aggregate_results.json", {"total_runs": len(d), "failed_runs": 0, "slopes": rows, "a0_contains_ref": int(a0.contains_ref.sum()), "a0_cells": len(a0)})
print(R.to_string()); print("a=0 CI contains ref:", int(a0.contains_ref.sum()), "/", len(a0))
