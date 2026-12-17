"""Smoke fixture grid only (not an algorithm benchmark)."""
from itertools import product
import json
import math
import argparse

import gap2_data as g
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy",action="store_true",help="Also verify against existing experiments/crkpe/run_gap_design.py")
    args=parser.parse_args()
    norms,conds,corrs,certification_error=[],[],[],[]
    for k,kind,gap,i in product((8,16,24,32),g.NU,g.GAPS,range(935101,935133)):
        task=dict(K=k,kernel=kind,instance=i,gap=gap)
        a,b=(g.fixture(dict(task,regime=r)) for r in g.REGIMES[1:])
        assert np.array_equal(a.f,b.f)
        info_a,info_b=a.info(),b.info()
        assert info_a["best"]==info_b["best"]
        assert info_a["runner_up"]==info_b["runner_up"]
        assert info_a["runner_up_minus_tail_max"]>.24
        corr=info_a["pair_correlation"]-info_b["pair_correlation"]
        assert corr>.60
        corrs.append(corr)
        for f,info in ((a,info_a),(b,info_b)):
            assert np.all(np.diag(f.Kmat)==1.)
            assert math.isclose(info["gap"],gap,rel_tol=0.,abs_tol=1e-14)
            alpha=np.linalg.solve(f.Kmat,f.f)
            assert np.max(np.abs(f.Kmat@alpha-f.f)) < 1e-9
            gap_sq=abs(float(f.f@alpha)-f.norm**2)
            assert gap_sq<1e-8
            certification_error.append(gap_sq)
            conds.append(info["condition_number"])
            norms.append(f.norm)
    n=0
    if args.legacy:
        from experiments.crkpe import run_gap_design as old
        for i,kind,k in product(range(935101,935133),g.NU,(8,16,24,32)):
            task=dict(kernel=kind,K=k,instance=i,regime="rkhs")
            assert all(np.array_equal(x,y) for x,y in zip(old.make_instance(task),g.make_instance(task)))
            n+=1
    print(json.dumps(dict(pairs=len(corrs),finite_norm_min=min(norms),finite_norm_max=max(norms), max_gram_condition=max(conds),
                          min_pair_correlation_delta=min(corrs), max_independent_norm_squared_error=max(certification_error),
                          bitwise_legacy_cases=n),indent=2))

if __name__=="__main__":
    main()
