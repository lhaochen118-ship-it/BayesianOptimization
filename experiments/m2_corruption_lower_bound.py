"""M2 - Adversarial corruption in the M1 bump construction (replacement corruption).

Adversary information sets (declared):
  query_adaptive        : sees the true index j and the queried x (not the clean value); corrupts while budget
                          remains whenever x lies in supp(f_j).
  query_value_adaptive  : additionally sees the clean value f_j(x); corrupts only if f_j(x) >= Delta/2
                          (saves budget for the most informative queries).
Replacement: observed y = f_0(x) + eps  (eps drawn exactly as under the reference), so a corrupted round has the
same law under P_j and P_0 and contributes ZERO to KL(P_j || P_0). Hence (chain rule, Established):
  KL_C(P_j || P_0) = E_j[ sum_{t uncorrupted} f_j(x_t)^2 ] / (2 sigma^2).
This is a construction diagnostic, not a theorem.
"""
import csv, json, math, os, sys, time
from multiprocessing import Pool
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from m1_fano_packing import CFG as M1CFG, family, POL  # noqa: E402
from bo_research.mabo.bump_construction import psi  # noqa: E402

torch.set_default_dtype(torch.float64)
CFG = {"test_id": "M2", "version": "1.0", "dimensions": [1, 2, 4], "smoothness": [1, 2], "T": [64, 128, 256],
       "budget_exponents": [0.0, 1 / 7, 1 / 4, 1 / 3], "budget_rule": "C=floor(T^a), a=0 -> C=0",
       "adversary_modes": ["query_adaptive", "query_value_adaptive"], "corruption_type": "replacement by f_0(x)+eps",
       "policies": ["random", "gp_ucb"], "seeds": list(range(5)), "max_functions_per_config": 6,
       "construction": "identical to M1 (same h_T, L, Delta, decoder)",
       "primary_metric": "adaptive KL (uncorrupted rounds) and identification error vs C",
       "pass_rule": "KL decreases monotonically in C (median over runs) and identification error is non-decreasing in C, for both adversaries"}


def budget(T, a):
    return 0 if a == 0 else int(math.floor(T ** a))


def one_run(args):
    d, beta, T, pol, j, seed, a, mode = args
    torch.set_num_threads(1)
    fam = family(d, beta, T)
    C = budget(T, a)
    g = torch.Generator().manual_seed(hash((d, beta, T, j, seed, "m2")) % (2**31))
    gpol = torch.Generator().manual_seed(hash((d, beta, T, pol, j, seed, "p")) % (2**31))
    p = POL[pol](d, T, gpol, lengthscale=fam.h, outputscale=fam.delta**2, noise_var=1.0)
    X = torch.empty(0, d); Y = torch.empty(0); F = torch.empty(0); corr = []
    used = 0
    for t in range(T):
        x = p.propose(X, Y)
        fx = fam.f(j, x[None])[0]
        eps = torch.randn((), generator=g)
        hit = bool(fam.in_support(j, x[None])[0])
        do = used < C and hit and (mode == "query_adaptive" or float(fx) >= fam.delta / 2)
        y = (0.0 + eps) if do else (fx + eps)
        used += int(do); corr.append(do)
        X, Y, F = torch.cat([X, x[None]]), torch.cat([Y, torch.as_tensor(y)[None]]), torch.cat([F, fx[None]])
    cm = torch.tensor(corr)
    kl = float((F[~cm] ** 2).sum() / 2.0)
    kl_nocorr_equiv = float((F ** 2).sum() / 2.0)
    scores = torch.stack([(Y * psi((X - c) / fam.h)).sum() for c in fam.centers])
    jhat = int(torch.argmax(scores)) if float(scores.abs().max()) > 0 else int(torch.randint(fam.M, (1,), generator=g))
    return {"d": d, "beta": beta, "T": T, "policy": pol, "j": j, "seed": seed, "a": a, "C": C, "mode": mode,
            "M": fam.M, "used": used, "kl": kl, "kl_if_uncorrupted_traj": kl_nocorr_equiv,
            "hits": int(fam.in_support(j, X).sum()), "informative_obs": int((fam.in_support(j, X) & ~cm).sum()),
            "simple_regret": float(fam.delta - F.max()), "ident_error": int(jhat != j)}


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    from bo_research.experiment_runner.artifacts import TestDir
    td = TestDir("M2"); td.write_config(CFG)
    jobs = []
    for d in CFG["dimensions"]:
        for beta in CFG["smoothness"]:
            for T in CFG["T"]:
                fam = family(d, beta, T)
                rng = np.random.default_rng(d * 100 + beta * 10 + T)  # same bump subset as M1
                js = sorted(rng.choice(fam.M, size=min(fam.M, CFG["max_functions_per_config"]), replace=False).tolist())
                for a in CFG["budget_exponents"]:
                    for mode in (CFG["adversary_modes"] if a > 0 else ["none"]):
                        for pol in CFG["policies"]:
                            for j in js:
                                for s in CFG["seeds"]:
                                    jobs.append((d, beta, T, pol, j, s, a, mode))
    with Pool(nproc) as pool:
        rows = pool.map(one_run, jobs, chunksize=4)
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps({"runs": len(rows)}))
