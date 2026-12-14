"""M4 - Scaling of simple regret / identification error with T and C in the M1/M2 construction.

CAVEAT (stated before running): in this construction Delta_T ∝ h_T^beta ∝ T^{-beta/(2beta+d)} BY DESIGN, so the
slope of simple regret partly restates the construction. The informative quantity is how identification error and
KL scale with T at fixed exponent a (C = floor(T^a)), i.e. whether corruption changes the critical-scaling regime.
Reference exponent (Established for Hölder classes, no corruption): -beta/(2beta+d).
"""
import csv, json, math, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from m2_corruption_lower_bound import one_run, family  # noqa: E402

CFG = {"test_id": "M4", "version": "1.0", "dimensions": [1, 2], "smoothness": [1, 2], "T": [64, 128, 256],
       "budget_exponents": [0.0, 1 / 7, 1 / 4, 1 / 3], "adversary": "query_value_adaptive", "policies": ["random", "gp_ucb"],
       "seeds": list(range(100, 120)), "max_functions_per_config": 6,
       "primary_metric": "log-log slope of mean simple regret vs T per (d,beta,a,policy) with bootstrap CI; compare to -beta/(2beta+d)",
       "pass_rule": "diagnostic only: report slopes/CIs; 'consistent' if the a=0 CI contains -beta/(2beta+d)"}

if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    from bo_research.experiment_runner.artifacts import TestDir
    td = TestDir("M4"); td.write_config(CFG)
    jobs = []
    for d in CFG["dimensions"]:
        for beta in CFG["smoothness"]:
            for T in CFG["T"]:
                fam = family(d, beta, T)
                rng = np.random.default_rng(d * 100 + beta * 10 + T)
                js = sorted(rng.choice(fam.M, size=min(fam.M, CFG["max_functions_per_config"]), replace=False).tolist())
                for a in CFG["budget_exponents"]:
                    for pol in CFG["policies"]:
                        for j in js:
                            for s in CFG["seeds"]:
                                jobs.append((d, beta, T, pol, j, s, a, CFG["adversary"] if a > 0 else "none"))
    with Pool(nproc) as p:
        rows = p.map(one_run, jobs, chunksize=4)
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps({"runs": len(rows)}))
