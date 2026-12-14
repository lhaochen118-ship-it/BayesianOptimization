"""C7 helper: clean cumulative regret of the ORIGINAL M2 GP-UCB on exactly the C3/C7 streams (C3 stores only
information scores), plus a stream-identity cross-check: I_clean recomputed here must equal C3's I_clean.
Usage: python experiments/c7_gpucb_clean.py [nproc]  ->  results/C7/gpucb_clean.csv"""
import os, sys, time
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from c3_paired_trajectory import SEEDS, run  # noqa: E402
from m1_fano_packing import family  # noqa: E402


def one(a):
    d, beta, T, seed = a
    fam = family(d, beta, T)
    j = int(np.random.default_rng([seed, 11, d, beta, T]).integers(fam.M))
    F, _, sup, _, Dl = run(d, beta, T, "gp_ucb", j, seed, 0, "query_adaptive")
    return {"d": d, "beta": beta, "T": T, "seed": seed, "cum_regret_clean": float((Dl - F).sum()),
            "I_clean_recomputed": float((F**2).sum() / 2), "N_clean_recomputed": int(sup.sum())}


if __name__ == "__main__":
    import pandas as pd
    jobs = [(d, b, T, s) for T in (256, 128) for d in (2, 1) for b in (1, 2) for s in SEEDS]
    t0 = time.time()
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        rows = p.map(one, jobs, chunksize=1)
    os.makedirs("results/C7", exist_ok=True)
    pd.DataFrame(rows).to_csv("results/C7/gpucb_clean.csv", index=False)
    print({"rows": len(rows), "elapsed_s": round(time.time() - t0)})
