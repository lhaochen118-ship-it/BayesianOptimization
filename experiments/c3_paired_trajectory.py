"""C3 - Paired counterfactual trajectory decomposition (REP), revalidating the M2 'about 3.3 informative observations
lost per corruption' diagnostic with EXPLICIT common random numbers.
Policy: the ORIGINAL M2 GP-UCB (bo_research.mabo.policies.GPUCBPolicy, Matern-5/2, ls = h, outputscale Delta^2,
noise 1, sqrt(beta) = 2, 2048+64 random candidates) and the random policy, on the M1 bump family (h_T, L, Delta).
Pairing: noise eps_t pre-generated per round (noise stream), policy candidates from a torch Generator seeded
identically in the clean and corrupted run (the policy draws the same number of variates every round, so the
streams stay aligned), same bump j (objective stream).  Deterministic integer seeds (the M2 script used Python's
salted str-hash, so its seeds are not reproducible across interpreter sessions; its within-session pairing is
verified separately).
Decomposition (C.2):  I_clean - I_obs = (I_clean - I_cf) + (I_cf - I_obs),  I = sum f_j(x_t)^2 / (2 sigma^2), sigma=1.
Usage: python experiments/c3_paired_trajectory.py [nproc] [test_id=C3] [T list e.g. 128,256,512]"""
import json, math, os, sys, time
from multiprocessing import Pool
import numpy as np
import torch
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from m1_fano_packing import family  # noqa
from bo_research.mabo.policies import GPUCBPolicy, RandomPolicy  # noqa

torch.set_default_dtype(torch.float64)
SEEDS = list(range(1000, 1030))
BUDGETS = [1, 2, 4]


def run(d, beta, T, pol, j, seed, C, mode):
    torch.set_num_threads(1)
    fam = family(d, beta, T)
    eps = np.random.default_rng([seed, 22, d, beta, T]).standard_normal(T)
    gpol = torch.Generator().manual_seed(int(np.random.default_rng([seed, 44, d, beta, T]).integers(2**31)))
    cls = GPUCBPolicy if pol == "gp_ucb" else RandomPolicy
    p = cls(d, T, gpol, lengthscale=fam.h, outputscale=fam.delta**2, noise_var=1.0)
    X = torch.empty(0, d); Y = torch.empty(0); F = []; corr = []; used = 0
    for t in range(T):
        x = p.propose(X, Y)
        fx = float(fam.f(j, x[None])[0]); hit = bool(fam.in_support(j, x[None])[0])
        do = used < C and hit and (mode == "query_adaptive" or fx >= fam.delta / 2)
        y = eps[t] if do else fx + eps[t]
        used += int(do); corr.append(do); F.append(fx)
        X = torch.cat([X, x[None]]); Y = torch.cat([Y, torch.tensor([y])])
    F = np.array(F); corr = np.array(corr); sup = fam.in_support(j, X).numpy()
    return F, corr, sup, used, float(fam.delta)


def one(args):
    d, beta, T, pol, seed, mode = args
    fam = family(d, beta, T)
    j = int(np.random.default_rng([seed, 11, d, beta, T]).integers(fam.M))
    t0 = time.perf_counter()
    F0, c0, s0, _, Dl = run(d, beta, T, pol, j, seed, 0, mode)
    rows = []
    for C in BUDGETS:
        F1, c1, s1, used, _ = run(d, beta, T, pol, j, seed, C, mode)
        I_clean = float((F0**2).sum() / 2); I_cf = float((F1**2).sum() / 2); I_obs = float((F1[~c1]**2).sum() / 2)
        N_clean, N_cf, N_obs = int(s0.sum()), int(s1.sum()), int((s1 & ~c1).sum())
        first_div = int(np.argmax(np.abs(F0 - F1) > 0)) + 1 if np.any(F0 != F1) else T + 1
        rows.append({"d": d, "beta": beta, "T": T, "policy": pol, "seed": seed, "j": j, "mode": mode, "C": C,
                     "used": used, "Delta": Dl, "I_clean": I_clean, "I_cf": I_cf, "I_obs": I_obs,
                     "shift_I": I_clean - I_cf, "direct_I": I_cf - I_obs, "N_clean": N_clean, "N_cf": N_cf,
                     "N_obs": N_obs, "shift_N": N_clean - N_cf, "direct_N": N_cf - N_obs,
                     "first_divergence_round": first_div, "first_corruption_round": int(np.argmax(c1)) + 1 if used else None,
                     "simple_regret_clean": float(Dl - F0.max()), "simple_regret_corr": float(Dl - F1.max()),
                     "wall_s": time.perf_counter() - t0})
    return rows


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    tid = sys.argv[2] if len(sys.argv) > 2 else "C3"
    Ts = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [128, 256, 512]
    from bo_research.experiment_runner.artifacts import TestDir
    sys.path.insert(0, os.path.dirname(__file__)); from a_common import to_csv
    td = TestDir(tid)
    td.write_config({"test_id": tid, "model": "REP (replacement by f_0 + eps)", "dims": [1, 2], "smoothness": [1, 2],
                     "T": Ts, "budgets": BUDGETS, "modes": ["query_adaptive", "query_value_adaptive"],
                     "policies": ["gp_ucb", "random"], "seeds": SEEDS, "construction": "M1 bump family (identical)",
                     "label": "EXPLORATORY (C Wave-0 INCONCLUSIVE; run at owner's request)",
                     "hypothesis": "Under paired counterfactuals, GP-UCB's loss of informative observations per "
                                   "corruption exceeds the direct erasure (1 per corruption) by a reproducible, "
                                   "positive trajectory-shift term; the random policy has zero shift.",
                     "primary_metric": "shift_N/used and direct_N/used (paired), and the I-decomposition",
                     "pass_rule": "PASS iff (i) random policy: shift_N == 0 and shift_I == 0 in every run (pairing check); "
                                  "(ii) direct_N == used in every run; (iii) GP-UCB d=2: paired mean shift_N/used has a "
                                  "95% bootstrap CI excluding 0 for both modes; the sign of the shift term is reported, "
                                  "not assumed."})
    dims = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 2]
    jobs = [(d, b, T, pol, s, m) for T in Ts for d in dims for b in (1, 2) for pol in ("gp_ucb", "random")
            for m in ("query_adaptive", "query_value_adaptive") for s in SEEDS]
    jobs.sort(key=lambda a: -a[2])
    t0 = time.time()
    with Pool(nproc) as pool:
        rows = [r for rr in pool.imap_unordered(one, jobs, chunksize=1) for r in rr]
    to_csv(td.path("raw_results.csv"), rows)
    td.write_manifest(SEEDS[0], notes=[f"command: python experiments/c3_paired_trajectory.py {nproc} {tid} {','.join(map(str, Ts))}",
                                       f"elapsed_s={time.time() - t0:.0f}"])
    print(json.dumps({"rows": len(rows), "elapsed_s": round(time.time() - t0)}))
