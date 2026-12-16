"""Per-seed view: median of per-seed ratios and P(policy < FC[0]) -- complements ratio-of-means."""
import pandas as pd, numpy as np
rows = []
for t, keys in (("F16", ["kernel", "T", "C"]), ("F19", ["T", "C"]), ("F17", ["T", "C"])):
    d = pd.read_csv(f"results/FRPE/{t}/raw_results.csv")
    if t == "F17":
        f = pd.read_csv("results/FRPE/F16/raw_results.csv"); f = f[(f.kernel == "rbf") & (f.seed < 10)]
        d = pd.concat([d.assign(kernel="rbf"), f[f.policy.isin(["FC[0]", "HYB[FC0+Med,rho=0.25,rc=5]"])]]); keys = ["T", "C"]
        d = d[d.set_index(keys).index.isin(pd.read_csv(f"results/FRPE/F17/raw_results.csv").set_index(keys).index.unique())]
    for k, g in d.groupby(keys):
        pv = g.pivot_table(index="seed", columns="policy", values="regret").dropna()
        for p in [c for c in pv.columns if c != "FC[0]"]:
            r = pv[p] / pv["FC[0]"]
            rows.append(dict(test=t, cell=k, policy=p, n=len(pv), mean_ratio=pv[p].mean() / pv["FC[0]"].mean(),
                             median_ratio=r.median(), p_better=(r < 1).mean(),
                             fc0_cv=pv["FC[0]"].std() / pv["FC[0]"].mean()))
o = pd.DataFrame(rows); o.to_csv("results/FRPE/per_seed_view.csv", index=False)
pd.set_option("display.width", 250); print(o.round(2).to_string(index=False))
