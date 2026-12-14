"""M1 - Smoothness packing + adaptive-trajectory KL + Fano diagnostic.

Construction (stated before running):
  h_T = h0 * (64/T)^{1/(2 beta + d)},  h0 = 0.125   (standard minimax bandwidth scaling)
  L_{beta,d} chosen once so that c_beta^2 L^2 T h^{2beta+d} / sigma^2 = kappa at T=64 (kappa=1),
  hence the same Hölder-type class (same L) for every T of a given (beta, d).
  Delta_T = c_beta L h_T^beta, c_1 = 1/Lip(psi), c_2 = 1/sup||Hess psi||.
Decoder (test harness only, not a policy): matched filter j_hat = argmax_k sum_t y_t psi_k(x_t).
Falsification check: empirical identification error must be >= Fano lower bound computed from the
estimated adaptive KL (otherwise the KL computation is wrong).
"""
import csv
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.mabo.adaptive_kl import fano_error_lower_bound, trajectory_kl_terms  # noqa: E402
from bo_research.mabo.bump_construction import BumpFamily, psi  # noqa: E402
from bo_research.mabo.policies import GPTSPolicy, GPUCBPolicy, RandomPolicy  # noqa: E402

torch.set_default_dtype(torch.float64)
CFG = {
    "test_id": "M1", "version": "1.0", "dimensions": [1, 2, 4], "smoothness": [1, 2], "T": [64, 128, 256],
    "h0": 0.125, "kappa": 1.0, "sigma": 1.0, "policies": ["random", "gp_ucb", "gp_ts"],
    "seeds": list(range(5)), "max_functions_per_config": 6,
    "policy_hyperparameters": "Matern52, lengthscale=h, outputscale=Delta^2, noise=sigma^2, sqrt_beta=2 (assumed-class expert)",
    "decoder": "matched filter over bump family (harness only)",
    "kl_estimators": ["chain-rule quadratic E_j[sum (f_j-f_0)^2]/(2 s^2)", "MC log-likelihood ratio"],
    "primary_metric": "Fano consistency: empirical identification error >= Fano bound; smoothness/separation checks",
}
POL = {"random": RandomPolicy, "gp_ucb": GPUCBPolicy, "gp_ts": GPTSPolicy}


def family(d, beta, T):
    h = CFG["h0"] * (64 / T) ** (1 / (2 * beta + d))
    fam0 = BumpFamily(d, beta, CFG["h0"], L=1.0)
    c = (1 / fam0.lip_psi) if beta == 1 else (1 / fam0.hess_psi)
    L = math.sqrt(CFG["kappa"] * CFG["sigma"] ** 2 / (c**2 * 64 * CFG["h0"] ** (2 * beta + d)))
    return BumpFamily(d, beta, h, L=L)


def one_run(args):
    d, beta, T, pol, j, seed = args
    torch.set_num_threads(1)
    fam = family(d, beta, T)
    g = torch.Generator().manual_seed(hash((d, beta, T, j, seed)) % (2**31))
    gpol = torch.Generator().manual_seed(hash((d, beta, T, pol, j, seed, "p")) % (2**31))
    p = POL[pol](d, T, gpol, lengthscale=fam.h, outputscale=fam.delta**2, noise_var=CFG["sigma"] ** 2)
    X = torch.empty(0, d)
    Y = torch.empty(0)
    F = torch.empty(0)
    t0 = time.time()
    for t in range(T):
        x = p.propose(X, Y)
        fx = fam.f(j, x[None])[0]
        y = fx + CFG["sigma"] * torch.randn((), generator=g)
        X, Y, F = torch.cat([X, x[None]]), torch.cat([Y, y[None]]), torch.cat([F, fx[None]])
    quad, llr = trajectory_kl_terms(F, torch.zeros_like(F), Y, CFG["sigma"])
    scores = torch.stack([(Y * psi((X - c) / fam.h)).sum() for c in fam.centers])
    jhat = int(torch.argmax(scores)) if float(scores.abs().max()) > 0 else int(torch.randint(fam.M, (1,), generator=g))
    hits = int(fam.in_support(j, X).sum())
    return {"d": d, "beta": beta, "T": T, "policy": pol, "j": j, "seed": seed, "M": fam.M, "h": fam.h,
            "Delta": fam.delta, "L": fam.L, "kl_quad": quad, "kl_llr": llr, "hits_in_support": hits,
            "simple_regret": float(fam.delta - F.max()), "cum_regret": float((fam.delta - F).sum()),
            "ident_error": int(jhat != j), "seconds": time.time() - t0}


def main(nproc=4):
    from bo_research.experiment_runner.artifacts import TestDir
    td = TestDir("M1")
    td.write_config(CFG)
    checks, jobs = [], []
    for d in CFG["dimensions"]:
        for beta in CFG["smoothness"]:
            for T in CFG["T"]:
                fam = family(d, beta, T)
                v = fam.verify()
                v.update({"d": d, "beta": beta, "T": T, "M": fam.M, "h": fam.h, "Delta": fam.delta, "L": fam.L})
                checks.append(v)
                rng = np.random.default_rng(d * 100 + beta * 10 + T)
                js = sorted(rng.choice(fam.M, size=min(fam.M, CFG["max_functions_per_config"]), replace=False).tolist())
                for pol in CFG["policies"]:
                    for j in js:
                        for s in CFG["seeds"]:
                            jobs.append((d, beta, T, pol, j, s))
    td.write_json("smoothness_support_checks.json", checks)
    with Pool(nproc) as pool:
        rows = pool.map(one_run, jobs, chunksize=1)
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return td, checks, rows


if __name__ == "__main__":
    td, checks, rows = main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
    print(json.dumps({"runs": len(rows), "smooth_ok": all(c["smoothness_ok"] for c in checks),
                      "sep_ok": all(c["separation_ok"] for c in checks)}))
