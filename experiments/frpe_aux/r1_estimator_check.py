"""R1 note numerical check (reports/R1_RGPPE_TIGHTENING_NOTE.md, Evidence table): on 3000 random instances (random kernels, lambda in [0.01, 10], repeated queries, corruptions) the RGP-PE averaged estimator k^T M Ybar equals the standard estimator k^T M y, and the corruption term is compared with the grouped bound and the paper-as-printed bound (Eq. 10/50)."""
import numpy as np
rng=np.random.default_rng(0)
worst_ratio_g=0; worst_ratio_paper=0; viol=0
for trial in range(3000):
    K=rng.integers(2,12); d=rng.integers(1,6)
    A=rng.normal(size=(K,d)); 
    if rng.random()<0.5: A=np.exp(-((A[:,None,:]-A[None,:,:])**2).sum(-1)/rng.uniform(0.1,3)); G=A
    else: G=A@A.T; G=G/np.max(np.diag(G))
    lam=10**rng.uniform(-2,1)
    u=rng.integers(1,30,size=K); X=np.repeat(np.arange(K),u); t=len(X)
    c=np.zeros(t); m=rng.integers(1,t+1); idx=rng.choice(t,m,replace=False); c[idx]=rng.normal(size=m)*10**rng.uniform(-1,2,size=m)
    y=rng.normal(size=t)+c
    Kt=G[np.ix_(X,X)]; M=np.linalg.inv(Kt+lam*np.eye(t))
    # averaged estimator vs standard
    Ybar=np.array([y[X==X[i]].mean() for i in range(t)])
    for x in range(K):
        kx=G[x,X]
        diff=abs(kx@M@Ybar-kx@M@y); 
        if diff>1e-8*(1+abs(kx@M@y)): viol+=1
        cbar=np.array([c[X==X[i]].mean() for i in range(t)])
        corr=abs(kx@M@cbar)
        sig=np.sqrt(max(G[x,x]-kx@M@kx,0))
        Ca=np.array([c[X==a].sum() for a in range(K)])
        Ch=np.abs(c).sum(); umin=u.min()
        g=sig/np.sqrt(lam)*np.sqrt((Ca**2/u).sum())
        g2=sig/np.sqrt(lam)*Ch/np.sqrt(umin)
        p=Ch*np.sqrt(t)/(np.sqrt(lam)*umin)*sig
        pl=Ch*np.sqrt(t)/(lam*umin)*sig  # as printed
        if corr>g*(1+1e-9)+1e-12 or g>g2*(1+1e-9)+1e-12: viol+=1000
        worst_ratio_g=max(worst_ratio_g,corr/(g+1e-300) if g>0 else 0)
        if corr>pl*(1+1e-9)+1e-12: worst_ratio_paper=max(worst_ratio_paper,corr/pl); worst_lam=max(globals().get("worst_lam",0),lam) 
        if corr>p*(1+1e-9)+1e-12: viol+=10**6
print("min lam among printed-violations? max lam",globals().get("worst_lam"));print("violations",viol,"max corr/grouped",worst_ratio_g,"max corr/printed-Lemma2 (if>1)",worst_ratio_paper)
