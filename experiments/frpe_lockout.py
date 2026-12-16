"""F12 -- lock-out stress test (Theorem B of reports/RCGP_TC0_ROBUSTNESS_THEORY.md) for the FRPE family.

K = 2 independent arms (kernel I), sigma = 0.25, f = (1, 0.5).  FREQ adversary: the first n pulls of the optimal
arm are replaced by y = -L (inside FC's P-IMQ plateau).  FC-RCGP-UCB[T_c = 0] is provably locked out (linear
regret).  Question: does the certified FRPE family (P-IMQ FRPE with KNOWN-CAP, FRPE-Med with KNOWN-CAP) avoid
the lock-out, i.e. is its regret sublinear while FC[0] is linear?
Usage: python experiments/frpe_lockout.py [nproc]  ->  results/FRPE/F12/
"""
from __future__ import annotations

import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.baselines.finite_policies import GPUCB  # noqa: E402
from bo_research.budget_free.algorithm import FCRCGPUCB  # noqa: E402
from bo_research.budget_free.rcgp_theory_config import RCGPTheory  # noqa: E402
from bo_research.frpe import FRPERCGP  # noqa: E402
from bo_research.frpe.median_variant import FRPEMedian  # noqa: E402
from bo_research.frpe.hybrid import HybridFCCert  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "FRPE", "F12")
SIGMA, DELTA = 0.25, 0.1
F2 = np.array([1.0, 0.5])
K2 = np.eye(2)
BK = float(np.linalg.norm(F2))
POL = ["FC[0]", "GP-UCB", "FRPE[C,KNOWN-CAP]", "FRPE-Med[C,KNOWN-CAP]", "HYB[FC0+Med,rho=0.25]", "HYB[FC0+Med,rho=0.1]",
       "HYB[FC0+Med,rho=0.25,rc=5]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]


def make(name, T, n, rng):
    if name == "FC[0]":
        return FCRCGPUCB(K2, SIGMA, T, rng, DELTA, RCGPTheory(2, 1.0, SIGMA, T, DELTA), 0, "zero")
    if name == "GP-UCB":
        return GPUCB(K2, SIGMA, T, rng, DELTA)
    if name == "FRPE[C,KNOWN-CAP]":
        return FRPERCGP(K2, SIGMA, T, rng, DELTA, Bk=BK, C_cap=n, label=name)
    if name == "FRPE-Med[C,KNOWN-CAP]":
        return FRPEMedian(K2, SIGMA, T, rng, DELTA, Bk=BK, C_cap=n, label=name)
    if name.startswith("HYB"):
        rho = float(name.split("rho=")[1].split(",")[0].rstrip("]"))
        rc = float(name.split("rc=")[1].split(",")[0].rstrip("]")) if "rc=" in name else None
        ra = float(name.split("ra=")[1].rstrip("]")) if "ra=" in name else None
        fc = FCRCGPUCB(K2, SIGMA, T, rng, DELTA, RCGPTheory(2, 1.0, SIGMA, T, DELTA), 0, "zero")
        return HybridFCCert(K2, SIGMA, T, rng, fc, DELTA, Bk=BK, C_cap=n, rho=rho, rho_c=rc, rho_c_alarm=ra, label=name)
    raise KeyError(name)


def run(args):
    name, T, n, seed = args
    rng = np.random.default_rng([seed, T, n, 7])
    noise = rng.standard_normal(T) * SIGMA
    pol = make(name, T, n, np.random.default_rng([seed, 1]))
    L = RCGPTheory(2, 1.0, SIGMA, T, DELTA).L_fc
    used, reg, t0 = 0, 0.0, time.perf_counter()
    for t in range(1, T + 1):
        i = int(pol.select(t))
        if i == 0 and used < n:
            y, used = -L, used + 1
        else:
            y = F2[i] + noise[t - 1]
        reg += F2.max() - F2[i]
        pol.observe(i, y)
    return {"policy": name, "T": T, "n_corrupt": n, "seed": seed, "corruptions_used": used, "regret": reg,
            "regret_over_T": reg / T, "wall_s": time.perf_counter() - t0}


def write_meta(d):
    """config.json + aggregate_results.json (added in the completeness pass; derived from raw_results.csv only)."""
    cfg = {"test": "FRPE/F12", "script": "experiments/frpe_lockout.py", "K": 2, "kernel": "I (independent arms)",
           "f": F2.tolist(), "sigma": SIGMA, "delta": DELTA, "Bk": BK, "T": [1000, 10000, 50000],
           "n_corrupt": [0, 3, 8], "policies": POL, "seeds": list(range(10)),
           "adversary": "first n pulls of the optimal arm (arm 0) replaced by y = -L_fc (inside FC's P-IMQ plateau)",
           "rng": {"noise": "default_rng([seed, T, n, 7])", "policy": "default_rng([seed, 1])"}}
    json.dump(cfg, open(os.path.join(OUT, "config.json"), "w"), indent=1)
    agg = []
    for (p, n, T), g in d.groupby(["policy", "n_corrupt", "T"]):
        r = g.regret_over_T
        agg.append({"policy": p, "n_corrupt": int(n), "T": int(T), "n_seeds": int(len(g)),
                    "mean_regret_over_T": float(r.mean()), "median_regret_over_T": float(r.median()),
                    "min_regret_over_T": float(r.min()), "max_regret_over_T": float(r.max()),
                    "mean_corruptions_used": float(g.corruptions_used.mean())})
    json.dump(agg, open(os.path.join(OUT, "aggregate_results.json"), "w"), indent=1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--meta-only":
        write_meta(pd.read_csv(os.path.join(OUT, "raw_results.csv")))
        return
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    os.makedirs(OUT, exist_ok=True)
    jobs = [(p, T, n, s) for T in (1000, 10000, 50000) for n in (0, 3, 8) for p in POL for s in range(10)]
    with Pool(nproc) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, "raw_results.csv"), index=False)
    write_meta(d)
    tab = d.groupby(["policy", "n_corrupt", "T"]).regret_over_T.mean().unstack(["n_corrupt", "T"]).round(4)
    fc = d[(d.policy == "FC[0]") & (d.n_corrupt > 0)].groupby(["n_corrupt", "T"]).regret_over_T.mean()
    med = d[(d.policy == "FRPE-Med[C,KNOWN-CAP]") & (d.n_corrupt > 0)].groupby(["n_corrupt", "T"]).regret_over_T.mean()
    locked = bool((fc[fc.index.get_level_values("T") == 50000] > 0.4).all())
    escapes = bool((med[med.index.get_level_values("T") == 50000] < 0.05).all())
    status = "PASS" if locked and escapes else ("FAIL" if locked else "INCONCLUSIVE")
    st = {"test_id": "FRPE/F12", "status": status, "runs": len(d), "label": "EXPLORATORY (stress)",
          "hypothesis": "FC[0] is locked out (regret/T ~ 0.5) by n in-plateau replacements of the optimal arm, "
                        "while FRPE-Med[KNOWN-CAP] escapes (regret/T < 0.05 at T = 5e4).",
          "fc0_locked_out": locked, "frpe_med_escapes": escapes}
    json.dump(st, open(os.path.join(OUT, "status.json"), "w"), indent=1)
    with open(os.path.join(OUT, "test_report.md"), "w") as fh:
        fh.write(f"# FRPE/F12 - lock-out stress test\n\n**Status: {status}** (EXPLORATORY)\n\n{st['hypothesis']}\n\n"
                 f"Mean regret / T (10 seeds), K = 2, f = (1, 0.5), sigma = 0.25:\n\n{tab.to_markdown()}\n")
    print(json.dumps({"test": "F12", "status": status, "runs": len(d)}))


if __name__ == "__main__":
    main()
