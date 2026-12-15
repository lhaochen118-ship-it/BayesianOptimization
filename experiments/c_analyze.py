"""Analysis of branch C tests C0-C7.  Pass rules: C0, C3, C4-C7 frozen in their configs before the runs.
C1/C2: their configs did NOT record a pass rule; the rule used here is derived from the spec C.7 purpose and was
fixed after the raw data existed but before this analysis was written (disclosed in the reports).
Usage: python experiments/c_analyze.py [C0 ...]"""
from __future__ import annotations

import glob, json, os, sys

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from report_util import dot_ci, finalize, lines, md_table  # noqa: E402
from bo_research.experiment_runner.stats import boot_ci_mean, holm, paired_summary  # noqa: E402

R = os.path.join(os.path.dirname(__file__), "..", "results")
LIM = ["Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form "
       "vacuous for constant eta), so nothing here supports a paper claim.",
       "Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only."]


def cfg(t):
    with open(os.path.join(R, t, "config.yaml")) as fh:
        return yaml.safe_load(fh)


def rd(t):
    d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    if "stage" in d and (d.stage != "smoke").any():
        d = d[d.stage != "smoke"]
    return d


def ci(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return [float("nan")] * 2 if not len(v) else boot_ci_mean(v)


# ---------------------------------------------------------------------------------------------------------- C0
def c0():
    t = "C0"; c = cfg(t); agg = json.load(open(os.path.join(R, t, "aggregate_results.json")))
    d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    st = "PASS" if agg["all_ok_spec"] and agg["all_ok_sharp"] and agg["max_mixture_identity_error"] <= 1e-12 else "FAIL"
    cex = agg["theorem_C1_per_step_form_counterexample"]
    body = "\n".join([
        f"All {agg['n_cases']} cases satisfy the spec bound min(1, eta||Da||_inf) and the sharp bound min(1, eta osc(Da)/4); "
        f"max TV/bound (spec form) = {agg['max_ratio_spec']:.4g}; mixture identity error {agg['max_mixture_identity_error']:.2g}.",
        "max TV/bound for the sharp form is reported as inf only because of edge cases where the bound is exactly 0 "
        "(constant shift / rounding-level perturbations) and TV is at the 1e-12 rounding level; all within tolerance.", "",
        "**Disclosed harness change.** The first C0 run FAILED one edge case (+-1e6 same-sign shift: rounding made the "
        "computed oscillation 0 while TV = 5.8e-12).  The floating-point tolerance was then changed from 1e-12 to "
        "1e-12 + eta*4*eps_mach*max|logit| and the test re-run.  The mathematical claim was not changed.", "",
        "## Counterexample to the spec's per-step Theorem C1 (C.6)", "",
        md_table(cex, ["T", "eta", "lhs", "rhs_spec_per_step", "rhs_coupling", "spec_bound_violated", "coupling_bound_holds"]), "",
        "Proof and corrected (coupling) form: reports/C_wave0/C_WAVE0_REPORT.md section 3."])
    finalize(t, st, c["hypothesis"], c["model"], 1, len(d), 0, c["primary_metric"], c["pass_rule"],
             ["Deterministic unit test; says nothing about policy regret.",
              "The spec's per-step trajectory bound (C.6) is violated by the Markov counterexample; the coupling form holds."],
             ["C1", "C2"], agg, report_body=body, label="Wave-0 unit test (deterministic)",
             interpretation="Lemma C0 holds with a factor-2 margin over the spec's constant; Theorem C1 as stated is false.")
    return t, st


# ---------------------------------------------------------------------------------------------------------- C1/C2
def c12(t):
    c = cfg(t); d = rd(t); d["surrogate"] = d.surrogate.str.lower()
    ok = {"dA_le_Lambda_all": bool(d.dA_le_Lambda.astype(bool).all()), "ok_spec_all": bool(d.ok_spec.astype(bool).all()),
          "ok_magfree_all": bool(d.ok_magfree.astype(bool).all())}
    g = d.groupby(["surrogate", "A_over_sigma", "K", "eta", "dt"]).agg(dA=("dA_inf", "mean"), tv=("tv", "mean"),
                                                                         Lam=("Lambda_bound", "median"), n=("tv", "size")).reset_index()
    if t == "C2":
        r = d[d.surrogate == "rcgp"]
        a = r[r.A_over_sigma == 1e4].dA_inf.values; b = r[r.A_over_sigma == 100.0].dA_inf.values
        sat = float(np.mean(a) / np.mean(b))
        gp = d[d.surrogate == "gp"].groupby("A_over_sigma").dA_inf.mean()
        gp_lin = float(gp.loc[1e4] / gp.loc[100.0])
        ok.update({"rcgp_saturates_ratio_1e4_vs_1e2_le_1.1": sat <= 1.1, "gp_grows_ratio_ge_50": gp_lin >= 50})
        extra = f"RCGP mean ||Da|| ratio A=1e4 vs 1e2: {sat:.3f}; GP ratio: {gp_lin:.1f}."
        ser = {}
        for sur in ("gp", "rcgp"):
            h = d[(d.surrogate == sur) & (d.eta == 1.0) & (d.dt == 0)].groupby("A_over_sigma").tv
            xs = sorted(h.groups); vs = [h.get_group(x).values for x in xs]
            ser[sur.upper()] = (xs, [v.mean() for v in vs], [ci(v)[0] for v in vs], [ci(v)[1] for v in vs])
        lines(os.path.join(R, t, "figures", "tv_vs_magnitude.png"), [("eta = 1, dt = 0, K = 64", ser)], "A / sigma",
              "TV(pi_clean, pi_corrupt)", "C2: one corrupted observation, policy sensitivity", logx=True)
    else:
        extra = ""
        ser = {}
        for sur in ("gp", "rcgp"):
            h = d[(d.surrogate == sur) & (d.eta == 1.0) & (d.K == 64)].groupby("dt").tv
            xs = sorted(h.groups); vs = [h.get_group(x).values for x in xs]
            ser[sur.upper()] = (xs, [v.mean() for v in vs], [ci(v)[0] for v in vs], [ci(v)[1] for v in vs])
        lines(os.path.join(R, t, "figures", "tv_vs_dt.png"), [("eta = 1, K = 64, A = 100 sigma", ser)],
              "rounds after the corruption (dt)", "TV", "C1: does the influence decay?")
    st = "PASS" if all(ok.values()) else "FAIL"
    rule = ("(post hoc, derived from spec C.7) PASS iff in every case |Da| <= Lambda (magnitude-free FC-RCGP bound), "
            "TV <= min(1, eta||Da||) and TV <= magnitude-free bound" +
            ("; and RCGP influence saturates in A/sigma (mean ||Da|| at 1e4 <= 1.1 x at 1e2) while GP grows (>= 50x)."
             if t == "C2" else "."))
    rows = g[(g.eta == 1.0)].to_dict("records")
    body = "\n".join(["**Pass-rule disclosure.** The config of this test did not record a pass rule before the run; the "
                      "rule below was fixed after the raw data existed, before this analysis, from the spec C.7 purpose.", "",
                      md_table([{"component": k, "ok": v} for k, v in ok.items()], ["component", "ok"]), "", extra, "",
                      "## Means at eta = 1 (all K, dt, magnitudes)", "", md_table(rows, list(rows[0]))])
    interp = ("A single corrupted observation moves the GP-UCB acquisition linearly in A (mean ||Da|| 0.08 -> 799 from "
              "A/sigma = 1 to 1e4) but FC-RCGP's by at most a magnitude-free Lambda (0.73-0.75 for A/sigma >= 100); TV "
              "at eta = 1 is 0.97 (GP) vs 0.09 (RCGP) at 1e4.  The influence does NOT decay in dt (C1), which is what "
              "makes the cumulative coupling bound vacuous.")
    finalize(t, st, c.get("hypothesis", "A single corrupted observation has a magnitude-free effect on the FC-RCGP "
             "acquisition and Gibbs policy (bounded by the derived Lambda), but not on the GP one."), c["model"],
             len(set(d.seed)), len(d), 0, "||Da||_inf, TV(pi, pi'), Lambda", rule, LIM, ["C3-C7"],
             {"conditions": ok, "means": g.to_dict("records")}, report_body=body, interpretation=interp)
    return t, st


# ---------------------------------------------------------------------------------------------------------- C3
def merge_shards(t):
    parts = sorted(glob.glob(os.path.join(R, f"{t}_p*", "raw_results.csv")) + glob.glob(os.path.join(R, f"{t}_s*", "raw_results.csv")))
    if not parts:
        return False
    d = pd.concat([pd.read_csv(p) for p in parts], ignore_index=True)
    os.makedirs(os.path.join(R, t, "figures"), exist_ok=True)
    d.to_csv(os.path.join(R, t, "raw_results.csv"), index=False)
    c0 = yaml.safe_load(open(os.path.join(os.path.dirname(parts[0]), "config.yaml")))
    c0["test_id"] = t; c0["merged_from"] = [os.path.relpath(p, R) for p in parts]
    # shard configs record the shard's own argv grid; the merged config reports the grid actually present
    for key, col in (("T", "T"), ("dims", "d")):
        if col in d.columns:
            c0[key] = sorted(int(v) for v in d[col].unique())
    yaml.safe_dump(c0, open(os.path.join(R, t, "config.yaml"), "w"), sort_keys=False)
    return True


def decomposition_rows(d, keys):
    rows = []
    for k, g in d[d.used > 0].groupby(keys):
        k = k if isinstance(k, tuple) else (k,)
        sN, dN = g.shift_N / g.used, g.direct_N / g.used
        rows.append({**dict(zip(keys, k)), "n": len(g), "shift_N/used": float(sN.mean()), "ci_shift": ci(sN),
                     "direct_N/used": float(dN.mean()), "total_N/used": float((sN + dN).mean()),
                     "shift_I/used": float((g.shift_I / g.used).mean()), "ci_shiftI": ci(g.shift_I / g.used),
                     "direct_I/used": float((g.direct_I / g.used).mean())})
    return rows


MODE_SHORT = {"query_adaptive": "query-adaptive", "query_value_adaptive": "value-adaptive"}


def c3():
    t = "C3"
    if not merge_shards(t) and not os.path.exists(os.path.join(R, t, "raw_results.csv")):
        return t, "MISSING"
    c = cfg(t); d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    rnd = d[d.policy == "random"]; gp = d[d.policy == "gp_ucb"]
    i_ok = bool((rnd.shift_N == 0).all() and (np.abs(rnd.shift_I) < 1e-9).all())
    ii_ok = bool((d.direct_N == (d.N_cf - d.N_obs)).all() and (d.direct_N <= d.used).all())
    ii_strict = bool((d.direct_N == d.used).all())
    rows = decomposition_rows(d, ["policy", "d", "beta", "T", "mode"])
    iii = {}
    for mode, g in gp[(gp.d == 2) & (gp.used > 0)].groupby("mode"):
        v = (g.shift_N / g.used).values; iii[mode] = {"mean": float(v.mean()), "ci": ci(v)}
    iii_ok = all((v["ci"][0] > 0) or (v["ci"][1] < 0) for v in iii.values()) and len(iii) == 2
    conds = {"i_random_shift_zero_every_run": i_ok, "ii_direct_N_equals_used_every_run": ii_strict,
             "iii_gpucb_d2_shift_ci_excludes_0_both_modes": iii_ok}
    st = "PASS" if all(conds.values()) else "FAIL"
    panels = []
    for dim in (1, 2):
        items = []
        for r in rows:
            if r["d"] == dim and r["policy"] == "gp_ucb":
                g = gp[(gp.d == dim) & (gp.beta == r["beta"]) & (gp['T'] == r["T"]) & (gp["mode"] == r["mode"]) & (gp.used > 0)]
                items.append((f"β={r['beta']}  T={r['T']}  {MODE_SHORT.get(r['mode'], r['mode'])}", (g.shift_N / g.used).values))
        panels.append((f"GP-UCB, d = {dim}", items))
    dot_ci(os.path.join(R, t, "figures", "shift_per_corruption.png"), panels, "trajectory-shift term shift_N / used",
           "C3: paired counterfactual decomposition (REP)")
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]),
                      "", f"(ii) direct_N == N_cf - N_obs in every run: {ii_ok} (identity); direct_N == used (every corrupted round "
                      f"is in-support by construction): {ii_strict}.", "",
                      "GP-UCB d = 2, shift_N/used per mode: " + json.dumps(iii), "",
                      "## Decomposition per corruption (paired, explicit CRN)", "", md_table(rows, list(rows[0])), "",
                      "M2 re-analysis for comparison (same-session pairing): GP-UCB d=2 total 2.62 (query) / 4.54 (value) per "
                      "corruption, i.e. shift 1.62 / 3.54, direct 1.0; random: shift 0."])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), 0, c["primary_metric"], c["pass_rule"],
             LIM + ["d = 4 excluded (spec: rare-hit resolution problems)."], ["C4-C7"],
             {"conditions": conds, "gpucb_d2": iii, "rows": rows}, report_body=body, interpretation=NOTE_C.get(t, ""))
    return t, st


# ---------------------------------------------------------------------------------------------------------- C4
GIBBS_RCGP = ["Gibbs-RCGP(0.1)", "Gibbs-RCGP(0.5)", "Gibbs-RCGP(1)", "Gibbs-RCGP(8)", "Gibbs-RCGP(32)",
              "Gibbs-RCGP{u}(8)", "Gibbs-RCGP{u}(32)"]
ROBUST = ["FC[0]", "FC{u}[0]", "RGP-PE[oracle]"]


def pr(g, a, b, metric="cum_regret"):
    A = g[g.policy_key == a][["seed", metric]]; B = g[g.policy_key == b][["seed", metric]]
    m = A.merge(B, on="seed")
    return paired_summary(m[metric + "_x"].values, m[metric + "_y"].values) if len(m) else {"n": 0}


def c4():
    t = "C4"; c = cfg(t); d = rd(t)
    d.loc[d.policy_key == "RGP-PE[oracle]", ["Bhat", "sum_q", "max_q"]] = np.nan   # q undefined (runs before the fix wrote 0 when unused)
    rep = d[(d.objective == "bump") & (d.adversary == "rep_in_support") & (d.used > 0)]
    shift = {}
    for p, g in rep.groupby("policy_key"):
        v = (g.shift_I / g.used).values; shift[p] = {"mean": float(v.mean()), "ci": ci(v), "n": len(v),
                                                     "shiftN_per_used": float((g.shift_N / g.used).mean())}
    i_ok = shift.get("GP-UCB[d/3]", {"ci": [0, 0]})["ci"][0] > 0 and \
        sum(1 for p, v in shift.items() if p != "GP-UCB[d/3]" and v["ci"][0] > 0) >= 1
    cells = d[d.adversary != "clean"].groupby(["objective", "adversary", "C"])
    tests, ratios = {}, []
    for key, g in cells:
        means = {b: g[g.policy_key == b].cum_regret.mean() for b in ROBUST}
        best = min(means, key=means.get)
        for v in GIBBS_RCGP:
            s = pr(g, v, best)
            tests[(v,) + key] = s.get("wilcoxon_p", np.nan)
            ratios.append({"variant": v, "objective": key[0], "adversary": key[1], "C": key[2], "best_robust": best,
                           "ratio": s.get("ratio_of_means"), "ci": s.get("ratio_ci"), "p": s.get("wilcoxon_p")})
    hp = holm({str(k): p for k, p in tests.items()})
    for r in ratios:
        r["p_holm"] = hp.get(str((r["variant"], r["objective"], r["adversary"], r["C"])), np.nan)
    qual = []
    for v in GIBBS_RCGP:
        rv = [r for r in ratios if r["variant"] == v]
        good = [r for r in rv if r["ci"][1] < 1 and r["p_holm"] < 0.05]
        bad = [r for r in rv if r["ci"][0] > 1]
        if good and not bad:
            qual.append(v)
    clean_ok = {}
    for v in qual:
        oks = []
        for obj, g in d[d.adversary == "clean"].groupby("objective"):
            s = pr(g, v, "GP-UCB{u}"); oks.append(s["ratio_ci"][1] <= 1.25)
        clean_ok[v] = all(oks)
    ii_ok = len(qual) > 0; iii_ok = any(clean_ok.values())
    cov = []
    for key, g in d[(d.adversary != "clean") & d.Bhat.notna()].groupby(["objective", "adversary", "C", "policy_key"]):
        cov.append({"cell": "|".join(map(str, key)), "mean_dR": float(g.dR.mean()), "mean_abs_dR": float(g.dR.abs().mean()),
                    "mean_Bhat": float(g.Bhat.mean()), "Bhat_over_GT": float((g.Bhat / (g.G * g['T'])).mean()),
                    "covered": bool(g.dR.mean() <= g.Bhat.mean())})
    iv_ok = all(r["covered"] for r in cov)
    conds = {"i_shift_I_ci_gt0_gpucb_and_another": bool(i_ok), "ii_gibbs_beats_best_robust_somewhere_never_worse": ii_ok,
             "iii_clean_ratio_vs_GP-UCB{u}_le_1.25": iii_ok, "iv_coupling_proxy_covers_mean_dR": iv_ok}
    vs_fc0 = []
    for key, g in cells:
        for v in GIBBS_RCGP:
            s = pr(g, v, "FC[0]"); vs_fc0.append({"variant": v, "cell": "|".join(map(str, key)), "ratio": s["ratio_of_means"], "ci": s["ratio_ci"]})
    all_worse = all(r["ci"][0] > 1 for r in vs_fc0)   # frozen FAIL clause: strictly worse than FC[0] in every cell
    no_shift = all(v["ci"][0] <= 0 <= v["ci"][1] for v in shift.values())
    st = "PASS" if all(conds.values()) else ("FAIL" if (all_worse or no_shift) else "INCONCLUSIVE")
    # regret table
    reg = []
    for key, g in d.groupby(["objective", "adversary", "C"]):
        for p, gp in g.groupby("policy_key", sort=False):
            reg.append({"objective": key[0], "adversary": key[1], "C": key[2], "policy": p, "mean": float(gp.cum_regret.mean()),
                        "ci": ci(gp.cum_regret), "sum_q": float(gp.sum_q.mean()) if "sum_q" in gp and gp.sum_q.notna().any() else np.nan})
    panels = []
    for (obj, adv), g in d[(d.C.isin([0, 4]))].groupby(["objective", "adversary"]):
        if adv == "clean":
            continue
        cl = d[(d.objective == obj) & (d.adversary == "clean")]
        items = [(p + " | clean", cl[cl.policy_key == p].cum_regret.values) for p in ["GP-UCB{u}", "FC{u}[0]", "Gibbs-RCGP(32)", "Gibbs-RCGP{u}(32)"]]
        items += [(p + " | C=4", g[g.policy_key == p].cum_regret.values) for p in ["GP-UCB{u}", "GP-TS", "FC{u}[0]", "RGP-PE[oracle]", "Gibbs-RCGP(1)", "Gibbs-RCGP(32)", "Gibbs-RCGP{u}(32)"]]
        panels.append((f"{obj}, {adv}", items))
    dot_ci(os.path.join(R, t, "figures", "cum_regret.png"), panels, "cumulative regret (mean, 95% CI)", "C4: policy comparison")
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "(i) is evaluated per corruption (shift_I/used pooled over C in {1,2,4,8}) on the bump objective under REP.", "",
                      "## Trajectory-shift term under REP (bump)", "",
                      md_table([{"policy": k, **v} for k, v in shift.items()], ["policy", "n", "mean", "ci", "shiftN_per_used"]), "",
                      "## Gibbs-RCGP variants vs best robust baseline per cell (Holm over all variant x cell tests)", "",
                      md_table(ratios, ["variant", "objective", "adversary", "C", "best_robust", "ratio", "ci", "p_holm"]), "",
                      f"Qualifying variants for (ii): {qual}; clean check (iii): {clean_ok}", "",
                      f"FAIL clause (every Gibbs-RCGP variant strictly worse than FC[0], ratio CI lower > 1, in every corrupted "
                      f"cell): {all_worse}; cells where some variant is NOT strictly worse than FC[0]: "
                      f"{sorted(set(r['cell'] for r in vs_fc0 if r['ci'][0] <= 1))}", "",
                      "## Coupling proxy coverage (path-wise B_hat = G sum_t min(1, sum_{u<=t} q_u))", "",
                      md_table(cov, ["cell", "mean_dR", "mean_abs_dR", "mean_Bhat", "Bhat_over_GT", "covered"]), "",
                      "## Regret table", "", md_table(reg, ["objective", "adversary", "C", "policy", "mean", "ci", "sum_q"])])
    finalize(t, st, c["hypothesis"], "REP (bump: rep_in_support; gp: rep_value) and FREQ query-adaptive (A = 100 sigma)",
             len(set(d.seed)), len(d), 0, "paired cumulative regret; shift_I/used; coupling proxy", c["pass_rule"], LIM +
             ["RGP-PE draws are data-dependent: its clean/corrupted pairing is not exact CRN (crn_exact=False).",
              "GP-TS one-step TV is an MC estimate (512 common-normal samples)."], ["C5", "C6", "C7"],
             {"conditions": conds, "shift": shift, "gibbs_vs_robust": ratios, "qualifying": qual, "clean_ok": clean_ok,
              "coupling_coverage": cov, "regret": reg, "gibbs_vs_FC0": vs_fc0}, report_body=body, interpretation=NOTE_C.get(t, ""))
    return t, st


def _slope(T, Y, nb=4000):
    lt = np.log(T); f = lambda M: np.polyfit(lt, np.log(np.maximum(M.mean(0), 1e-12)), 1)[0]
    rng = np.random.default_rng(0)
    bs = [f(Y[rng.integers(0, len(Y), len(Y))]) for _ in range(nb)]
    return float(f(Y)), [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]


def c5():
    t = "C5"; c = cfg(t); d = rd(t)
    cor = d[d.adversary != "clean"].assign(absdR=lambda x: x.dR.abs())
    sl = {}
    for (dim, p), g in cor.groupby(["d", "policy_key"]):
        piv = g.pivot_table(index="seed", columns="T", values="absdR").dropna()
        sl[(int(dim), p)] = _slope(np.array(piv.columns, float), piv.values)
    ok_d = []
    for dim in sorted(set(cor.d)):
        g_ci = sl[(dim, "GP-UCB[d/3]")][1]
        ok_d.append(any(sl[(dim, v)][1][1] < g_ci[0] for v in ("Gibbs-RCGP(8)", "Gibbs-RCGP(32)")))
    worse = all(all(sl[(dim, v)][1][0] > sl[(dim, "GP-UCB[d/3]")][1][1] for v in ("Gibbs-RCGP(8)", "Gibbs-RCGP(32)"))
                for dim in sorted(set(cor.d)))
    conds = {"slopes_estimated": True, "gibbs_slope_below_gpucb_in_some_d": any(ok_d)}
    st = "PASS" if all(conds.values()) else ("FAIL" if worse else "INCONCLUSIVE")
    panels = []
    for dim in sorted(set(cor.d)):
        ser = {}
        for p in ["GP-UCB[d/3]", "GP-UCB{u}", "GP-TS", "FC[0]", "Gibbs-RCGP(8)", "Gibbs-RCGP(32)", "Gibbs-GP(32)"]:
            g = cor[(cor.d == dim) & (cor.policy_key == p)]
            Ts = sorted(set(g['T'])); vs = [g[g['T'] == x].absdR.values for x in Ts]
            ser[p] = (Ts, [v.mean() for v in vs], [ci(v)[0] for v in vs], [ci(v)[1] for v in vs])
        panels.append((f"d = {dim}, REP, C = 4", ser))
    lines(os.path.join(R, t, "figures", "abs_dR_vs_T.png"), panels, "T", "|R_corr - R_clean|", "C5: horizon scaling", logx=True)
    rows = [{"d": k[0], "policy": k[1], "slope": v[0], "ci": v[1]} for k, v in sl.items()]
    means = cor.groupby(["d", "T", "policy_key"]).agg(dR=("dR", "mean"), absdR=("absdR", "mean"),
                                                       shiftN=("shift_N", "mean"), clean=("clean_cum_regret", "mean")).reset_index()
    body = "\n".join(["**Deviation disclosed.** The frozen rule names 'mean dR'; dR can be negative (corruption can help), so "
                      "the slope is computed on mean |dR| (absolute sensitivity).  Signed means are reported too.", "",
                      md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "## log-log slopes of mean |dR| in T", "", md_table(rows, ["d", "policy", "slope", "ci"]), "",
                      "## Means", "", md_table(means.to_dict("records"), list(means.columns))])
    finalize(t, st, c["hypothesis"], "REP (rep_in_support), C = 4", len(set(d.seed)), len(d), 0, "slope of |dR| vs T",
             c["pass_rule"], LIM, ["C6", "C7"], {"conditions": conds, "slopes": rows, "means": means.to_dict("records")},
             report_body=body, interpretation=NOTE_C.get(t, ""))
    return t, st


def c6():
    t = "C6"; c = cfg(t); d = rd(t)
    d["base"] = d.policy_key
    tests, rows = {}, []
    for (obj, K, p), g in d.groupby(["objective", "K", "base"]):
        for e in (0.05, 0.1):
            a = g[g.eps == e]; b = g[g.eps == 0.0]
            cor = a[a.adversary != "clean"].merge(b[b.adversary != "clean"], on="seed")
            cl = a[a.adversary == "clean"].merge(b[b.adversary == "clean"], on="seed")
            sc = paired_summary(cor.cum_regret_x, cor.cum_regret_y); sl = paired_summary(cl.cum_regret_x, cl.cum_regret_y)
            key = f"{obj}|K={K}|{p}|eps={e}"
            tests[key] = sc["wilcoxon_p"]
            rows.append({"cell": key, "corr_diff": sc["mean_diff"], "corr_diff_ci": sc["diff_ci"], "clean_ratio": sl["ratio_of_means"],
                         "clean_ratio_ci": sl["ratio_ci"], "p": sc["wilcoxon_p"]})
    hp = holm(tests)
    for r in rows:
        r["p_holm"] = hp.get(r["cell"], np.nan)
    good = [r for r in rows if "RCGP" in r["cell"] and r["corr_diff_ci"][1] < 0 and r["p_holm"] < 0.05 and r["clean_ratio_ci"][1] <= 1.10]
    allbad = all(r["corr_diff_ci"][0] > 0 and r["clean_ratio_ci"][0] > 1 for r in rows if "RCGP" in r["cell"])
    conds = {"some_eps_reduces_corrupted_regret_with_clean_cost_le_10pct": len(good) > 0}
    st = "PASS" if good else ("FAIL" if allbad else "INCONCLUSIVE")
    body = "\n".join([md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "corr_diff = corrupted cumulative regret (eps) - (eps = 0), paired; Holm over all cells.", "",
                      md_table(rows, ["cell", "corr_diff", "corr_diff_ci", "clean_ratio", "clean_ratio_ci", "p_holm"])])
    panels = []
    for (obj, adv), g in d[d.K == 64].groupby(["objective", "adversary"]):
        panels.append((f"{obj}, K=64, {adv}", [(f"{p} eps={e:g}", g[(g.base == p) & (g.eps == e)].cum_regret.values)
                                               for p in ("Gibbs-RCGP(8)", "Gibbs-RCGP(32)", "Gibbs-RCGP{u}(32)") for e in (0.0, 0.05, 0.1)]))
    dot_ci(os.path.join(R, t, "figures", "cum_regret_vs_eps.png"), panels, "cumulative regret (mean, 95% CI)", "C6: exploration floor")
    finalize(t, st, c["hypothesis"], "REP, C = 4", len(set(d.seed)), len(d), 0, "paired corrupted/clean regret vs eps",
             c["pass_rule"], LIM, ["C7"], {"conditions": conds, "rows": rows}, report_body=body,
             interpretation=NOTE_C.get(t, ""))
    return t, st


def c7():
    t = "C7"
    merge_shards(t)
    if not os.path.exists(os.path.join(R, t, "raw_results.csv")) or not os.path.exists(os.path.join(R, "C3", "raw_results.csv")):
        return t, "MISSING"
    c = cfg(t); d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    g3 = pd.read_csv(os.path.join(R, "C3", "raw_results.csv"))
    g3 = g3[(g3.policy == "gp_ucb") & g3['T'].isin(set(d['T']))]
    k = ["d", "beta", "T", "seed", "mode", "C"]
    gc = pd.read_csv(os.path.join(R, t, "gpucb_clean.csv"))
    chk = gc.merge(g3[g3.C == 1].drop_duplicates(["d", "beta", "T", "seed"])[["d", "beta", "T", "seed", "I_clean", "N_clean"]],
                   on=["d", "beta", "T", "seed"])
    stream_ok = bool(np.allclose(chk.I_clean_recomputed, chk.I_clean, rtol=0, atol=1e-9) and (chk.N_clean_recomputed == chk.N_clean).all())
    res, conds_d2 = [], []
    for v in sorted(set(d.policy)):
        m = d[d.policy == v].merge(g3, on=k, suffixes=("", "_g"))
        cl = d[(d.policy == v) & (d.C == 1) & (d["mode"] == "query_adaptive")].merge(gc, on=["d", "beta", "T", "seed"], suffixes=("", "_g"))
        for (dim, mode), g in m[(m.used > 0) & (m.used_g > 0)].groupby(["d", "mode"]):
            a = (g.shift_N / g.used).values; b = (g.shift_N_g / g.used_g).values
            s = paired_summary(a, b)
            c2 = cl[cl.d == dim]
            cr = paired_summary(c2.cum_regret_clean.values, c2.cum_regret_clean_g.values)
            res.append({"policy": v, "d": dim, "mode": mode, "n": s["n"], "shift_per_used": float(a.mean()), "gpucb_shift_per_used": float(b.mean()),
                        "diff": s["mean_diff"], "diff_ci": s["diff_ci"], "clean_ratio_vs_gpucb": cr.get("ratio_of_means"),
                        "clean_ratio_ci": cr.get("ratio_ci")})
    panels = []
    for dim in (1, 2):
        for mode in ("query_adaptive", "query_value_adaptive"):
            items = [("gp_ucb (C3)", (lambda g: (g.shift_N / g.used).values)(g3[(g3.d == dim) & (g3["mode"] == mode) & (g3.used > 0)]))]
            items += [(v, (lambda g: (g.shift_N / g.used).values)(d[(d.policy == v) & (d.d == dim) & (d["mode"] == mode) & (d.used > 0)]))
                      for v in ("rcgp_ucb", "gibbs_rcgp8", "gibbs_rcgp32")]
            panels.append((f"d = {dim}, {mode}", items))
    dot_ci(os.path.join(R, t, "figures", "shift_per_corruption.png"), panels, "shift_N / used (mean, 95% CI)",
           "C7: continuous bump, trajectory-shift term")
    for mode in ("query_adaptive", "query_value_adaptive"):
        conds_d2.append(any(r["d"] == 2 and r["mode"] == mode and "gibbs" in r["policy"] and r["diff_ci"][1] < 0
                            and r["clean_ratio_ci"][1] <= 1.25 for r in res))
    worse = all(r["diff_ci"][0] > 0 for r in res if "gibbs" in r["policy"])
    conds = {"d2_both_modes_gibbs_lower_shift_and_clean_ok": all(conds_d2)}
    st = "PASS" if all(conds.values()) else ("FAIL" if worse else "INCONCLUSIVE")
    body = "\n".join([md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "GP-UCB rows are taken from C3 (identical streams and seeds); GP-UCB clean cumulative regret was "
                      "recomputed on the same streams (experiments/c7_gpucb_clean.py) and the recomputed I_clean / N_clean "
                      f"equal C3's in every run: {stream_ok}.  Pairing of shift terms uses runs with used > 0 in both.", "",
                      md_table(res, list(res[0]) if res else [])])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), 0, c["primary_metric"], c["pass_rule"],
             LIM + ["Practical RCGP plateau/c for the continuous family (not the theory configuration)."], ["-"],
             {"conditions": conds, "rows": res, "stream_identity_ok": stream_ok}, report_body=body, interpretation=NOTE_C.get(t, ""))
    return t, st


NOTE_C = {
 "C3": "Full grid (T = 128/256/512, d = 1/2, beta 1/2, 2 modes, 30 CRN seeds, 4320 runs incl. the random policy).  Pairing checks hold in "
       "every run: the random policy has zero shift and direct_N == used.  The frozen condition (iii) fails: pooled over "
       "T, GP-UCB d = 2 shift_N/used is 0.40, CI [-1.22, 1.94] (query-adaptive) and 3.75, CI [1.45, 5.96] "
       "(value-adaptive) -> FAIL.  The preliminary PASS on T <= 256 alone (1.83 / 5.29) does not survive T = 512, where "
       "the per-cell means are -3.71 / 0.84 with CIs spanning 0.  Mechanism: only ~2 corruptions are used per run, but "
       "the SD of shift_N grows with T (d = 2: 7.1 -> 20.5 -> 42.8 support visits), because one corruption can delay or "
       "advance discovery of the bump.  The shift term is therefore large in magnitude but not of a reproducible sign, "
       "which contradicts the 'reproducible positive term' in the hypothesis.  The value-adaptive attack does produce a "
       "significant positive shift when pooled.",
 "C7": "Continuous M1 bump, REP, T = 128/256, 30 CRN seeds; streams verified identical to C3 (recomputed GP-UCB I_clean / "
       "N_clean equal C3's in every run).  In d = 2 Gibbs-RCGP(32) lowers the trajectory-shift term vs GP-UCB under the "
       "value-adaptive attack (-3.5 support visits per corruption, CI [-6.1, -0.95]) but not significantly under the "
       "query-adaptive one (CI [-2.9, 0.10]), so the frozen rule (both modes) is not met -> INCONCLUSIVE.  Crucially the "
       "DETERMINISTIC rcgp_ucb shows the same reduction (-3.5, CI [-6.5, -0.83]): the effect comes from the RCGP "
       "surrogate (practical plateau), not from Gibbs randomisation.  Clean cost is small here (ratio 1.00-1.09) because "
       "eta * acq / Delta over 2112 candidates is nearly greedy.",
 "C5": "REP on the finite bump, C = 4, T = 128...1024.  Only GP-TS shows a sizeable and persistent corruption effect "
       "(mean dR +23 -> +45 from T = 128 to 1024 in d = 1, slope 0.32 [0.13, 0.46]; +15 to +18 in d = 2).  GP-UCB / "
       "FC[0] have |dR| of a few units with no T-trend (slope CI includes 0): the deterministic UCB rule re-finds the "
       "bump after the replacement rounds.  The Gibbs slopes are not below GP-UCB's in either d (rule component false), "
       "and Gibbs policies pay near-linear CLEAN regret growth (Gibbs-RCGP(8): 72 -> 312 in d = 1, 111 -> 624 in d = 2) "
       "versus 43 -> 78 / 100 -> 181 for GP-UCB.  INCONCLUSIVE by the frozen rule (the FAIL clause is not met), "
       "substantively negative for the Gibbs policy.",
 "C6": "A uniform exploration floor never helps here: in 31 of 32 (objective, K, policy, eps) cells eps = 0.05 / 0.1 "
       "INCREASES corrupted regret (paired CI > 0) and always increases clean regret (ratio 1.03-1.83).  The single "
       "exception (gp, K = 64, Gibbs-RCGP{u}(32), eps = 0.05) has a corrupted-regret CI that includes 0, which is why the "
       "frozen rule returns INCONCLUSIVE rather than FAIL.  Substantively negative: the (1 - eps) TV contraction does not "
       "buy robustness because the robust surrogate already neutralises the corrupted values and the extra uniform "
       "exploration only costs regret.",
 "C4": "(1) Trajectory shift is policy-specific.  Under REP on the finite bump, GP-UCB's shift is small and not "
       "significant (shift_N/used 0.48, shift_I CI includes 0), while GP-TS shows a large positive shift (2.91 support "
       "visits lost per corruption beyond the 1 erased, dR about +20).  So the M2 'amplification' is not a generic "
       "GP-UCB property in this finite setting; it appears for the randomised GP-TS.  Under FREQ (A = 100 sigma) every "
       "non-robust policy loses the bump region after one corruption (dR about 80-104), every RCGP policy is unaffected.\n"
       "(2) Gibbs-RCGP with the spec grid eta in {0.1, 0.5, 1} is close to uniform sampling: clean regret 108-173 vs "
       "23-43 for the UCB/TS baselines.  Larger eta (32) approaches RCGP-UCB: clean 43-50 (bump), 27-30 (gp), and the "
       "lowest sensitivity among competitive policies under rep_value on the GP objective (dR 16 vs 22-26 for FC[0] / "
       "FC{u}[0]), but no Gibbs variant beats the best robust baseline with Holm-significance in any cell and none meets "
       "the clean-cost bound (ratio vs GP-UCB{u} <= 1.25).\n"
       "(3) The coupling proxy B_hat covers mean dR in every cell but is vacuous (B_hat / (G T) about 0.93-0.96 except "
       "for near-uniform Gibbs policies), confirming the Wave-0 analysis.\n"
       "Verdict INCONCLUSIVE by the frozen rule (the FAIL clause 'strictly worse than FC[0] in every corrupted cell' is "
       "not met).  Substantively negative for the Gibbs method: randomisation lowers sensitivity only by paying clean regret."}

if __name__ == "__main__":
    todo = sys.argv[1:] or ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7"]
    fn = {"C0": c0, "C1": lambda: c12("C1"), "C2": lambda: c12("C2"), "C3": c3, "C4": c4, "C5": c5, "C6": c6, "C7": c7}
    for t in todo:
        if t in ("C3", "C7") or os.path.exists(os.path.join(R, t, "raw_results.csv")):
            print(fn[t]())
