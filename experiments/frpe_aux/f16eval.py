import pandas as pd, numpy as np, json
d=pd.read_csv("results/FRPE/F16/raw_results.csv")
rng=np.random.default_rng(0); out=[]
pols=[p for p in d.policy.unique() if p!="FC[0]"]
for (k,T,C),g in d.groupby(["kernel","T","C"]):
    b=g[g.policy=="FC[0]"].set_index("seed").regret
    for p in pols:
        a=g[g.policy==p].set_index("seed").regret
        s=a.index.intersection(b.index); x=a[s].values; y=b[s].values
        idx=rng.integers(0,len(s),(2000,len(s)))
        r=x[idx].mean(1)/y[idx].mean(1)
        cov=g[g.policy==p].frpe_covered.mean()
        out.append(dict(kernel=k,T=int(T),C=int(C),policy=p,n=len(s),pol=x.mean(),fc0=y.mean(),ratio=x.mean()/y.mean(),lo=np.quantile(r,.025),hi=np.quantile(r,.975),cov=cov))
o=pd.DataFrame(out); o.to_csv("results/FRPE/F16/paired_ratios.csv",index=False)
pd.set_option("display.width",200); print(o.round(3).to_string(index=False))
