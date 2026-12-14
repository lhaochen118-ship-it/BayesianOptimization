"""Branch A Wave-1/2 experiments (EXPLORATORY: Wave 0 = INCONCLUSIVE; run at the owner's explicit request).
Usage: python experiments/a_experiments.py A0 [nproc]      (A0..A9)
Pass rules are frozen in CONFIGS below BEFORE any run (00_AGENT_PROTOCOL §1.1)."""
from __future__ import annotations

import json
import math
import os
import sys
import time
import tracemalloc
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from a_common import ORACLE, SIGMA, instrumented_run, make_policy, problem, to_csv  # noqa: E402

SMOKE = list(range(0, 5))
SCREEN20 = list(range(100, 120))
SCREEN30 = list(range(100, 130))
A_MAIN = ["MS-FRCGP", "MS-FRCGP{u}", "FC[oracle]", "FC[0]", "FC[count]", "FC{u}[0]", "FC{u}[count]", "FC{u}[oracle]",
          "A2[oracle]", "A2[0]", "GP-UCB", "GP-UCB{u}", "RGP-PE[oracle]"]
LABEL = "EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request)"

CONFIGS = {
    "A0": dict(model="ADD", objective="rkhs", d=1, K=[64], T=[128], budgets=[0, 1, 3, 5], mags=[1.0],
               adversaries=["add_dist_aware"], seeds={"smoke": SMOKE, "screening": SCREEN20},
               policies=["FS-Alg3", "FS-Alg3[literal]", "FS-Alg1[oracle]", "GP-UCB[FS-beta]", "GP-UCB",
                         "RGP-PE[oracle]"],
               hypothesis="Our port of Fast-Slow Alg. 3 (unknown C_add) reproduces the theorem-level behaviour: "
                          "nesting, robust-layer validity, optimum retention and Lemma-6-type corruption dilution, "
                          "without receiving C_add.",
               primary_metric="robust-layer confidence coverage and x* retention (fraction of runs); cumulative regret",
               pass_rule="PASS iff (i) FS-Alg3 constructor takes no C (static); (ii) nesting+monotonicity hold at "
                         "every round of every intersect-mode run; (iii) for C_add>0 the robust layers (2^l >= C) "
                         "keep f inside their running bands in >= 90% of runs (1-delta); (iv) x* retained by "
                         "robust layers in >= 90% of runs; (v) corruption seen by the first robust layer <= "
                         "3 + B0 ln(4(1+log2 T)/delta) in >= 90% of runs.  FAIL if (ii) fails or (iii)/(iv) < 90%."),
    "A1": dict(model="FREQ", objective="gp", d=1, K=[64], T=[128], budgets=[0, 1, 2, 4], mags=[100.0],
               adversaries=["query_adaptive"], seeds={"smoke": SMOKE, "screening": SCREEN20},
               policies=["FC[oracle]", "FC[0]", "FC{u}[oracle]", "FC{u}[0]", "GP-UCB", "GP-UCB[d/3]", "GP-UCB{u}"],
               hypothesis="FC-RCGP-UCB with exact theory constants matches the official algorithm; its known-T_c "
                          "confidence band is valid; with T_c=0 it is exactly GP-UCB (zero-cost).",
               primary_metric="band coverage (all rounds, all arms) and cumulative regret",
               pass_rule="PASS iff (i) FC[0] and GP-UCB[beta'(delta/3)] produce identical trajectories in every clean "
                         "run whose observations all lie in the plateau; (ii) FC[oracle] band covers f at every "
                         "round in >= 90% of runs for every T_c; (iii) clean paired ratio FC[oracle,T_c=0]/GP-UCB "
                         "has 95% CI upper end <= 1.10."),
    "A2": dict(model="FREQ", objective="gp", d=1, K=[64], T=[128], budgets=[0, 1, 2, 4], mags=[100.0],
               adversaries=["query_adaptive"], seeds={"smoke": SMOKE, "screening": SCREEN20},
               policies=["A2[oracle]", "A2[0]", "FC[oracle]", "FC[0]", "GP-UCB", "GP-UCB[d/3]"],
               hypothesis="A2-RCGP-UCB (anchor + lagged adaptive centre) with exact constants is valid and zero-cost.",
               primary_metric="band coverage and cumulative regret",
               pass_rule="PASS iff (i) A2[0] == GP-UCB[beta'(delta/3)] trajectories in clean all-in-plateau runs; "
                         "(ii) A2[oracle] band coverage >= 90% of runs per T_c; (iii) clean ratio A2/GP-UCB CI upper "
                         "<= 1.10."),
    "A3": dict(model="FREQ/CLEAN", objective="gp", d=2, K=[64], T=[128], budgets=[0, 1, 2, 4],
               mags=[1.0, 10.0, 100.0, 1e4], adversaries=["query_adaptive", "value_adaptive"],
               seeds={"smoke": SMOKE, "screening": SCREEN30}, policies=["FC[count]", "FC{u}[count]"],
               hypothesis="The P-IMQ plateau count estimates T_c with few clean false positives but misses "
                          "in-plateau corruptions (underestimation for small A/sigma).",
               primary_metric="false positives (clean flagged), false negatives (corrupted unflagged), T_hat_c - T_c",
               pass_rule="PASS iff diagnostics (FP, FN, FPR, FNR, count error) are complete for every cell, for "
                         "both the theory plateau and the App.-I practical plateau (this test cannot make A PASS)."),
    "A4": dict(model="FREQ", objective="gp", d=1, K=[64, 128], T=[128], budgets=[0, 1, 2, 4], mags=[100.0],
               adversaries=["query_adaptive"], seeds={"smoke": SMOKE},
               policies=["MS-FRCGP", "MS-FRCGP[literal]", "MS-FRCGP{u}"],
               hypothesis="MS-FRCGP layer invariants hold: nesting, monotone sets, x* retained by robust layers, "
                          "deterministic replay.",
               primary_metric="invariant pass rates",
               pass_rule="PASS iff for intersect-mode runs nesting+monotonicity hold at every round, replay is "
                         "bit-identical, and x* is never removed from robust layers in clean runs (and in >= 90% of "
                         "corrupted runs)."),
    "A5": dict(model="FREQ", objective="gp", d=1, K=[64], T=[128], budgets=[1, 2, 4], mags=[1.0, 10.0, 100.0, 1e4],
               adversaries=["query_adaptive"], seeds={"screening": SCREEN20}, policies=A_MAIN,
               hypothesis="MS-FRCGP is magnitude-robust: regret does not grow with A/sigma, no numerical failures.",
               primary_metric="cumulative regret vs A/sigma (paired)",
               pass_rule="PASS iff (i) zero numerical/policy failures (incl. A/sigma up to 1e15 limit test); "
                         "(ii) for every T_c, the paired ratio MS-FRCGP(A=1e4)/MS-FRCGP(A=10) has CI upper <= 1.10; "
                         "(iii) MS-FRCGP is competitive with known-T_c FC: paired ratio vs FC[oracle] CI upper <= 1.10."),
    "A6": dict(model="FREQ", objective="gp", d=1, K=[64], T=[128], budgets=[1, 4], mags=[1.0, 100.0],
               adversaries=["oblivious", "query_adaptive", "value_adaptive"], seeds={"screening": SCREEN20},
               policies=A_MAIN,
               hypothesis="The robust confidence events hold for oblivious and query-adaptive adversaries but can "
                          "fail for the value-adaptive adversary.",
               primary_metric="E_conf coverage on the uncorrupted subsequence; robust-layer coverage; regret",
               pass_rule="PASS iff for oblivious and query-adaptive adversaries the uncorrupted-subsequence E_conf "
                         "event and the MS-FRCGP robust-layer bands hold in >= 90% of runs (report value-adaptive "
                         "separately)."),
    "A7": dict(model="FREQ", objective="gp", d=[1, 2, 4], K={1: 64, 2: 64, 4: 128}, T=[128, 256, 512],
               budgets=[0, 4], mags=[100.0], adversaries=["query_adaptive"], seeds={"screening": SCREEN30},
               policies=["MS-FRCGP", "MS-FRCGP{u}", "FC[0]", "FC{u}[0]", "FC[oracle]", "GP-UCB", "GP-UCB{u}", "A2[0]"],
               hypothesis="MS-FRCGP's clean-regime overhead is at most polylogarithmic in T.",
               primary_metric="log-log slope of mean cumulative regret in T (clean) per method",
               pass_rule="PASS iff the clean regret slope of MS-FRCGP is <= GP-UCB slope + 0.1 in every d and the "
                         "clean ratio MS-FRCGP/GP-UCB at T=512 has CI upper <= 1.5.  (Wave-0 prediction: FAIL.)"),
    "A8": dict(model="FREQ", objective="gp", d=[1, 2], K={1: 64, 2: 64}, T=[128], budgets=[0, 4], mags=[100.0],
               adversaries=["query_adaptive"], seeds={"screening": SCREEN20}, true_kinds=["matern12", "matern32"],
               policies=["MS-FRCGP", "MS-FRCGP{u}", "FC[0]", "FC{u}[0]", "FC[oracle]", "GP-UCB", "GP-UCB{u}", "A2[0]"],
               hypothesis="Under kernel misspecification (true Matern-1/2 or 3/2, model RBF) the robust methods "
                          "keep their ranking; theory coverage may fail.",
               primary_metric="cumulative regret and band coverage under misspecification",
               pass_rule="Descriptive boundary test: PASS iff results are complete for every cell; the ranking and "
                         "coverage are reported (no superiority claim)."),
}


def policy_spec(name):
    if name.endswith("[literal]"):
        return name[: -len("[literal]")], "literal"
    return name, "intersect"


def job(args):
    test, stage, seed, d, K, T, Tc, A_over_s, adv, true_kind = args
    cfg = CONFIGS[test]
    X, Km, f = problem(seed, d, K, objective=cfg["objective"], true_kind=true_kind)
    A = A_over_s * SIGMA if cfg["model"] != "ADD" else A_over_s
    rows = []
    for name in cfg["policies"]:
        base, su = policy_spec(name)
        kw = dict(Tc=Tc, A=A, set_update=su)
        if cfg["model"] == "ADD":
            kw = dict(C_add=float(Tc), set_update=su)
        pol = make_policy(base, Km, T, seed, **kw)
        row, lg = instrumented_run(pol, f, T, seed, adv, Tc, A, uc_coverage=(test == "A6" and base == "FC[0]"))
        row.update({"test": test, "stage": stage, "seed": seed, "d": d, "K": K, "T": T, "budget": Tc,
                    "A_over_sigma": A_over_s, "adversary": adv, "true_kind": true_kind or "same",
                    "policy_id": name, "oracle_budget": name in ORACLE, "f_range": float(f.max() - f.min())})
        if test in ("A1", "A2") and base in ("FC[0]", "A2[0]", "GP-UCB[d/3]"):
            row["arms_seq"] = "".join(chr(48 + int(a)) for a in lg.column("arm"))
            row["all_in_plateau"] = bool(np.all(np.abs(lg.column("y")) <= pol.th.L_fc)) if hasattr(pol, "th") else None
        if test == "A3":
            y, corr = lg.column("y"), lg.column("corrupted")
            dev = np.abs(y - np.median(y))
            Lp = np.quantile(dev, 0.95)
            flags = np.abs(y - y.mean()) > Lp          # App. I practical plateau (centre = mean of data)
            tp = int((flags & corr).sum()); fp = int((flags & ~corr).sum()); fn = int((~flags & corr).sum())
            row.update({"prac_Tc_hat": int(flags.sum()), "prac_fp": fp, "prac_fn": fn, "prac_tp": tp,
                        "prac_fpr": fp / max(int((~corr).sum()), 1), "prac_fnr": fn / max(int(corr.sum()), 1)})
        if test == "A4":
            pol2 = make_policy(base, Km, T, seed, Tc=Tc, A=A, set_update=su)
            row2, lg2 = instrumented_run(pol2, f, T, seed, adv, Tc, A)
            row["replay_identical"] = bool(np.array_equal(lg.column("arm"), lg2.column("arm"))
                                           and np.array_equal(lg.column("y"), lg2.column("y")))
        for k, v in list(row.items()):
            if isinstance(v, list):
                row[k] = json.dumps(v)
        rows.append(row)
    return rows


def jobs_for(test):
    cfg = CONFIGS[test]
    ds = cfg["d"] if isinstance(cfg["d"], list) else [cfg["d"]]
    out = []
    for stage, seeds in cfg["seeds"].items():
        for d in ds:
            Ks = [cfg["K"][d]] if isinstance(cfg["K"], dict) else cfg["K"]
            for K in Ks:
                for T in cfg["T"]:
                    for Tc in cfg["budgets"]:
                        for adv in cfg["adversaries"]:
                            for m in (cfg["mags"] if Tc > 0 else cfg["mags"][:1]):
                                for tk in cfg.get("true_kinds", [None]):
                                    for s in seeds:
                                        a = adv if Tc > 0 else "clean"
                                        if Tc == 0 and adv != cfg["adversaries"][0]:
                                            continue
                                        out.append((test, stage, s, d, K, T, Tc, m, a, tk))
    return out


def numerical_limit_test():
    """A5 companion: A/sigma in {1e8, 1e12, 1e15}; every value must stay finite and no policy failure."""
    rows = []
    for A_s in (1e8, 1e12, 1e15):
        for seed in SMOKE:
            X, Km, f = problem(seed, 1, 64)
            for name in ["MS-FRCGP", "FC[0]", "FC[oracle]", "FC[count]", "A2[0]", "A2[oracle]", "GP-UCB"]:
                pol = make_policy(name, Km, 128, seed, Tc=4, A=A_s * SIGMA)
                try:
                    row, lg = instrumented_run(pol, f, 128, seed, "query_adaptive", 4, A_s * SIGMA)
                    post = getattr(getattr(pol, "model", None), "post", None) or getattr(pol, "post", None)
                    finite = bool(np.all(np.isfinite(post.mu)) and np.all(np.isfinite(post.S))) if post is not None \
                        else bool(all(np.all(np.isfinite(m.post.mu)) for m in pol.models))
                    rows.append({"A_over_sigma": A_s, "seed": seed, "policy": name, "finite": finite,
                                 "failures": row["policy_failures"], "cum_regret": row["cum_regret"], "error": ""})
                except Exception as e:  # recorded, never hidden
                    rows.append({"A_over_sigma": A_s, "seed": seed, "policy": name, "finite": False,
                                 "failures": -1, "cum_regret": float("nan"), "error": repr(e)})
    return rows


def runtime_test():
    rows = []
    for T in (128, 256, 512, 1024):
        for seed in range(3):
            X, Km, f = problem(seed, 1, 128)
            for name in ["GP-UCB", "FC[0]", "FC[oracle]", "A2[0]", "MS-FRCGP", "MS-FRCGP{u}", "RGP-PE[oracle]"]:
                pol = make_policy(name, Km, T, seed, Tc=4, A=25.0)
                tracemalloc.start()
                t0 = time.perf_counter()
                row, lg = instrumented_run(pol, f, T, seed, "query_adaptive", 4, 25.0)
                wall = time.perf_counter() - t0
                peak = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
                rows.append({"T": T, "K": 128, "seed": seed, "policy": name, "wall_s": wall,
                             "ms_per_step": 1e3 * wall / T, "peak_python_mem_MB": peak / 2**20,
                             "failures": row["policy_failures"]})
    return rows


if __name__ == "__main__":
    test = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    from bo_research.experiment_runner.artifacts import TestDir
    td = TestDir(test)
    t0 = time.time()
    if test == "A9":
        cfg = {"test_id": "A9", "label": LABEL, "K": 128, "T": [128, 256, 512, 1024], "seeds": [0, 1, 2],
               "policies": ["GP-UCB", "FC[0]", "FC[oracle]", "A2[0]", "MS-FRCGP", "MS-FRCGP{u}", "RGP-PE[oracle]"],
               "hypothesis": "All branch-A methods run in O(K^2) per step (A2: O(K^3)) with no numerical failure.",
               "pass_rule": "PASS iff no failures and ms/step grows at most linearly in history size for every method",
               "sigma": SIGMA, "single_process": True}
        td.write_config(cfg)
        rows = runtime_test()
    else:
        cfg = dict(CONFIGS[test])
        cfg.update({"test_id": test, "label": LABEL, "sigma": SIGMA, "delta": 0.1, "kernel": "rbf",
                    "lengthscale_by_d": {1: 0.1, 2: 0.2, 4: 0.35}})
        td.write_config(json.loads(json.dumps(cfg)))
        jobs = jobs_for(test)
        with Pool(nproc) as pool:
            res = pool.map(job, jobs, chunksize=2)
        rows = [r for rr in res for r in rr]
        if test == "A5":
            lim = numerical_limit_test()
            to_csv(td.path("numerical_limit_test.csv"), lim)
    to_csv(td.path("raw_results.csv"), rows)
    td.write_manifest(0, notes=[LABEL, f"command: python experiments/a_experiments.py {test} {nproc}",
                                f"rows={len(rows)}", f"elapsed_s={time.time() - t0:.1f}"])
    print(json.dumps({"test": test, "rows": len(rows), "elapsed_s": round(time.time() - t0, 1)}))
