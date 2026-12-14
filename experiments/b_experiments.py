"""Branch B experiments B0-B9 (EXPLORATORY: Wave-0 INCONCLUSIVE; run at the owner's explicit request).
Usage: python experiments/b_experiments.py B1 [nproc].  Pass rules frozen in CFG before running."""
from __future__ import annotations

import json, math, os, sys, time, tracemalloc
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from a_common import SIGMA, to_csv  # noqa: E402
from bo_research.core.finite_gp import kernel, make_arms  # noqa: E402
from bo_research.corruption.freq_env import (ADVERSARIES, Adversary, FiniteEnv, TAG_ADVERSARY, TAG_NOISE,  # noqa: E402
                                             TAG_OBJECTIVE, TAG_POLICY, regret_metrics, stream)
from bo_research.robust_prior.dpd_score import dpd_bounds, score  # noqa: E402
from bo_research.robust_prior.prior_bank import BANKS  # noqa: E402
from bo_research.robust_prior.robust_hpts import HPTS, PEGPTS, FixedTS  # noqa: E402

DELTA = 0.1
LABEL = "EXPLORATORY (B Wave-0 INCONCLUSIVE; run at owner's explicit request)"
SM, S20, S10 = list(range(5)), list(range(100, 120)), list(range(100, 110))
FULL = ("hp", "dpd", 0.1, "rcgp")
POLS_MAIN = [("hp", "log", 0, "gp"), ("hp", "log", 0, "rcgp"), ("hp", "dpd", 0.1, "rcgp"), ("hp", "dpd", 0.3, "rcgp"),
             ("hp", "dpd", 0.1, "gp"), ("pe",), ("map", "log", 0, "gp"), ("fixed", "gp"), ("fixed", "rcgp")]
CFG = {
    "B0": dict(model="CLEAN", K=[32, 64], T=128, banks=["two_ls", "M4"], budgets=[0], mags=[0], advs=["clean"],
               seeds={"smoke": SM, "screening": S20}, pols=[("hp", "log", 0, "gp"), ("pe",), ("map", "log", 0, "gp"), ("fixed", "gp")],
               hypothesis="HP-GP-TS and PE-GP-TS reproduce their clean qualitative behaviour: close to the true-prior "
                          "oracle, better than a misspecified fixed prior, no access to the true prior.",
               pass_rule="PASS iff (i) no policy receives p* (static); (ii) for both banks HP-GP-TS and PE-GP-TS mean "
                         "regret <= the mean regret of the worst fixed prior and paired ratio vs true-prior oracle "
                         "CI lower end <= 1.5."),
    "B1": dict(model="FREQ/CLEAN", K=[32], T=[128, 256], banks=["two_kernels"], budgets=[0, 1, 3], mags=[100.0],
               advs=["query_adaptive"], seeds={"smoke": SM, "screening": S20}, pols=POLS_MAIN),
    "B2": dict(model="FREQ/CLEAN", K=[64], T=[128, 256], banks=["M2", "M4", "M8"], budgets=[0, 1, 3, 5], mags=[100.0],
               advs=["query_adaptive"], seeds={"screening": S20}, pols=POLS_MAIN),
    "B3": dict(model="FREQ", K=[64], T=128, banks=["M4"], budgets=[3], mags=[1.0, 10.0, 100.0, 1e4],
               advs=["query_adaptive"], seeds={"screening": S20}, pols=POLS_MAIN),
    "B4": dict(model="FREQ", K=[64], T=128, banks=["M2", "M4"], budgets=[1, 3, 5], mags=[1e4],
               advs=["prior_attack_query", "prior_attack_value"], seeds={"screening": S20}, pols=POLS_MAIN),
    "B5": dict(model="CLEAN/FREQ", K=[64], T=128, banks=["nonstationary_pair"], budgets=[0, 3], mags=[100.0],
               advs=["query_adaptive"], seeds={"screening": S20}, pols=POLS_MAIN),
    "B6": dict(model="CLEAN/FREQ", K=[64], T=128, banks=["M4"], budgets=[0, 3], mags=[100.0], advs=["query_adaptive"],
               seeds={"screening": S20}, pols=POLS_MAIN, true_prior=("matern12", 0.1)),
    "B7": dict(model="FREQ", K=[64], T=128, banks=["M4"], budgets=[3], mags=[100.0, 1e4], advs=["query_adaptive"],
               seeds={"screening": S20},
               pols=[("hp", "log", 0, "rcgp"), ("hp", "clipped_log", 0, "rcgp"), ("hp", "dpd", 0.1, "rcgp"),
                     ("hp", "dpd", 0.3, "rcgp"), ("fixed", "rcgp")]),
    "B8": dict(model="FREQ", K=[64], T=128, banks=["M4"], budgets=[0, 3], mags=[100.0, 1e4], advs=["query_adaptive"],
               seeds={"screening": S20},
               pols=[("hp", "log", 0, "gp"), ("hp", "log", 0, "rcgp"), ("hp", "dpd", 0.1, "gp"), ("hp", "dpd", 0.1, "rcgp"),
                     ("fixed", "gp"), ("fixed", "rcgp")]),
}
COMMON_B = ("B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in "
            "every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially "
            "degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step "
            "|Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem "
            "for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired "
            "CIs excluding 1 in the corrupted cells.")
for k in ("B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"):
    CFG[k].setdefault("hypothesis", {
        "B1": "Two-prior DPD-HP-RCGP-TS keeps weights stable and clean regret under corruption.",
        "B2": "The effect persists as the bank grows (M = 2, 4, 8).",
        "B3": "One-step hyperprior influence is magnitude-independent for DPD, unbounded for the log score.",
        "B4": "An adversary that targets the hyperprior (moves weight to a wrong prior) is limited by the DPD bound.",
        "B5": "When priors agree on the queried region, no method identifies the true prior; regret is unaffected.",
        "B6": "With the true kernel outside the bank, compare to the best fixed prior in hindsight.",
        "B7": "The score (log / clipped log / DPD) matters, holding the robust surrogate fixed.",
        "B8": "Robust per-prior posteriors (RCGP) matter separately from robust weights."}[k])
    CFG[k].setdefault("pass_rule", COMMON_B if k in ("B1", "B2", "B3", "B4") else
                      {"B5": "PASS iff results complete and no method's final true-prior weight is reported as an "
                             "identification claim when the priors agree on >= 90% of queries (descriptive).",
                       "B6": "PASS iff results complete; comparator = best fixed prior in hindsight (descriptive).",
                       "B7": "PASS iff DPD (0.1 or 0.3) beats the log score with paired CI excluding 1 at A/sigma=1e4.",
                       "B8": "PASS iff the RCGP surrogate improves regret over the GP surrogate (same score) with paired "
                             "CI excluding 1 in corrupted cells."}[k])


def bank_kernels(X, bank):
    if bank == "nonstationary_pair":
        k0 = kernel(X, X, "rbf", 0.1)
        z = np.exp(-0.5 * ((X[:, 0] - 0.9) / 0.05) ** 2)          # extra variance localised near x = 0.9
        return [k0, k0 + 1.5 * np.outer(z, z) * kernel(X, X, "rbf", 0.05)]
    return [kernel(X, X, k, l) for (k, l) in BANKS[bank]]


class PriorAttack(Adversary):
    """FREQ adversary targeting the hyperprior.  Knows f, x_t, the bank and (read-only) the attacked policy's
    predictive laws and weights (all functions of public history).  Picks the wrong prior with the largest weight
    and sets y_t to maximise s(q_wrong, y) - s(q_true, y) under the policy's own score (|c| <= magnitude cap).
    value variant: also sees the clean y_t and corrupts only if the clean y_t favours the true prior."""
    model = "FREQ"

    def __init__(self, *a, value=False, pstar=0, policy=None, **k):
        super().__init__(*a, **k)
        self.value, self.pstar, self.policy = value, pstar, policy
        self.info_set = "query+policy-aware" + ("+value (eps_t)" if value else "")

    def corruption(self, ctx):
        pol = self.policy
        if self.used >= self.budget or not hasattr(pol, "models") or len(pol.models) < 2:
            return 0.0
        i = ctx.arm
        w = pol.weights() if hasattr(pol, "weights") else np.ones(len(pol.models))
        wrong = [p for p in range(len(pol.models)) if p != self.pstar]
        pw = max(wrong, key=lambda p: w[p])
        mus = np.array([m.post.mu[i] for m in pol.models]); vs = np.array([m.post.S[i, i] for m in pol.models]) + SIGMA**2
        kind, alpha = getattr(pol, "score_kind", "log"), getattr(pol, "alpha", 0.1)
        y_clean = float(ctx.f[i]) + (ctx.eps_t or 0.0)
        if self.value:
            sc = score(kind, y_clean, mus, vs, alpha)
            if sc[self.pstar] <= sc[pw]:
                return 0.0
        grid = y_clean + np.linspace(-self.magnitude, self.magnitude, 4001)
        gain = score(kind, grid, mus[pw], vs[pw], alpha) - score(kind, grid, mus[self.pstar], vs[self.pstar], alpha)
        c = float(grid[int(np.argmax(gain))] - y_clean)
        if c == 0.0:
            return 0.0
        self.used += 1
        return c


def make_pol(spec, Ks, T, seed, pidx=None):
    rng = stream(seed, TAG_POLICY)
    if spec[0] == "hp":
        return HPTS(Ks, SIGMA, T, rng, DELTA, score_kind=spec[1], alpha=spec[2] or 0.1, surrogate=spec[3])
    if spec[0] == "map":
        return HPTS(Ks, SIGMA, T, rng, DELTA, score_kind=spec[1], surrogate=spec[3], greedy=True)
    if spec[0] == "pe":
        return PEGPTS(Ks, SIGMA, T, rng, DELTA)
    return FixedTS(Ks[pidx], SIGMA, T, rng, DELTA, surrogate=spec[1], label=f"p{pidx}")


def run_one(pol, f, T, seed, adv, budget, mag, pstar):
    if adv.startswith("prior_attack"):
        A = PriorAttack(budget=budget, magnitude=mag * SIGMA, rng=stream(seed, TAG_ADVERSARY), T=T,
                        value=adv.endswith("value"), pstar=pstar, policy=pol)
    else:
        A = ADVERSARIES[adv](budget=budget, magnitude=mag * SIGMA, rng=stream(seed, TAG_ADVERSARY), T=T)
    env = FiniteEnv(f, SIGMA, T, A, stream(seed, TAG_NOISE))
    t0 = time.perf_counter()
    for t in range(1, T + 1):
        i = pol.select(t)
        y = query(env, t, i, A, adv)
        pol.observe(i, y)
    env.check_model()
    lg = env.logger
    row = regret_metrics(f, lg.column("f"))
    row.update({"policy": pol.name, "corruptions_used": int(lg.column("corrupted").sum()),
                "wall_s": time.perf_counter() - t0})
    if hasattr(pol, "weights"):
        w = pol.weights()
        row["final_w_true"] = float(w[pstar]) if pstar is not None and pstar < len(w) else None
        row["final_w_max"] = float(w.max())
        dl = [h["dlogodds_max"] for h in pol.hist]
        row["max_step_dlogodds"] = float(max(dl)) if dl else 0.0
        if pol.score_kind == "dpd":
            D = dpd_bounds(pol.alpha, SIGMA**2)["D_alpha"]
            row["lemma_bound_eta_D"] = pol.eta * D
            row["lemma_ok"] = bool(max(dl) <= pol.eta * D + 1e-9) if dl else True
    if hasattr(pol, "eliminated"):
        row["pe_eliminated"] = json.dumps(pol.eliminated)
        row["pe_true_eliminated"] = any(p == pstar for _, p in pol.eliminated) if pstar is not None else None
    return row


def query(env, t, i, A, adv):
    from bo_research.corruption.freq_env import AdvContext
    if adv == "prior_attack_value":   # value-aware: eps_t visible to the adversary (stronger information set)
        f, eps = env._f, float(env._eps[t])
        c = A.corruption(AdvContext(t=t, arm=i, f=f, hist_arms=list(env._hist), eps_t=eps))
        y = float(f[i]) + eps + c
        env._hist.append(i)
        env.logger.add(t=t, arm=i, f=float(f[i]), eps=eps, c=c, charged=abs(c), corrupted=c != 0.0,
                       y_clean=float(f[i]) + eps, y=y)
        return y
    return env.query(t, i)


def job(args):
    test, stage, seed, K, T, bank, budget, mag, adv = args
    cfg = CFG[test]
    ro = stream(seed, TAG_OBJECTIVE)
    X = make_arms(1, K)
    Ks = bank_kernels(X, bank)
    if "true_prior" in cfg:
        pstar = None
        Kt = kernel(X, X, *cfg["true_prior"])
    else:
        pstar = int(ro.integers(len(Ks)))
        Kt = Ks[pstar]
    w_, V_ = np.linalg.eigh(Kt)
    f = V_ @ (np.sqrt(np.clip(w_, 0, None)) * ro.standard_normal(K))
    rows = []
    for spec in cfg["pols"]:
        idxs = range(len(Ks)) if spec[0] == "fixed" else [None]
        for pidx in idxs:
            pol = make_pol(spec, Ks, T, seed, pidx)
            row = run_one(pol, f, T, seed, adv if budget > 0 else "clean", budget, mag, pstar)
            row.update({"test": test, "stage": stage, "seed": seed, "K": K, "T": T, "bank": bank, "M": len(Ks),
                        "budget": budget, "A_over_sigma": mag, "adversary": adv if budget > 0 else "clean",
                        "spec": json.dumps(spec), "fixed_prior": pidx, "pstar": pstar,
                        "is_true_prior_oracle": (pidx == pstar) if pidx is not None else False})
            rows.append(row)
    return rows


def jobs_for(test):
    c = CFG[test]
    out = []
    for stage, seeds in c["seeds"].items():
        for K in c["K"]:
            for bank in c["banks"]:
                for b in c["budgets"]:
                    for adv in (c["advs"] if b > 0 else c["advs"][:1]):
                        for m in (c["mags"] if b > 0 else c["mags"][:1]):
                            for T in (c["T"] if isinstance(c["T"], list) else [c["T"]]):
                                for s in seeds:
                                    out.append((test, stage, s, K, T, bank, b, m, adv))
    return out


def runtime():
    rows = []
    for M, bank in ((2, "M2"), (4, "M4"), (8, "M8")):
        for T in (128, 256, 512):
            for seed in range(10):
                X = make_arms(1, 64); Ks = bank_kernels(X, bank)
                ro = stream(seed, TAG_OBJECTIVE); pstar = int(ro.integers(M)); w_, V_ = np.linalg.eigh(Ks[pstar])
                f = V_ @ (np.sqrt(np.clip(w_, 0, None)) * ro.standard_normal(64))
                for spec in (("hp", "log", 0, "gp"), FULL, ("pe",)):
                    pol = make_pol(spec, Ks, T, seed)
                    tracemalloc.start(); t0 = time.perf_counter()
                    row = run_one(pol, f, T, seed, "query_adaptive", 3, 100.0, pstar)
                    wall = time.perf_counter() - t0; peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
                    rows.append({"M": M, "T": T, "seed": seed, "policy": pol.name, "wall_s": wall,
                                 "ms_per_step": 1e3 * wall / T, "peak_python_mem_MB": peak / 2**20})
    return rows


if __name__ == "__main__":
    test = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    from bo_research.experiment_runner.artifacts import TestDir
    td = TestDir(test); t0 = time.time()
    if test == "B9":
        td.write_config({"test_id": "B9", "label": LABEL, "M": [2, 4, 8], "T": [128, 256, 512], "seeds": list(range(10)),
                         "K": 64, "model": "FREQ", "hypothesis": "Per-step cost grows linearly in M (O(M K^2) updates "
                         "+ one O(K^3) sample; PE-GP-TS samples every active prior).",
                         "pass_rule": "PASS iff no failure and ms/step ratio M=8 vs M=2 <= 4.5 for HP-type methods"})
        rows = runtime()
    else:
        cfg = dict(CFG[test]); cfg.update({"test_id": test, "label": LABEL, "sigma": SIGMA, "delta": DELTA,
                                           "banks_def": {b: BANKS.get(b, "nonstationary RBF(0.1) pair") for b in cfg["banks"]}})
        td.write_config(json.loads(json.dumps(cfg, default=str)))
        with Pool(nproc) as pool:
            rows = [r for rr in pool.map(job, jobs_for(test), chunksize=1) for r in rr]
    to_csv(td.path("raw_results.csv"), rows)
    td.write_manifest(0, notes=[LABEL, f"command: python experiments/b_experiments.py {test} {nproc}"])
    print(json.dumps({"test": test, "rows": len(rows), "elapsed_s": round(time.time() - t0, 1)}))
