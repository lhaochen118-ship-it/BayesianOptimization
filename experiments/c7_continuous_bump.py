"""C7 - Continuous bump validation (EXPLORATORY: C Wave-0 INCONCLUSIVE; run at owner's explicit request).
Same M1 bump family, REP attack, explicit CRN streams, seeds and decomposition as C3 (so GP-UCB rows come from C3
and are cross-checked here on a subset), now for
  rcgp_ucb      : M2 GP-UCB (Matern-5/2, ls h, outputscale Delta^2, noise sigma^2 = 1, sqrt(beta) = 2, same
                  2048 + 64 candidates) with the FC-RCGP surrogate (centre 0, P-IMQ weight, plateau
                  L = Delta + sigma sqrt(2 log(3T/delta)), c = sqrt(2) sigma, W = sigma/sqrt(2); delta = 0.1);
  gibbs_rcgp{8,32}: same surrogate and acquisition, x_t ~ softmax(eta * acq / Delta) over the SAME candidate set,
                  sampled by inverse CDF of ONE generator uniform per round (CRN-aligned).
The plateau/c choice is a practical one (f in [0, Delta] is known to the policy through the prior scale); it is
not the theory configuration of RCGP-UCB.  Under REP (y = eps) the corrupted values lie inside the plateau, so the
RCGP weights cannot flag them: C7 isolates the effect of Gibbs randomisation on the trajectory-shift term.
Usage: python experiments/c7_continuous_bump.py nproc [tid] [T list] [dims] [shard i/n]"""
import json, math, os, sys, time
from multiprocessing import Pool

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from c3_paired_trajectory import BUDGETS, SEEDS  # noqa: E402
from m1_fano_packing import family  # noqa: E402
from bo_research.core.finite_gp import pimq_terms  # noqa: E402
from bo_research.core.gp import kernel  # noqa: E402
from bo_research.mabo.policies import GPUCBPolicy  # noqa: E402

torch.set_default_dtype(torch.float64)
DELTA = 0.1
POLS = ["rcgp_ucb", "gibbs_rcgp8", "gibbs_rcgp32"]
MODES = ["query_adaptive", "query_value_adaptive"]


class RCGPPolicy(GPUCBPolicy):
    """M2 GP-UCB with the FC-RCGP surrogate; eta=None -> argmax, else Gibbs over the candidate set."""

    def __init__(self, d, T, gen, lengthscale, outputscale, noise_var, eta=None, **k):
        super().__init__(d, T, gen, lengthscale, outputscale, noise_var, **k)
        self.eta, self.Dl = eta, math.sqrt(outputscale)
        s = math.sqrt(noise_var)
        self.L = self.Dl + s * math.sqrt(2 * math.log(3 * T / DELTA))
        self.c = math.sqrt(2) * s

    def _post(self, X, y):
        yt, v, _, _ = pimq_terms(y.numpy(), 0.0, self.L, self.c, self.nv)
        Kxx = kernel(X, X, self.kp) + torch.diag(torch.as_tensor(v))
        Lc = torch.linalg.cholesky(Kxx)
        alpha = torch.cholesky_solve(torch.as_tensor(yt)[:, None], Lc)[:, 0]
        return Lc, alpha

    def propose(self, X, y):
        if X.shape[0] < self.n_init:
            return torch.rand(self.d, generator=self.gen)
        Lc, alpha = self._post(X, y)
        C = torch.rand(self.n_cand, self.d, generator=self.gen)
        C = torch.cat([C, X[torch.argmax(y)] + 0.02 * torch.randn(64, self.d, generator=self.gen)]).clamp(0, 1)
        u = torch.rand(1, generator=self.gen)       # drawn every round (also by the argmax variant) -> aligned
        Kc = kernel(X, C, self.kp)
        W = torch.linalg.solve_triangular(Lc, Kc, upper=False)
        mu = Kc.T @ alpha
        sd = (self.kp.outputscale - W.pow(2).sum(0)).clamp_min(1e-300).sqrt()
        acq = mu + self.sb * sd
        if self.eta is None:
            return C[torch.argmax(acq)]
        z = self.eta * acq / self.Dl
        p = torch.softmax(z - z.max(), 0)
        idx = int(torch.searchsorted(torch.cumsum(p, 0), u * p.sum()).clamp(max=C.shape[0] - 1))
        return C[idx]


def make(pol, d, T, gen, fam):
    eta = {"rcgp_ucb": None, "gibbs_rcgp8": 8.0, "gibbs_rcgp32": 32.0}[pol]
    return RCGPPolicy(d, T, gen, lengthscale=fam.h, outputscale=fam.delta**2, noise_var=1.0, eta=eta)


def run(d, beta, T, pol, j, seed, C, mode):
    torch.set_num_threads(1)
    fam = family(d, beta, T)
    eps = np.random.default_rng([seed, 22, d, beta, T]).standard_normal(T)
    gpol = torch.Generator().manual_seed(int(np.random.default_rng([seed, 44, d, beta, T]).integers(2**31)))
    p = make(pol, d, T, gpol, fam)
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
    d, beta, T, pol, seed = args
    fam = family(d, beta, T)
    j = int(np.random.default_rng([seed, 11, d, beta, T]).integers(fam.M))
    t0 = time.perf_counter()
    F0, c0, s0, _, Dl = run(d, beta, T, pol, j, seed, 0, MODES[0])
    rows = []
    for mode in MODES:
        for C in BUDGETS:
            F1, c1, s1, used, _ = run(d, beta, T, pol, j, seed, C, mode)
            I_clean = float((F0**2).sum() / 2); I_cf = float((F1**2).sum() / 2); I_obs = float((F1[~c1]**2).sum() / 2)
            N_clean, N_cf, N_obs = int(s0.sum()), int(s1.sum()), int((s1 & ~c1).sum())
            first_div = int(np.argmax(np.abs(F0 - F1) > 0)) + 1 if np.any(F0 != F1) else T + 1
            rows.append({"d": d, "beta": beta, "T": T, "policy": pol, "seed": seed, "j": j, "mode": mode, "C": C,
                         "used": used, "Delta": Dl, "I_clean": I_clean, "I_cf": I_cf, "I_obs": I_obs,
                         "shift_I": I_clean - I_cf, "direct_I": I_cf - I_obs, "N_clean": N_clean, "N_cf": N_cf,
                         "N_obs": N_obs, "shift_N": N_clean - N_cf, "direct_N": N_cf - N_obs,
                         "first_divergence_round": first_div,
                         "cum_regret_clean": float((Dl - F0).sum()), "cum_regret_corr": float((Dl - F1).sum()),
                         "dR": float((F0 - F1).sum()),
                         "simple_regret_clean": float(Dl - F0.max()), "simple_regret_corr": float(Dl - F1.max()),
                         "wall_s": time.perf_counter() - t0})
    return rows


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    tid = sys.argv[2] if len(sys.argv) > 2 else "C7"
    Ts = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [128, 256]
    dims = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 2]
    shard = sys.argv[5] if len(sys.argv) > 5 else "0/1"
    from bo_research.experiment_runner.artifacts import TestDir
    from a_common import to_csv
    jobs = [(d, b, T, pol, s) for T in Ts for d in dims for b in (1, 2) for pol in POLS for s in SEEDS]
    i, n = map(int, shard.split("/")); jobs = jobs[i::n]
    jobs.sort(key=lambda a: -a[2] * (1 + a[0]))
    td = TestDir(tid)
    td.write_config({"test_id": tid, "model": "REP (replacement by f_0 + eps)", "dims": dims, "smoothness": [1, 2],
                     "T": Ts, "budgets": BUDGETS, "modes": MODES, "policies": POLS, "seeds": SEEDS, "shard": shard,
                     "construction": "M1 bump family (identical to C3)", "gp_ucb_rows": "from C3 (same streams)",
                     "label": "EXPLORATORY (C Wave-0 INCONCLUSIVE; run at owner's request)",
                     "hypothesis": "Gibbs randomisation over the same robust acquisition reduces the trajectory-shift "
                                   "term (shift_N/used) relative to argmax GP-UCB / RCGP-UCB on the continuous bump "
                                   "family, transferring the finite-arm C4 result.",
                     "primary_metric": "paired mean shift_N/used and dR/used vs C3 GP-UCB on identical streams",
                     "pass_rule": "PASS iff for d=2 (both modes) gibbs_rcgp8 or gibbs_rcgp32 has paired mean shift_N/used "
                                  "below GP-UCB's (C3) with bootstrap CI of the difference excluding 0 AND clean "
                                  "cumulative regret ratio vs GP-UCB CI upper <= 1.25; FAIL iff both Gibbs variants have "
                                  "larger shift_N/used (CI excluding 0) in both modes; else INCONCLUSIVE."})
    t0 = time.time()
    with Pool(nproc) as pool:
        rows = [r for rr in pool.imap_unordered(one, jobs, chunksize=1) for r in rr]
    to_csv(td.path("raw_results.csv"), rows)
    td.write_manifest(SEEDS[0], notes=[f"command: python experiments/c7_continuous_bump.py {' '.join(sys.argv[1:])}",
                                       f"elapsed_s={time.time() - t0:.0f}"])
    print(json.dumps({"rows": len(rows), "elapsed_s": round(time.time() - t0)}))
