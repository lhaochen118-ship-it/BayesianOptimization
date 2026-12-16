"""Round-5 audit checks (reports/FRPE_CODE_AUDIT.md, round 5). Run from the repo root."""
import json, glob, collections
import pandas as pd
R = lambda t: pd.read_csv(f"results/FRPE/{t}/raw_results.csv")
# 1. status counts
c = collections.Counter(json.load(open(f))["status"].split()[0] for f in glob.glob("results/FRPE/*/status.json"))
print("status counts", dict(c), sum(c.values()))
# 2. F3: FRPE vs FC[0] at every magnitude
m = R("F3").groupby(["kernel", "K", "r", "policy"]).regret.mean().unstack()
fr = m[[p for p in m.columns if p.startswith("FRPE")]].div(m["FC[0]"], axis=0)
print("F3 FRPE/FC[0] range", round(fr.min().min(), 2), round(fr.max().max(), 2))
# 3. F17 dn rows vs plain rc=5 (F16 seeds 0-9) and donation firing
a, f = R("F17"), R("F16"); f = f[(f.kernel == "rbf") & (f.seed < 10)]
g = a[a.policy == "HYB[FC0+Med,rho=0.25,rc=5,dn=4]"]
print("donation fired (rc=5,dn=4):", g[g.hyb_donate_t > 0][["T", "C", "seed", "hyb_donate_t"]].values.tolist())
for (T, C), x in g.groupby(["T", "C"]):
    y = f[(f.policy == "HYB[FC0+Med,rho=0.25,rc=5]") & (f["T"] == T) & (f.C == C)]
    mm = x.merge(y, on="seed"); print(" rc5 dn4/plain", T, C, round(mm.regret_x.mean() / mm.regret_y.mean(), 3))
# 4. per-seed view of F16
for (k, T, C), x in f.groupby(["kernel", "T", "C"]): pass
F = R("F16")
for (k, T, C), x in F.groupby(["kernel", "T", "C"]):
    pv = x.pivot_table(index="seed", columns="policy", values="regret")
    for p in pv.columns.drop("FC[0]"):
        r = pv[p] / pv["FC[0]"]
        print(f" {k} {T} {C} {p[:34]:34s} mean {pv[p].mean()/pv['FC[0]'].mean():.3f} median {r.median():.3f} P {(r<1).mean():.2f}")
# 5. F7 coverage, F10 practical coverage, F7 final active
d = R("F7"); print("F7 coverage C>0:", d[d.C > 0].groupby(["T", "C"]).frpe_covered.apply(lambda s: s.dropna().astype(float).mean()).round(2).tolist())
print("F7 final active:", d.groupby("T").frpe_final_active.mean().round(1).to_dict())
d = R("F10"); print("F10 practical clean coverage:", d[(d.policy == "FRPE[C,practical]") & (d.C == 0)].frpe_covered.astype(float).mean())
print("F10 Z_rep:", d.groupby("T").frpe_Z_rep.max().round(2).to_dict())
# 6. cross-machine mismatch
p = "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"
mm = a[a.policy == p].merge(f[f.policy == p], on=["T", "C", "seed"])
print("F16 vs F17 same config mismatches:", int(((mm.regret_x - mm.regret_y).abs() > 1e-6).sum()), "of", len(mm))
