"""D8 numerical sanity checks (reports/FRPE_D6_D8_THEORY.md, D8): (1) selection bias when the value-adaptive adversary removes the top-C noise draws, versus the P2 self-normalised bound (200 reps); (2) the per-arm w bound |w_a| <= sqrt2 (N/sigma) C_a/sqrt(n_a) on 2e5 random cases."""
import numpy as np
rng=np.random.default_rng(0)
# (1) selection bias: remove top-C of n N(0,1); literal clean SN statistic vs bound
for n,C in [(100,5),(1000,30),(10000,1000)]:
    st=[];bias=[]
    for _ in range(200):
        e=rng.standard_normal(n); idx=np.argsort(e)[::-1]; clean=e[idx[C:]]
        bias.append(clean.mean()); st.append(clean.sum()**2/(1+len(clean)))
    sn=np.log(1+n)+2*np.log(1/0.05)
    print(n,C,"mean clean bias",np.mean(bias),"pred -C*sqrt(2log(n/C))/n",-C*np.sqrt(2*np.log(n/C))/n,
          "SN stat",np.mean(st),"SN bound",sn,"viol frac",np.mean(np.array(st)>sn))
# (2) per-arm w bound: |w_a| <= sqrt2 (N/sigma) C_a/sqrt(n_a) with N=max|eps|
viol=0;worst=0
for _ in range(200000):
    n=rng.integers(1,40); Ca=rng.integers(0,n+1); s=rng.uniform(.1,2)
    e=s*rng.standard_normal(n); N=np.abs(e).max()
    # adversary removes Ca adversarial (pick random or extreme) subset
    idx=rng.permutation(n) if rng.random()<.5 else np.argsort(e)[::-1]
    rem=idx[:Ca]; keep=idx[Ca:]; m=n-Ca
    extra=rng.uniform(0,5,size=Ca) # extra precision 1/v from corrupted rounds (<=1/s^2)
    S=m/s**2+ (extra/s**2*0.2).sum()*0  # lower bound used: S>=m/s^2; test with S=m/s^2 (worst)
    S=m/s**2
    if m>=n/2: w=e[rem].sum()/(s**2*np.sqrt(S)) if m>0 else 0
    else: w=e[keep].sum()/(s**2*np.sqrt(S)) if m>0 else 0
    b=np.sqrt(2)*(N/s)*Ca/np.sqrt(n)
    r=abs(w)/b if b>0 else (0 if abs(w)<1e-12 else np.inf)
    worst=max(worst,r); viol+= r>1+1e-12
print("w-bound violations",viol,"max ratio",worst)
