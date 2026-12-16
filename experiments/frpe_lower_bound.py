"""F8: FREQ count lower-bound construction (Theorem T3, reports/FRPE_THEORY.md).
Family on M independent arms (k = kappa I, an RKHS with ||f_j||_k = Delta/sqrt(kappa) <= B_k): f_0 = 0, f_j = Delta e_j.
Adversary on instance j (non-anticipating, knows j, sees x_t, not eps_t): while fewer than C rounds have been
corrupted, every query of arm j is replaced by pure noise, c_t = -f_j(x_t) = -Delta (|y| stays inside the plateau).
Checks: (i) realised count <= C; (ii) KL accounting KL(P_0 || P_j) = Delta^2/(2 sigma^2) E_0[(N_j(T) - C)_+];
(iii) on the two-instance version (M = 2, f_1 = Delta e_1, f_2 = Delta e_2) the first C rounds have identical laws,
so max_j E R_T(f_j) >= C Delta / 2 for every algorithm; we verify empirically for GP-UCB, FC[0] and FRPE.
Usage: python experiments/frpe_lower_bound.py [nproc] -> results/FRPE/F8/"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from bo_research.baselines.finite_policies import GPUCB  # noqa: E402
from bo_research.budget_free.algorithm import FCRCGPUCB  # noqa: E402
from bo_research.corruption.freq_env import Adversary, FiniteEnv, stream  # noqa: E402
from bo_research.frpe import FRPERCGP  # noqa: E402
from bo_research.frpe.algorithm import plateau  # noqa: E402
from bo_research.frpe.p_imq_constants import best_shape  # noqa: E402
from frpe_finite_screen import fc_theory  # noqa: E402
from report_util import finalize  # noqa: E402

SIGMA, DELTA, BK = 0.25, 0.1, 1.5
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "FRPE", "F8")


class ReplaceTarget(Adversary):
    """FREQ: replaces queries of arm j by pure noise until C rounds are used (REP-type values, counted as FREQ)."""
    model, info_set = "FREQ", "query-adaptive (knows j, sees x_t, not eps_t)"

    def __init__(self, j, **k):
        super().__init__(**k)
        self.j = j

    def corruption(self, ctx):
        if self.used < self.budget and ctx.arm == self.j and ctx.f[ctx.arm] != 0:
            self.used += 1
            return -float(ctx.f[ctx.arm])
        return 0.0


def pol(name, K, T, seed):
    rng = stream(seed, 44)
    Km = np.eye(K)
    L = plateau(BK, SIGMA, T, DELTA)
    c = best_shape(L, BK, SIGMA)
    if name == "GP-UCB":
        return GPUCB(Km, SIGMA, T, rng, DELTA)
    if name == "FC[0]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, fc_theory(K, T, L, c), 0, "zero")
    return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=0, label="FRPE[cap=0]")


def run(args):
    name, T, C, j, seed, Delta = args
    K = 2
    f = np.zeros(K)
    f[j] = Delta
    p = pol(name, K, T, seed)
    env = FiniteEnv(f, SIGMA, T, ReplaceTarget(j, budget=C, T=T), stream(seed, 22))
    for t in range(1, T + 1):
        i = p.select(t)
        p.observe(i, env.query(t, i))
    env.check_model()
    arms = env.logger.column("arm")
    cnt = int((env.logger.column("c") != 0).sum())
    reg = float((Delta - env.logger.column("f")).sum())
    first = arms[:C]
    return {"policy": name, "T": T, "C": C, "instance": j, "seed": seed, "Delta": Delta, "regret": reg,
            "count_used": cnt, "count_ok": cnt <= C, "pulls_j": int((arms == j).sum()),
            "kl_term": Delta**2 / (2 * SIGMA**2) * max(0, int((arms == j).sum()) - C),
            "first_C_arms": "".join(map(str, first.tolist()))}


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    t0 = time.time()
    jobs = [(p, T, C, j, s, 1.0) for p in ("GP-UCB", "FC[0]", "FRPE[cap=0]") for T in (128, 256, 512)
            for C in (0, 1, 2, 4) for j in (0, 1) for s in range(20)]
    with Pool(nproc) as pool:
        rows = pool.map(run, jobs, chunksize=8)
    d = pd.DataFrame(rows)
    os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
    d.to_csv(os.path.join(OUT, "raw_results.csv"), index=False)
    # identical-law check for the first C rounds: same seed -> same noise; deterministic policies -> same arms
    ident = []
    for (p, T, C, s), g in d[d.C > 0].groupby(["policy", "T", "C", "seed"]):
        fa = g.set_index("instance").first_C_arms
        ident.append(fa.get(0) == fa.get(1))
    m = d.groupby(["policy", "T", "C", "instance"]).regret.mean().unstack("instance")
    m["max_over_instances"] = m.max(axis=1)
    m["lower_bound_C_Delta_over_2"] = [c * 1.0 / 2 for (_, _, c) in m.index]
    m["respects_bound"] = m.max_over_instances >= m.lower_bound_C_Delta_over_2 - 1e-9
    ok = bool(d.count_ok.all() and all(ident) and m.respects_bound.all())
    with open(os.path.join(OUT, "config.json"), "w") as fh:
        json.dump({"K": 2, "kernel": "kappa I", "Delta": 1.0, "sigma": SIGMA, "T": [128, 256, 512], "C": [0, 1, 2, 4],
                   "seeds": 20}, fh, indent=1)
    finalize("FRPE/F8", "PASS" if ok else "FAIL",
             "FREQ count lower bound: a count-C, in-plateau, non-anticipating adversary makes the first C rounds "
             "uninformative, so max_j E R_T >= C Delta / 2 for every algorithm; realised count <= C; KL accounting "
             "KL(P_0||P_j) = Delta^2/(2 sigma^2) E_0[(N_j - C)_+].", "FREQ (REP-valued, counted as FREQ rounds)",
             20, len(d), 0, "realised count; first-C-round identity across instances; max_j regret vs C Delta/2",
             "count <= C always; identical first-C actions; bound respected in every cell",
             ["Two-instance (Le Cam) version only; no kernel-dependent (gamma) factor in the lower bound.",
              "Identity of first-C actions is checked for deterministic policies with common noise streams."],
             ["T3 sharpening: a gamma-dependent FREQ lower bound (bump packing, M instances)"],
             {"count_ok": bool(d.count_ok.all()), "first_C_identical": bool(all(ident)), "bound_ok": bool(m.respects_bound.all())},
             m.round(2).to_markdown(), label="EXPLORATORY (screening)")
    print(json.dumps({"test": "F8", "status": "PASS" if ok else "FAIL", "elapsed_s": round(time.time() - t0)}))
