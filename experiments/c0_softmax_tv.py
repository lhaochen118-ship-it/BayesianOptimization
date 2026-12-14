"""C0 - Softmax TV unit test (1000 deterministic cases) + counterexample to the per-step form of Theorem C1.
Usage: python experiments/c0_softmax_tv.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.trajectory_stability.softmax_sensitivity import gibbs, softmax, tv, tv_bound  # noqa
from bo_research.experiment_runner.artifacts import TestDir  # noqa
sys.path.insert(0, os.path.dirname(__file__))
from a_common import to_csv  # noqa

CFG = {"test_id": "C0", "model": "CLEAN (deterministic)", "n_cases": 1000, "seed": 20261214,
       "hypothesis": "TV(softmax(eta a), softmax(eta a')) <= min(1, eta ||a-a'||_inf) (spec form) and the sharper "
                     "min(1, eta osc(a-a')/4); a common uniform mixture multiplies TV by (1-eps).",
       "primary_metric": "max over cases of TV / bound (must be <= 1)",
       "pass_rule": "PASS iff every one of the 1000 cases satisfies both bounds up to floating-point tolerance (1e-12 + eta*4*eps_mach*max|logit|) and the mixture identity "
                    "holds to 1e-12."}


def cases(rng):
    out = []
    for i in range(600):                                   # random
        n = int(rng.choice([2, 3, 8, 32, 128]))
        a = rng.normal(size=n) * rng.choice([0.1, 1.0, 10.0])
        d = rng.normal(size=n) * rng.choice([1e-4, 0.1, 1.0, 10.0])
        out.append(("random", a, a + d, float(rng.choice([0.1, 0.5, 1.0, 4.0, 50.0])), float(rng.choice([0, 0.05, 0.1]))))
    for i in range(200):                                   # adversarial: worst direction for TV
        n = int(rng.choice([2, 4, 16, 64]))
        a = rng.normal(size=n)
        eta = float(rng.choice([0.1, 0.5, 1.0, 4.0]))
        delta = float(rng.choice([1e-3, 0.1, 1.0, 5.0]))
        p = softmax(eta * a)
        order = np.argsort(p)
        u = np.full(n, -delta); u[order[n // 2:]] = delta   # push the heavier half up, lighter half down
        if i % 2:                                           # two-point extreme: equal halves of mass
            a = np.zeros(n); u = np.where(np.arange(n) < n // 2, delta, -delta)
        out.append(("adversarial", a, a + u, eta, 0.0))
    for i in range(200):                                   # edge cases
        n = int(rng.choice([2, 5, 100]))
        k = i % 5
        a = rng.normal(size=n)
        if k == 0:
            b = a.copy()                                    # no perturbation
        elif k == 1:
            b = a + 1e6 * rng.choice([-1, 1], size=n)       # huge magnitude
        elif k == 2:
            a = np.zeros(n); b = a + 7.0                    # constant shift: TV must be 0
        elif k == 3:
            a = np.zeros(n); b = a.copy(); b[0] = 1e-9      # tiny single-coordinate change
        else:
            b = a + rng.normal(size=n)                      # with large eta (saturation)
        out.append(("edge", a, b, float(rng.choice([0.1, 1.0, 1e3])), float(rng.choice([0, 0.1]))))
    return out


def markov_counterexample(T=10, eta=20.0, M=1.0, sigma=0.0, n_mc=0, seed=0):
    """Two arms, acquisition a_t(x) = y_{t-1} 1{x = x_{t-1}} for t >= 2 (depends on the LAST observation only), x_1 = 1.
    f(1) = M, f(0) = M/2.  Corruption only at s = 1: c_1 = -2M.  g(x) = 1{x = 1} (G = 1).
    Premise of Theorem C1 holds with L_{2,1} rho = 2M and L_{t,1} = 0 for t >= 3 (a_t does not depend on y_1 when the
    other observations are held fixed).  Spec RHS = G * min(1, eta*2M) = 1.  Exact LHS by forward recursion."""
    f = np.array([M / 2, M])

    def law(corrupt):
        # state distribution over (x_{t}, y_t) is determined by x_t when sigma = 0
        px = np.zeros((T + 1, 2)); px[1] = [0.0, 1.0]
        for t in range(2, T + 1):
            for xprev in (0, 1):
                y = f[xprev] + (-2 * M if (corrupt and t - 1 == 1) else 0.0)
                a = np.zeros(2); a[xprev] = y
                px[t] += px[t - 1, xprev] * gibbs(a, eta)
        return px[1:, 1]
    Pc, Pk = law(False), law(True)
    lhs = abs(Pc.sum() - Pk.sum())
    rhs_spec = 1.0 * min(1.0, eta * 2 * M)
    # corrected (coupling) bound: G * sum_t P(tau <= t) <= G * sum_t sum_{u<=t} q_u, q_2 = min(1, eta*2M/2) (sharp), q_u = 0 else
    q = np.zeros(T + 1); q[2] = min(1.0, eta * 2 * M / 2)
    rhs_corrected = float(sum(min(1.0, q[: t + 1].sum()) for t in range(1, T + 1)))
    return {"T": T, "eta": eta, "lhs": float(lhs), "rhs_spec_per_step": rhs_spec, "rhs_coupling": rhs_corrected,
            "spec_bound_violated": bool(lhs > rhs_spec + 1e-12), "coupling_bound_holds": bool(lhs <= rhs_corrected + 1e-12),
            "P_clean_x1": Pc.tolist(), "P_corrupt_x1": Pk.tolist()}


if __name__ == "__main__":
    td = TestDir("C0"); td.write_config(CFG)
    rng = np.random.default_rng(CFG["seed"])
    rows, worst_spec, worst_sharp, mix_err = [], 0.0, 0.0, 0.0
    for kind, a, b, eta, eps in cases(rng):
        p, q = gibbs(a, eta, eps), gibbs(b, eta, eps)
        t = float(tv(p, q))
        t0 = float(tv(softmax(eta * a), softmax(eta * b)))
        bs, bsh = float(tv_bound(a, b, eta, eps)), float(tv_bound(a, b, eta, eps, sharp=True))
        mix_err = max(mix_err, abs(t - (1 - eps) * t0))
        rs = t / bs if bs > 0 else (0.0 if t == 0 else np.inf)
        rsh = t / bsh if bsh > 0 else (0.0 if t == 0 else np.inf)
        worst_spec, worst_sharp = max(worst_spec, rs), max(worst_sharp, rsh)
        # floating-point tolerance: the stored logits b are rounded at ulp(max|b|), so u = b - a is known only to
        # ~eps_mach*max|b|; the bound is checked up to eta * 4 * eps_mach * max|logit| + 1e-12.
        tol = 1e-12 + eta * 4 * np.finfo(float).eps * max(np.abs(a).max(), np.abs(b).max())
        rows.append({"kind": kind, "n": len(a), "eta": eta, "eps": eps, "tv": t, "bound_spec": bs, "bound_sharp": bsh,
                     "ratio_spec": rs, "ratio_sharp": rsh, "fp_tol": tol, "ok_spec": t <= bs + tol, "ok_sharp": t <= bsh + tol})
    to_csv(td.path("raw_results.csv"), rows)
    cex = [markov_counterexample(T=T, eta=eta) for T in (3, 10, 50) for eta in (1.0, 20.0)]
    ok_all = all(r["ok_spec"] and r["ok_sharp"] for r in rows) and mix_err < 1e-12
    agg = {"n_cases": len(rows), "all_ok_spec": all(r["ok_spec"] for r in rows),
           "all_ok_sharp": all(r["ok_sharp"] for r in rows), "max_ratio_spec": worst_spec,
           "max_ratio_sharp": worst_sharp, "max_mixture_identity_error": mix_err,
           "by_kind_max_ratio_sharp": {k: max(r["ratio_sharp"] for r in rows if r["kind"] == k) for k in ("random", "adversarial", "edge")},
           "theorem_C1_per_step_form_counterexample": cex}
    td.write_json("aggregate_results.json", agg)
    td.write_manifest(CFG["seed"], notes=["command: python experiments/c0_softmax_tv.py"])
    st = td.write_status("PASS" if ok_all else "FAIL", CFG["hypothesis"], 1, len(rows), 0,
                         ["Deterministic unit test; says nothing about policy regret.",
                          "The spec's per-step trajectory bound (C.6) is violated by the Markov counterexample: see "
                          "aggregate_results.json; the coupling (cumulative) form holds."],
                         ["C1", "C2"], model="CLEAN", primary_metric=CFG["primary_metric"], pass_rule=CFG["pass_rule"])
    print(json.dumps({k: v for k, v in agg.items() if k != "theorem_C1_per_step_form_counterexample"}, indent=1))
    print(json.dumps([{k: r[k] for k in ("T", "eta", "lhs", "rhs_spec_per_step", "rhs_coupling", "spec_bound_violated", "coupling_bound_holds")} for r in cex], indent=0))
