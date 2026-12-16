import pandas as pd, numpy as np, json, glob
R="results/FRPE/"
def m(t,**f):
    d=pd.read_csv(R+t+"/raw_results.csv")
    for k,v in f.items(): d=d[d[k]==v]
    return d
print("== F1 means (claim FRPE 157.6/185.0, FC0 27.6/72.8)")
d=pd.read_csv(R+"F1/raw_results.csv"); print(len(d)); print(d[d.C.isin([0,8])].groupby(["policy","C"]).regret.mean().unstack().loc[["FRPE[C,KNOWN-CAP]","FC[0]"]].round(1))
print("== F2 runs", len(pd.read_csv(R+"F2/raw_results.csv")))
print("== F10"); d=pd.read_csv(R+"F10/raw_results.csv"); print(d.groupby(["policy","T","C"]).regret.mean().unstack(["T","C"]).round(0).to_string())
print("== F11"); d=pd.read_csv(R+"F11/raw_results.csv"); print(d.groupby(["policy","T","C"]).regret.mean().unstack(["T","C"]).round(0).to_string())
print("cov F11", d[d.policy.str.startswith("FRPE")].frpe_covered.mean())
print("== F13"); d=pd.read_csv(R+"F13/raw_results.csv"); print(len(d), d.seed.nunique()); print(d.groupby(["policy","T","C"]).regret.mean().unstack("policy").round(0))
print("== F14"); d=pd.read_csv(R+"F14/raw_results.csv"); print(d.groupby(["policy","T","C"]).regret.mean().unstack(["T","C"]).round(0).to_string())
print("== F15"); d=pd.read_csv(R+"F15/raw_results.csv"); print(d.groupby(["policy","T","C"]).regret.mean().unstack(["T","C"]).round(0).to_string())
print("== F12 runs", len(pd.read_csv(R+"F12/raw_results.csv")), "seeds", pd.read_csv(R+"F12/raw_results.csv").seed.nunique())
print("== F16 runs", len(pd.read_csv(R+"F16/raw_results.csv")), "cov", pd.read_csv(R+"F16/raw_results.csv").query("policy=='FRPE-Med[psi x1]'").frpe_covered.mean())
print("== F20 runs", len(pd.read_csv(R+"F20/raw_results.csv")), "alarm fired", (m("F20").hyb_alarm_t>0).sum(), "active range", m("F20").hyb_final_active.min(), m("F20").hyb_final_active.max(), "epochs max", m("F20").hyb_cert_epochs.max())
print("== status table")
for f in sorted(glob.glob(R+"*/status.json")):
    s=json.load(open(f)); print(f.split("/")[2], s["status"], s.get("total_runs"), s.get("seeds"))
