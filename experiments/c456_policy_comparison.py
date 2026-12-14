"""Branch C tests C4 (policy comparison), C5 (horizon scaling), C6 (exploration floor) on the exact finite-arm
engine.  EXPLORATORY (C Wave-0 INCONCLUSIVE; run at the owner's explicit request).

Pairing (common random numbers): for every (seed, policy) a CLEAN run and corrupted runs with budget C share the
objective (OBJECTIVE stream), the per-round noise eps_t (NOISE stream, pre-generated per round) and the policy
stream (POLICY).  Policies draw a fixed number of policy variates per round (GP-TS: K normals; Gibbs: 1 uniform;
UCB: none), so the streams stay aligned; RGP-PE draws are data-dependent -> crn_exact=False for it.

Per run we record, besides regret on the clean f:
 * one-step policy sensitivity q_t = TV(pi_t(H_t), pi_t(H_t^rep)) along the corrupted trajectory, where H_t^rep has
   the SAME queries but the clean observations y_clean = f(x_u)+eps_u (a 'repaired shadow' policy fed y_clean).
   Deterministic policies: q_t = 1{argmax differs}.  GP-TS: pi_t estimated by 512 posterior samples with COMMON
   normals for both histories (the GP covariance does not depend on y, so the estimate is exact up to MC on the
   argmax law).  RGP-PE: not defined (NaN).
 * coupling proxy  Bhat = G * sum_t min(1, sum_{u<=t} q_u),  G = max f - min f (corrected Theorem C1 form, see
   C0; q measured path-wise along the corrupted run -> a diagnostic proxy, not the theorem's expectation).
 * bump objective only: C3-style information decomposition I = sum f(x_t)^2/(2 sigma^2):
   shift_I = I_clean - I_cf, direct_I = I_cf - I_obs (I_obs drops corrupted rounds); same for support counts N.
Usage: python experiments/c456_policy_comparison.py C4|C5|C6 [nproc]"""
from __future__ import annotations

import json, math, os, sys, time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from a_common import DELTA, SIGMA, make_policy, problem, theory, to_csv  # noqa: E402
from bo_research.baselines.finite_policies import GPTS, RGPPE  # noqa: E402
from bo_research.budget_free.algorithm import upstream_beta  # noqa: E402
from bo_research.core.finite_gp import kernel, make_arms, psd_factor  # noqa: E402
from bo_research.corruption.freq_env import (ADVERSARIES, FiniteEnv, TAG_ADVERSARY, TAG_NOISE, TAG_OBJECTIVE,  # noqa
                                             TAG_POLICY, regret_metrics, stream)
from bo_research.trajectory_stability.gibbspolicy import GibbsUCB  # noqa: E402
from bo_research.trajectory_stability.softmax_sensitivity import tv  # noqa: E402

LABEL = "EXPLORATORY (C Wave-0 INCONCLUSIVE; run at owner's explicit request)"
SM, S30 = list(range(5)), list(range(200, 230))
NMC = 512
# eta grid frozen before C4 ran: the spec's sparse grid {0.1, 0.5, 1} plus {8, 32} (the smoke run showed eta <= 2 is
# close to uniform sampling at this acquisition scale, sqrt(beta'_t) ~ 6)
P_C4 = ["GP-UCB[d/3]", "GP-UCB{u}", "GP-TS", "FC[0]", "FC{u}[0]", "RGP-PE[oracle]", "Gibbs-RCGP(0.1)", "Gibbs-RCGP(0.5)",
        "Gibbs-RCGP(1)", "Gibbs-RCGP(8)", "Gibbs-RCGP(32)", "Gibbs-GP(32)", "Gibbs-RCGP{u}(8)", "Gibbs-RCGP{u}(32)"]
CFG = {
    "C4": dict(objectives=["bump", "gp"], d=[1], K=[64], T=[128], budgets=[1, 2, 4, 8], eps=[0.0],
               advs={"bump": ["rep_in_support", "query_adaptive"], "gp": ["rep_value", "query_adaptive"]},
               seeds={"smoke": SM, "screening": S30}, pols=P_C4,
               hypothesis="The trajectory-shift amplification (regret change per corruption beyond the direct erased "
                          "information) is not specific to GP-UCB, and the Gibbsized robust policy (Gibbs-RCGP) has a "
                          "better robustness/regret trade-off than strong robust baselines.",
               pass_rule="C main-branch PASS iff ALL of: (i) under REP the paired mean shift_I (bump) has 95% CI > 0 "
                         "for GP-UCB[d/3] AND for at least one other policy; (ii) some Gibbs-RCGP variant (eta in {0.1,0.5,1,8,32}, theory or "
                         "{u} schedule; Holm-corrected over the 7 variants) has corrupted cumulative regret below the best of {FC[0], FC{u}[0], RGP-PE[oracle]} with paired ratio CI "
                         "upper < 1 in at least one corrupted cell and in no cell CI lower > 1; (iii) its clean ratio "
                         "vs GP-UCB{u} has CI upper <= 1.25; (iv) the path-wise coupling proxy covers the mean |dR| "
                         "(mean dR <= mean Bhat) in every cell for every policy with defined q.  FAIL iff (ii) fails "
                         "with Gibbs-RCGP strictly worse (ratio CI lower > 1) than FC[0] in every corrupted cell, or "
                         "shift_I CI includes 0 for all policies.  Else INCONCLUSIVE."),
    "C5": dict(objectives=["bump"], d=[1, 2], K=[64], T=[128, 256, 512, 1024], budgets=[4], eps=[0.0],
               advs={"bump": ["rep_in_support"]}, seeds={"screening": S30},
               pols=["GP-UCB[d/3]", "GP-UCB{u}", "GP-TS", "FC[0]", "Gibbs-RCGP(8)", "Gibbs-RCGP(32)", "Gibbs-GP(32)"],
               hypothesis="The per-corruption regret change grows with T for GP-UCB (trajectory shift persists) and "
                          "grows more slowly for Gibbs-RCGP.",
               pass_rule="PASS iff for every policy the log-log slope of mean dR vs T is estimated with a bootstrap "
                         "CI (descriptive) AND the Gibbs-RCGP(8) or (32) slope CI upper < the GP-UCB[d/3] slope CI lower in "
                         "at least one d; FAIL iff Gibbs-RCGP slope CI lower > GP-UCB slope CI upper for both d; "
                         "else INCONCLUSIVE."),
    "C6": dict(objectives=["bump", "gp"], d=[1], K=[64, 128], T=[256], budgets=[4], eps=[0.0, 0.05, 0.1],
               advs={"bump": ["rep_in_support"], "gp": ["rep_value"]}, seeds={"screening": S30},
               pols=["Gibbs-RCGP(8)", "Gibbs-RCGP(32)", "Gibbs-GP(32)", "Gibbs-RCGP{u}(32)"],
               hypothesis="A uniform exploration floor eps shrinks one-step sensitivity by (1-eps) and buys "
                          "corrupted-regret robustness at a clean-regret cost.",
               pass_rule="PASS iff some eps > 0 reduces corrupted regret vs eps=0 (paired CI excluding 0) with a clean "
                         "regret increase of at most 10% (paired ratio CI upper <= 1.10) for Gibbs-RCGP; FAIL iff "
                         "every eps > 0 increases both clean and corrupted regret (CI lower > 0); else INCONCLUSIVE."),
}


def bump_problem(seed, d, K):
    """Finite analogue of the M1 bump: f = Delta (1 - (r/h)^2)_+^2 around a random arm, Delta = 4 sigma,
    h = 0.1 (d=1) / 0.25 (d=2); model kernel RBF with lengthscale h/2 and variance Delta^2."""
    rng = stream(seed, TAG_OBJECTIVE)
    X = make_arms(d, K, rng)
    h = 0.1 if d == 1 else 0.25
    Dl = 4 * SIGMA
    j = int(rng.integers(K))
    r = np.linalg.norm(X - X[j], axis=1) / h
    f = Dl * np.clip(1 - r**2, 0, None) ** 2
    return X, Dl**2 * kernel(X, X, "rbf", h / 2), f


def make(name, Km, T, seed, eps, Tc, A):
    if name.startswith("Gibbs"):
        robust = "RCGP" in name
        eta = float(name.split("(")[1].rstrip(")"))
        th = theory(Km.shape[0], float(np.max(np.diag(Km))), T)
        fn = (lambda t: upstream_beta(t, 0)) if "{u}" in name else None
        p = GibbsUCB(Km, SIGMA, T, stream(seed, TAG_POLICY), DELTA, eta=eta, eps=eps, robust=robust, theory=th,
                     sqrt_beta_fn=fn)
        p.name = name + (f"[eps={eps:g}]" if eps else "")
        return p
    return make_policy(name, Km, T, seed, Tc=Tc, A=A)


def pi_of(pol, t, Z):
    if isinstance(pol, RGPPE):
        return None
    if isinstance(pol, GPTS):
        F, _ = psd_factor(pol.post.S)
        s = pol.post.mu[:, None] + F @ Z
        return np.bincount(np.argmax(s, 0), minlength=pol.nK) / Z.shape[1]
    return pol.action_distribution(t)


def run(name, Km, f, T, seed, eps, adv, C, mag, track):
    Tc = C if adv != "clean" else 0
    pol = make(name, Km, T, seed, eps, Tc, mag)
    shadow = make(name, Km, T, seed, eps, Tc, mag) if track else None
    A = ADVERSARIES[adv](budget=C, magnitude=mag, rng=stream(seed, TAG_ADVERSARY), T=T)
    env = FiniteEnv(f, SIGMA, T, A, stream(seed, TAG_NOISE))
    zr = np.random.default_rng([seed, 55, T])
    q = np.zeros(T); diverged = False; qdef = not isinstance(pol, RGPPE)   # q undefined for RGP-PE (epoch logic)
    t0 = time.perf_counter()
    for t in range(1, T + 1):
        if track and diverged and qdef:
            Z = zr.standard_normal((Km.shape[0], NMC)) if isinstance(pol, GPTS) else None
            pa, pb = pi_of(pol, t, Z), pi_of(shadow, t, Z)
            if pa is None:
                qdef = False
            else:
                q[t - 1] = tv(pa, pb)
        i = pol.select(t)
        y = env.query(t, i)
        pol.observe(i, y)
        if track:
            row = env.logger.rows[-1]
            shadow.observe(i, row["y_clean"])
            diverged = diverged or row["corrupted"]
    env.check_model()
    lg = env.logger
    return dict(F=lg.column("f"), corr=lg.column("corrupted").astype(bool), arms=lg.column("arm").astype(int),
                q=q if qdef else None, wall=time.perf_counter() - t0, name=pol.name,
                crn_exact=not isinstance(pol, RGPPE))


def job(args):
    test, stage, obj, d, K, T, seed, eps = args
    cfg = CFG[test]
    if obj == "bump":
        X, Km, f = bump_problem(seed, d, K)
    else:
        X, Km, f = problem(seed, d, K, "rbf", objective="gp")
    G = float(f.max() - f.min())
    mag = 100 * SIGMA
    rows = []
    for name in cfg["pols"]:
        if eps and not name.startswith("Gibbs"):
            continue
        c0 = run(name, Km, f, T, seed, eps, "clean", 0, mag, False)
        R0 = regret_metrics(f, c0["F"])
        sup0 = c0["F"] > 0
        base = {"test": test, "stage": stage, "objective": obj, "d": d, "K": K, "T": T, "seed": seed, "eps": eps,
                "policy": c0["name"], "policy_key": name, "G": G, "crn_exact": c0["crn_exact"]}
        rows.append({**base, "adversary": "clean", "C": 0, "used": 0, "cum_regret": R0["cum_regret"],
                     "simple_regret": R0["simple_regret"], "wall_s": c0["wall"]})
        for adv in cfg["advs"][obj]:
            for C in cfg["budgets"]:
                c1 = run(name, Km, f, T, seed, eps, adv, C, mag, True)
                R1 = regret_metrics(f, c1["F"])
                F0, F1, k1 = c0["F"], c1["F"], c1["corr"]
                div = np.flatnonzero(c0["arms"] != c1["arms"])
                r = {**base, "adversary": adv, "C": C, "used": int(k1.sum()), "cum_regret": R1["cum_regret"],
                     "simple_regret": R1["simple_regret"], "clean_cum_regret": R0["cum_regret"],
                     "dR": R1["cum_regret"] - R0["cum_regret"],
                     "first_divergence": int(div[0]) + 1 if div.size else T + 1,
                     "hamming": int(div.size), "wall_s": c1["wall"]}
                if c1["q"] is not None:
                    q = c1["q"]
                    r.update({"sum_q": float(q.sum()), "max_q": float(q.max()),
                              "Bhat": float(G * np.minimum(1.0, np.cumsum(q)).sum())})
                if obj == "bump":
                    s2 = 2 * SIGMA**2
                    I_clean, I_cf, I_obs = (F0**2).sum() / s2, (F1**2).sum() / s2, (F1[~k1]**2).sum() / s2
                    sup1 = F1 > 0
                    r.update({"I_clean": I_clean, "I_cf": I_cf, "I_obs": I_obs, "shift_I": I_clean - I_cf,
                              "direct_I": I_cf - I_obs, "N_clean": int(sup0.sum()), "N_cf": int(sup1.sum()),
                              "N_obs": int((sup1 & ~k1).sum()), "shift_N": int(sup0.sum() - sup1.sum()),
                              "direct_N": int((sup1 & k1).sum())})
                rows.append(r)
    return rows


def jobs_for(test):
    c = CFG[test]
    return [(test, st, o, d, K, T, s, e) for st, ss in c["seeds"].items() for o in c["objectives"] for d in c["d"]
            for K in c["K"] for T in c["T"] for e in c["eps"] for s in ss]


if __name__ == "__main__":
    test = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    sub = sys.argv[3] if len(sys.argv) > 3 else None          # optional "i/n" shard for Kaggle
    from bo_research.experiment_runner.artifacts import TestDir
    jobs = jobs_for(test)
    if sub:
        i, n = map(int, sub.split("/")); jobs = jobs[i::n]
    td = TestDir(test if not sub else f"{test}_s{sub.replace('/', 'of')}"); t0 = time.time()
    cfg = dict(CFG[test]); cfg.update({"test_id": test, "label": LABEL, "sigma": SIGMA, "delta": DELTA,
                                       "FREQ_magnitude": "100 sigma", "NMC_TS": NMC, "n_jobs": len(jobs)})
    td.write_config(cfg)
    # longest jobs first for load balance
    jobs.sort(key=lambda a: -a[5] * (a[4] ** 1.5))
    with Pool(nproc) as pool:
        rows = [r for rr in pool.imap_unordered(job, jobs, chunksize=1) for r in rr]
    to_csv(td.path("raw_results.csv"), rows)
    td.write_manifest(0, notes=[LABEL, f"command: python experiments/c456_policy_comparison.py {' '.join(sys.argv[1:])}"])
    print(json.dumps({"test": test, "rows": len(rows), "elapsed_s": round(time.time() - t0, 1)}))
