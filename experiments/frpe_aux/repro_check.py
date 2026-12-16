"""Cross-machine reproducibility check: re-run locally the F16 rbf T=5e4 seeds 0-7 rows that ran on Kaggle shards 0-5 and compare
(writes results/FRPE/F16_local_rerun_check.csv). Result: 3 of 82 runs differ (0.7-1.3%), all clean cells; see FRPE_CODE_AUDIT round 5."""
import importlib.util, sys, pandas as pd, glob
from multiprocessing import Pool
spec=importlib.util.spec_from_file_location('s','experiments/frpe_finite_screen.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
k=pd.concat([pd.read_csv(f).assign(shard=f[-14:]) for f in sorted(glob.glob('results/FRPE/F16/shards/*.csv'))])
k=k[(k.kernel=='rbf')&(k['T']==50000)&(k.seed<8)&(k.shard!='shard_6of7.csv')]
jobs=[(r.policy,32,1,'rbf',50000,int(r.C),0.5,'plateau_target',int(r.seed)) for r in k.itertuples()]
def f(j): return j, m.run_cell(j)['regret']
if __name__=='__main__':
    with Pool(4) as p: out=p.map(f,jobs)
    new={ (j[0],j[5],j[8]):v for j,v in out}
    k['local']=[new[(r.policy,int(r.C),int(r.seed))] for r in k.itertuples()]
    k['diff']=(k.local-k.regret).abs()/k.regret
    print(len(k),'runs; mismatches >1e-9 rel:',(k['diff']>1e-9).sum()); print(k[k['diff']>1e-9][['policy','C','seed','regret','local','shard']].to_string())
    k[['policy','C','seed','regret','local','shard']].to_csv('results/FRPE/F16_local_rerun_check.csv',index=False)
