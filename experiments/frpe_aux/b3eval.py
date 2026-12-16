"""Batch-3 evaluation (F17, F18, F19): paired bootstrap ratios vs FC[0] (2000 resamples), alarm diagnostics."""
import pandas as pd, numpy as np
rng = np.random.default_rng(0)
def br(x, y):
    i = rng.integers(0, len(x), (2000, len(x))); r = x[i].mean(1) / y[i].mean(1)
    return x.mean() / y.mean(), *np.quantile(r, [.025, .975])
f16 = pd.read_csv("results/FRPE/F16/raw_results.csv"); f16 = f16[f16.kernel == "rbf"]
out = []
d = pd.read_csv("results/FRPE/F17/raw_results.csv")
for (p, T, C), g in d.groupby(["policy", "T", "C"]):
    x = g.set_index("seed").regret
    y = f16[(f16.policy == "FC[0]") & (f16["T"] == T) & (f16.C == C)].set_index("seed").regret[x.index]
    m, lo, hi = br(x.values, y.values)
    out.append(dict(test="F17", policy=p, T=T, C=C, n=len(x), regret=x.mean(), fc0=y.mean(), ratio=m, lo=lo, hi=hi,
                    alarm_rate=(g.hyb_alarm_t > 0).mean(), donate_rate=(g.hyb_donate_t > 0).mean(),
                    final_active=g.hyb_final_active.mean()))
d18 = pd.concat([pd.read_csv("results/FRPE/F18/raw_results.csv"),
                 f16[(f16["T"] == 200000) & (f16.C == 8)]])
pv = d18.pivot_table(index="seed", columns="policy", values="regret")
for p in [c for c in pv.columns if c != "FC[0]"]:
    m, lo, hi = br(pv[p].values, pv["FC[0]"].values)
    out.append(dict(test="F18 (60 seeds)", policy=p, T=200000, C=8, n=len(pv), regret=pv[p].mean(), fc0=pv["FC[0]"].mean(),
                    ratio=m, lo=lo, hi=hi, median_ratio=float(np.median(pv[p] / pv["FC[0]"])),
                    p_better=float((pv[p] < pv["FC[0]"]).mean())))
d = pd.read_csv("results/FRPE/F19/raw_results.csv")
for (T, C), g in d.groupby(["T", "C"]):
    pv = g.pivot_table(index="seed", columns="policy", values="regret")
    for p in [c for c in pv.columns if c != "FC[0]"]:
        m, lo, hi = br(pv[p].values, pv["FC[0]"].values)
        cov = g[g.policy == p].frpe_covered.mean() if "frpe_covered" in g else np.nan
        out.append(dict(test="F19 (d=2,K=64)", policy=p, T=T, C=C, n=len(pv), regret=pv[p].mean(), fc0=pv["FC[0]"].mean(),
                        ratio=m, lo=lo, hi=hi, coverage=cov))
o = pd.DataFrame(out); o.to_csv("results/FRPE/batch3_paired_ratios.csv", index=False)
pd.set_option("display.width", 250); print(o.round(3).to_string(index=False))
