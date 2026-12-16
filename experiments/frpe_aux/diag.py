import sys, importlib.util, numpy as np
sys.path.insert(0,'src')
spec=importlib.util.spec_from_file_location('s','experiments/frpe_finite_screen.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
T=int(sys.argv[1]); C=int(sys.argv[2]); seed=int(sys.argv[3]) if len(sys.argv)>3 else 0
X,Km=m.arms_kernel(32,1,'rbf'); f=m.rkhs_objective(Km,m.stream(seed,11)); g=m.gamma_T(Km,T,(32,1,'rbf',T))
pol=m.make_policy(sys.argv[4] if len(sys.argv)>4 else "FRPE[C,KNOWN-CAP]",Km,T,C,seed,g)
env=m.FiniteEnv(f,m.SIGMA,T,m.make_adv("plateau_target",C,0.5,T,seed),m.stream(seed,22))
gap=f.max()-f; reg=[]
for t in range(T):
    a=pol.select(t); y=env.query(t,a); pol.observe(a,y); reg.append(gap[a])
reg=np.array(reg); t0=0
print("gamma",round(g,1),"psi",round(pol.psi,4),"Z",round(pol.consts.Z_rep,1),pol.name,"L",round(pol.L,2))
for e in pol.epochs:
    L=e["epoch_len"]; r=reg[t0:t0+L].sum(); t0+=L
    print(e["h"],"len",L,"S",e["n_distinct"],"nmin",e["n_min"],"beta %.1f Delta %.1f thr %s"%(e["beta"],e["Delta"],e.get("threshold")),"act %d->%d"%(e["active_before"],e["active_after"]),"maxsd %.3f"%e["max_sd_active"],"regret %.0f"%r)
print("final phase len",T-t0,"regret %.0f"%reg[t0:].sum(),"final arm gap %.3f"%gap[pol.final_arm] if pol.final_arm is not None else "")
print("total",reg.sum().round(0))
