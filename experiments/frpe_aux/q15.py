import sys, importlib.util, numpy as np
from multiprocessing import Pool
spec=importlib.util.spec_from_file_location('s','./experiments/frpe_finite_screen.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
spec2=importlib.util.spec_from_file_location('l','./experiments/frpe_lockout.py'); l=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(l)
P=sys.argv[1:]
def f(a):
    kind,p,T,C,s=a
    if kind=='lock': return (kind,p,T,C,s,l.run((p,T,C,s))['regret_over_T'])
    return (kind,p,T,C,s,m.run_cell((p,32,1,'rbf',T,C,0.5,'plateau_target',s))['regret'])
jobs=[('lock',p,10000,n,s) for p in P for n in (0,8) for s in range(3)]+[('k32',p,10000,C,s) for p in P for C in (0,8,64) for s in range(3)]
with Pool(4) as pool: r=pool.map(f,jobs)
import pandas as pd
d=pd.DataFrame(r,columns=['kind','p','T','C','s','v']); print(d.groupby(['kind','p','C']).v.mean().unstack(['kind','C']).round(3).to_string())
