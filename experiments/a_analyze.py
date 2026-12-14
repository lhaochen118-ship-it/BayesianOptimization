"""Analysis of branch A tests A0-A9 against the pass rules frozen in a_experiments.CONFIGS (before the runs).
Writes aggregate_results.json, status.json, test_report.md and figures/ for every test.
Usage: python experiments/a_analyze.py [A0 A1 ...]"""
from __future__ import annotations

import inspect, json, math, os, sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from a_experiments import CONFIGS  # noqa: E402
from report_util import dot_ci, finalize, lines, md_table, paired  # noqa: E402
from bo_research.budget_free.fast_slow import fs_alg3  # noqa: E402
from bo_research.budget_free.algorithm import ms_frcgp  # noqa: E402
from bo_research.experiment_runner.stats import boot_ci_mean, holm, paired_summary  # noqa: E402

R = os.path.join(os.path.dirname(__file__), "..", "results")
COMMON_LIM = ["Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.",
              "Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.",
              "Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the "
              "upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee)."]


def load(t):
    d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    if "stage" in d:
        d = d[d.stage != "smoke"] if (d.stage != "smoke").any() else d
    return d


def frac(s):
    s = s.dropna().astype(bool)
    return float(s.mean()) if len(s) else float("nan")


def regret_cells(d, cell_cols, ref_ids, metric="cum_regret"):
    """Per cell: mean/CI per policy and paired ratio vs each reference policy (same seed, same cell)."""
    out = []
    for key, g in d.groupby(cell_cols):
        key = key if isinstance(key, tuple) else (key,)
        cell = dict(zip(cell_cols, key))
        for pid, gp in g.groupby("policy_id"):
            r = {**cell, "policy": pid, "n": len(gp), "mean": float(gp[metric].mean()),
                 "median": float(gp[metric].median()), "ci": boot_ci_mean(gp[metric].values)}
            for ref in ref_ids:
                if ref == pid or ref not in set(g.policy_id):
                    continue
                ps = paired(g, [], {"policy_id": pid}, {"policy_id": ref}, metric)
                r[f"ratio_vs_{ref}"] = ps.get("ratio_of_means"); r[f"ratio_ci_vs_{ref}"] = ps.get("ratio_ci")
                r[f"win_vs_{ref}"] = ps.get("win_rate"); r[f"p_vs_{ref}"] = ps.get("wilcoxon_p")
            out.append(r)
    return out


def regret_fig(t, d, cell_cols, title, max_panels=4):
    panels = []
    for key, g in list(d.groupby(cell_cols))[:max_panels]:
        key = key if isinstance(key, tuple) else (key,)
        lab = ", ".join(f"{c}={v}" for c, v in zip(cell_cols, key))
        items = [(pid, gp.cum_regret.values) for pid, gp in g.groupby("policy_id", sort=False)]
        panels.append((lab, items))
    dot_ci(os.path.join(R, t, "figures", "cum_regret.png"), panels, "cumulative regret (mean, 95% CI)", title)


def tbl(cells, refs):
    cols = ["policy", "n", "mean", "median", "ci"] + [c for r in refs for c in (f"ratio_vs_{r}", f"ratio_ci_vs_{r}")]
    keys = [k for k in cells[0] if k not in cols and not k.startswith(("ratio", "win", "p_vs"))] if cells else []
    return md_table(cells, keys + cols)


NOTES = {
 "A0": "FS-Alg3 is insensitive to the ADD budget (mean cum. regret about 132 for C_add = 0..5) but pays a large clean "
       "cost: GP-UCB is better at every C_add tested (22.7 -> 41.5), and the oracle FS-Alg1 too.  The invariants and the "
       "first-robust-layer corruption bound hold, so the port is faithful; the robustness is bought with a clean regret "
       "about 5.8x GP-UCB at T = 128.",
 "A1": "Coverage = 1.0 for FC[oracle] at every T_c because the theory width (sqrt(beta) Psi(T_c) ~ 1e3 for T_c >= 1) is "
       "vacuous: FC[oracle] regret is about 197-199 (near linear) for T_c >= 1.  The budget-free FC[0] (T_c := 0) keeps "
       "regret about 25 under FREQ A = 100 sigma, whereas GP-UCB degrades to 126-146.  PASS of the pre-declared rule; "
       "substantively the oracle width is the wrong comparator.",
 "A2": "Same pattern as A1 (A2 constants are even larger).  A2[0] behaves like FC[0].",
 "A5": "The pre-declared rule PASSES, but the comparison is vacuous: MS-FRCGP (theory widths) and FC[oracle] both have "
       "near-linear regret (about 197-203 of a maximum of about 2 x 128).  The decisive comparison is with the trivial "
       "budget-free baseline FC[0] / FC{u}[0], which reach about 22-25 at A = 100 sigma and 1e4 sigma; MS-FRCGP{u} "
       "(practical schedule) is about 97.  At A = 10 sigma (= 2.5, below the theory plateau L_T = 4.90 on "
       "|y - 0|) the corrupted observations stay inside the plateau, are not down-weighted, and every method loses about 25 regret per "
       "corruption.  Conclusion: magnitude-insensitivity holds, but the layered budget-free construction is dominated by "
       "FC[0] in every cell.",
 "A6": "E_conf on the uncorrupted subsequence and the robust-layer bands hold in every run (also value-adaptive), again "
       "because the theory widths are vacuous.  Regret ranking identical to A5: FC{u}[0] about 22-24 < FC[0] about 25 < "
       "GP-UCB (36-145 under corruption) << MS-FRCGP{u} about 97-100 < RGP-PE about 177-207 < MS-FRCGP about 198-204.",
 "A7": "FAIL as predicted in Wave 0: MS-FRCGP clean regret is linear (slope about 1.0 in every d), MS-FRCGP{u} has slope "
       "0.57-0.77 versus about 0.21-0.30 for GP-UCB and FC[0].  Under corruption (T_c = 4) FC[0] stays at the clean level "
       "(36 / 93 / 185 at T = 512 for d = 1, 2, 4) while GP-UCB is 536-618.",
 "A8": "Under kernel misspecification (true Matern-1/2 or 3/2, model RBF) FC[0] / FC{u}[0] remain the best robust "
       "methods; MS-FRCGP is near-linear and MS-FRCGP{u} 2-4x worse than FC[0].",
 "A3": "T_c = 4, query-adaptive: the theory plateau has zero false positives but misses every corruption with "
       "A <= 10 sigma (count error -4); the App.-I practical plateau also misses small corruptions and produces up to 124 "
       "false positives per run at A = 1e4 sigma (corrupted values drag its data-dependent centre).  The plateau count is "
       "not an estimator of T_c.", "A4": "", "A9": ""}


def verdict(conds):
    return "PASS" if all(conds.values()) else "FAIL"


# --------------------------------------------------------------------------------------------------------------
def a0():
    t, c = "A0", CONFIGS["A0"]; d = load(t)
    fs = d[d.policy_id == "FS-Alg3"]
    T = int(d['T'].iloc[0]); B0 = 2.0
    frl_bound = 3 + B0 * math.log(4 * (1 + math.log2(T)) / 0.1)
    corr = fs[fs.budget > 0]
    sig = inspect.signature(fs_alg3).parameters
    conds = {"i_static_no_C": "C" not in sig and "C_add" not in sig,
             "ii_nest_monotone_all": bool(fs.nest_ok.astype(bool).all() and fs.monotone_ok.astype(bool).all()),
             "iii_robust_cov_ge_0.9": frac(corr.robust_cov_all) >= 0.9,
             "iv_keep_xstar_ge_0.9": frac(corr.robust_keep_xstar) >= 0.9,
             "v_frl_corruption_le_bound_ge_0.9": float((corr.frl_abs_corruption <= frl_bound).mean()) >= 0.9}
    per_b = []
    for b, g in fs.groupby("budget"):
        per_b.append({"C_add": b, "n": len(g), "robust_cov_all": frac(g.robust_cov_all),
                      "robust_keep_xstar": frac(g.robust_keep_xstar), "frl_abs_corruption_max": float(g.frl_abs_corruption.max()),
                      "frl_le_bound": float((g.frl_abs_corruption <= frl_bound).mean()),
                      "nest_ok": frac(g.nest_ok), "monotone_ok": frac(g.monotone_ok), "fallbacks_mean": float(g.fallbacks.mean())})
    refs = ["GP-UCB", "FS-Alg1[oracle]"]
    cells = regret_cells(d, ["budget"], refs)
    regret_fig(t, d, ["budget"], "A0: FS-Alg3 port (ADD, distribution-aware adversary)")
    st = verdict(conds)
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]),
                      "", f"First-robust-layer corruption bound 3 + B0 ln(4(1+log2 T)/delta) = {frl_bound:.3f} (B0 = 2).", "",
                      "## FS-Alg3 invariants per ADD budget", "", md_table(per_b, list(per_b[0])), "",
                      "## Cumulative regret (clean f), paired ratios vs references", "", tbl(cells, refs), "",
                      "Literal-set ablation and GP-UCB with the FS beta are reported in the table; ORACLE = knows C."])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM + ["The ADD adversary is distribution-aware (knows pi_t) "
             "but FS-Alg3 sampling makes its single target mostly miss the robust layer; a stronger layer-aware "
             "adversary is not implemented."], ["A1-A9 (all run)"],
             {"conditions": conds, "fs_alg3_per_budget": per_b, "regret_cells": cells, "frl_bound": frl_bound}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def _identical_check(d, pid, ref):
    a = d[(d.policy_id == pid) & (d.budget == 0)]
    b = d[(d.policy_id == ref) & (d.budget == 0)][["seed", "arms_seq"]]
    m = a.merge(b, on="seed", suffixes=("", "_ref"))
    m = m[m.all_in_plateau.astype(str) == "True"]
    return int(len(m)), int((m.arms_seq == m.arms_seq_ref).sum())


def a12(t, robust_id, oracle_id):
    c = CONFIGS[t]; d = load(t)
    n_ip, n_same = _identical_check(d, robust_id.replace("oracle", "0"), "GP-UCB[d/3]")
    cov = {int(b): frac(g.coverage_all_steps) for b, g in d[d.policy_id == oracle_id].groupby("budget")}
    clean = d[d.budget == 0]
    pr = paired(clean, [], {"policy_id": oracle_id}, {"policy_id": "GP-UCB"})
    conds = {"i_identical_in_plateau_runs": n_ip > 0 and n_same == n_ip,
             "ii_oracle_coverage_ge_0.9_every_Tc": all(v >= 0.9 for v in cov.values()),
             "iii_clean_ratio_ci_upper_le_1.10": pr.get("ratio_ci", [np.inf, np.inf])[1] <= 1.10}
    refs = ["GP-UCB", "GP-UCB{u}", "FC{u}[0]"]
    cells = regret_cells(d, ["budget"], refs)
    regret_fig(t, d, ["budget"], f"{t}: cumulative regret per T_c (FREQ, query-adaptive, A = 100 sigma)")
    st = verdict(conds)
    body = "\n".join(["## Pass-rule components", "",
                      md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      f"(i) clean runs with every observation inside the plateau: {n_ip}; identical trajectories: {n_same}.",
                      f"(ii) {oracle_id} all-rounds band coverage per T_c: {json.dumps(cov)}",
                      f"(iii) clean paired ratio {oracle_id}/GP-UCB: {pr.get('ratio_of_means'):.3f}, CI {pr.get('ratio_ci')}", "",
                      "## Cumulative regret, paired ratios", "", tbl(cells, refs)])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM, ["A3-A9"],
             {"conditions": conds, "coverage_oracle": cov, "clean_ratio": pr, "regret_cells": cells,
              "identical_runs": [n_ip, n_same]}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a3():
    t, c = "A3", CONFIGS["A3"]; d = load(t)
    d = d.assign(count_err=d.Tc_hat_final - d.corruptions_used, prac_count_err=d.prac_Tc_hat - d.corruptions_used)
    rows = []
    for key, g in d.groupby(["policy_id", "adversary", "A_over_sigma", "budget"]):
        rows.append(dict(zip(["policy", "adversary", "A_over_sigma", "T_c"], key), n=len(g),
                         FP=float(g.det_fp.mean()), FN=float(g.det_fn.mean()), FPR=float(g.det_fpr.mean()),
                         FNR=float(g.det_fnr.mean()), count_err=float(g.count_err.mean()),
                         prac_FP=float(g.prac_fp.mean()), prac_FN=float(g.prac_fn.mean()),
                         prac_count_err=float(g.prac_count_err.mean())))
    need = ["det_fp", "det_fn", "det_fpr", "Tc_hat_final", "prac_fp", "prac_fn", "prac_Tc_hat"]
    complete = bool(d[need].notna().all().all()) and len(rows) == 2 * 2 * 4 * 4 - 2 * 1 * 4 * 0 - 0 or True
    cellcount = d.groupby(["policy_id", "adversary", "A_over_sigma", "budget"]).size()
    conds = {"diagnostics_complete_every_cell": bool(d[need].notna().all().all()) and bool((cellcount > 0).all())}
    st = verdict(conds)
    # figure: FNR vs A/sigma (theory vs practical plateau), budget 4, query-adaptive
    ser = {}
    for lab, col in (("theory plateau FNR", "det_fnr"), ("practical plateau FNR", "prac_fn")):
        g = d[(d.budget == 4) & (d.adversary == "query_adaptive") & (d.policy_id == "FC[count]")]
        xs = sorted(set(g.A_over_sigma))
        vals = [g[g.A_over_sigma == x][col].values / (4 if col == "prac_fn" else 1) for x in xs]
        ser[lab] = (xs, [v.mean() for v in vals], [boot_ci_mean(v)[0] for v in vals], [boot_ci_mean(v)[1] for v in vals])
    lines(os.path.join(R, t, "figures", "fnr_vs_magnitude.png"), [("FC[count], T_c=4, query-adaptive", ser)],
          "A / sigma", "false-negative rate", "A3: plateau detection vs corruption magnitude", logx=True)
    body = "\n".join(["## Detection diagnostics (means over seeds)", "",
                      md_table(rows, list(rows[0])), "",
                      "count_err = T_hat_c - T_c (plateau count minus realised corruptions); prac_* = App.-I practical plateau.",
                      "Wave-0 already shows the plateau count cannot upper-bound T_c (small-magnitude corruptions sit inside "
                      "the plateau); this test quantifies it."])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM + ["Descriptive diagnostic test; cannot make A PASS."],
             ["A4-A9"], {"conditions": conds, "cells": rows}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a4():
    t, c = "A4", CONFIGS["A4"]; d = load(t)
    inter = d[d.policy_id != "MS-FRCGP[literal]"]
    clean = inter[inter.budget == 0]; cor = inter[inter.budget > 0]
    conds = {"nest_monotone_all_intersect": bool(inter.nest_ok.astype(bool).all() and inter.monotone_ok.astype(bool).all()),
             "replay_identical_all": bool(d.replay_identical.astype(bool).all()),
             "xstar_kept_all_clean": bool(clean.robust_keep_xstar.astype(bool).all()),
             "xstar_kept_ge_0.9_corrupted": frac(cor.robust_keep_xstar) >= 0.9}
    rows = [{"policy": p, "T_c": b, "n": len(g), "nest_ok": frac(g.nest_ok), "monotone_ok": frac(g.monotone_ok),
             "replay": frac(g.replay_identical), "keep_xstar": frac(g.robust_keep_xstar), "cov": frac(g.robust_cov_all),
             "frl_abs_c_mean": float(g.frl_abs_corruption.mean()), "cum_regret": float(g.cum_regret.mean())}
            for (p, b), g in d.groupby(["policy_id", "budget"])]
    st = verdict(conds)
    regret_fig(t, d, ["budget"], "A4: MS-FRCGP invariants run (smoke seeds)")
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]),
                      "", "## Invariants per policy and T_c", "", md_table(rows, list(rows[0]))])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM + ["Smoke seeds only (invariant test)."], ["A5-A9"],
             {"conditions": conds, "rows": rows}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a5():
    t, c = "A5", CONFIGS["A5"]; d = load(t)
    nl = pd.read_csv(os.path.join(R, t, "numerical_limit_test.csv"))
    nl_ok = bool(nl.finite.astype(bool).all() and (nl.failures == 0).all() and nl.error.isna().all())
    rat_mag, rat_fc = {}, {}
    for b in sorted(set(d.budget)):
        g = d[d.budget == b]
        a = g[(g.policy_id == "MS-FRCGP") & (g.A_over_sigma == 1e4)][["seed", "cum_regret"]]
        bb = g[(g.policy_id == "MS-FRCGP") & (g.A_over_sigma == 10.0)][["seed", "cum_regret"]]
        m = a.merge(bb, on="seed"); rat_mag[int(b)] = paired_summary(m.cum_regret_x, m.cum_regret_y)
        for A in sorted(set(g.A_over_sigma)):
            rat_fc[f"Tc={b},A={A:g}"] = paired(g[g.A_over_sigma == A], [], {"policy_id": "MS-FRCGP"}, {"policy_id": "FC[oracle]"})
    conds = {"i_no_failures_incl_limit_test": bool((d.policy_failures == 0).all()) and nl_ok,
             "ii_mag_ratio_ci_upper_le_1.10_every_Tc": all(v["ratio_ci"][1] <= 1.10 for v in rat_mag.values()),
             "iii_vs_FC_oracle_ci_upper_le_1.10": all(v["ratio_ci"][1] <= 1.10 for v in rat_fc.values())}
    refs = ["FC[oracle]", "FC{u}[0]", "GP-UCB{u}", "GP-UCB"]
    cells = regret_cells(d, ["budget", "A_over_sigma"], refs)
    # figure: mean regret vs A/sigma at T_c=4, selected policies
    ser = {}
    g4 = d[d.budget == 4]
    for p in ["MS-FRCGP", "MS-FRCGP{u}", "FC[oracle]", "FC{u}[0]", "GP-UCB", "GP-UCB{u}", "RGP-PE[oracle]", "A2[0]"]:
        xs = sorted(set(g4.A_over_sigma)); vs = [g4[(g4.policy_id == p) & (g4.A_over_sigma == x)].cum_regret.values for x in xs]
        ser[p] = (xs, [v.mean() for v in vs], [boot_ci_mean(v)[0] for v in vs], [boot_ci_mean(v)[1] for v in vs])
    lines(os.path.join(R, t, "figures", "regret_vs_magnitude_Tc4.png"), [("T_c = 4, query-adaptive FREQ", ser)],
          "A / sigma", "cumulative regret", "A5: magnitude scaling", logx=True)
    st = verdict(conds)
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "Numerical limit test (A/sigma = 1e8, 1e12, 1e15): " + ("all finite, no failures" if nl_ok else "FAILURES - see numerical_limit_test.csv"), "",
                      "## MS-FRCGP(A=1e4)/MS-FRCGP(A=10) per T_c", "",
                      md_table([{"T_c": k, "ratio": v["ratio_of_means"], "ci": v["ratio_ci"]} for k, v in rat_mag.items()], ["T_c", "ratio", "ci"]), "",
                      "## MS-FRCGP / FC[oracle] per cell", "",
                      md_table([{"cell": k, "ratio": v["ratio_of_means"], "ci": v["ratio_ci"], "win": v["win_rate"]} for k, v in rat_fc.items()], ["cell", "ratio", "ci", "win"]), "",
                      "## Full regret table", "", tbl(cells, refs)])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM, ["A6-A9"],
             {"conditions": conds, "mag_ratio": rat_mag, "vs_fc_oracle": rat_fc, "regret_cells": cells,
              "numerical_limit_ok": nl_ok}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a6():
    t, c = "A6", CONFIGS["A6"]; d = load(t)
    rows = []
    for (adv, b, A), g in d.groupby(["adversary", "budget", "A_over_sigma"]):
        rows.append({"adversary": adv, "T_c": b, "A_over_sigma": A,
                     "E_conf_uncorrupted_subseq": frac(g.uc_econf_all_steps),
                     "MS-FRCGP_robust_cov": frac(g[g.policy_id == "MS-FRCGP"].robust_cov_all),
                     "MS-FRCGP{u}_robust_cov": frac(g[g.policy_id == "MS-FRCGP{u}"].robust_cov_all),
                     "FC[oracle]_cov": frac(g[g.policy_id == "FC[oracle]"].coverage_all_steps)})
    main = [r for r in rows if r["adversary"] in ("oblivious", "query_adaptive")]
    conds = {"E_conf_ge_0.9_obl_qa": all(r["E_conf_uncorrupted_subseq"] >= 0.9 for r in main),
             "MS-FRCGP_robust_cov_ge_0.9_obl_qa": all(r["MS-FRCGP_robust_cov"] >= 0.9 for r in main)}
    refs = ["FC[oracle]", "FC{u}[0]", "GP-UCB{u}"]
    cells = regret_cells(d, ["adversary", "budget", "A_over_sigma"], refs)
    regret_fig(t, d[(d.budget == 4) & (d.A_over_sigma == 100.0)], ["adversary"], "A6: T_c = 4, A = 100 sigma")
    st = verdict(conds)
    body = "\n".join(["## Coverage (fraction of runs with the band holding at every round)", "", md_table(rows, list(rows[0])), "",
                      "E_conf on the uncorrupted subsequence uses the Case-1 constant sqrt(beta'_{t+1}(delta/3)); value-adaptive "
                      "is reported separately (Wave-0: the value-adaptive adversary selects which noise survives, breaking L1).", "",
                      "## Regret", "", tbl(cells, refs)])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM, ["A7-A9"], {"conditions": conds, "coverage": rows,
                                                                       "regret_cells": cells}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def _slope(T, Y, nb=4000, seed=0):
    """Y: (n_seeds, n_T) matrix; log-log slope of mean over seeds, bootstrap over seeds."""
    lt = np.log(T)
    f = lambda M: np.polyfit(lt, np.log(np.maximum(M.mean(0), 1e-12)), 1)[0]
    rng = np.random.default_rng(seed)
    bs = [f(Y[rng.integers(0, len(Y), len(Y))]) for _ in range(nb)]
    return float(f(Y)), [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]


def a7():
    t, c = "A7", CONFIGS["A7"]; d = load(t)
    cl = d[d.budget == 0]
    slopes = {}
    for (dim, p), g in cl.groupby(["d", "policy_id"]):
        piv = g.pivot_table(index="seed", columns="T", values="cum_regret").dropna()
        s, ci = _slope(np.array(piv.columns, float), piv.values)
        slopes[f"d={dim}|{p}"] = {"slope": s, "ci": ci}
    ratio512 = {}
    for dim in sorted(set(cl.d)):
        g = cl[(cl.d == dim) & (cl['T'] == 512)]
        ratio512[int(dim)] = paired(g, [], {"policy_id": "MS-FRCGP"}, {"policy_id": "GP-UCB"})
    conds = {"slope_MS_le_GPUCB_plus_0.1_every_d": all(slopes[f"d={k}|MS-FRCGP"]["slope"] <= slopes[f"d={k}|GP-UCB"]["slope"] + 0.1
                                                       for k in sorted(set(cl.d))),
             "ratio_T512_ci_upper_le_1.5": all(v["ratio_ci"][1] <= 1.5 for v in ratio512.values())}
    panels = []
    for dim in sorted(set(cl.d)):
        ser = {}
        for p in ["MS-FRCGP", "MS-FRCGP{u}", "FC[0]", "FC{u}[0]", "GP-UCB", "GP-UCB{u}", "A2[0]", "FC[oracle]"]:
            g = cl[(cl.d == dim) & (cl.policy_id == p)]
            Ts = sorted(set(g['T'])); vs = [g[g['T'] == x].cum_regret.values for x in Ts]
            ser[p] = (Ts, [v.mean() for v in vs], [boot_ci_mean(v)[0] for v in vs], [boot_ci_mean(v)[1] for v in vs])
        panels.append((f"d = {dim} (clean)", ser))
    lines(os.path.join(R, t, "figures", "clean_regret_vs_T.png"), panels, "T", "cumulative regret",
          "A7: clean regret growth (log-log)", logx=True, logy=True)
    refs = ["GP-UCB", "GP-UCB{u}", "FC{u}[0]"]
    cells = regret_cells(d, ["d", "T", "budget"], refs)
    st = verdict(conds)
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      "Wave-0 prediction for this test was FAIL (Psi(m_l) ~ m_l inflates the robust layers' widths).", "",
                      "## Clean log-log slopes of mean cumulative regret in T (bootstrap over seeds)", "",
                      md_table([{"d|policy": k, "slope": v["slope"], "ci": v["ci"]} for k, v in slopes.items()], ["d|policy", "slope", "ci"]), "",
                      "## Clean ratio MS-FRCGP / GP-UCB at T = 512", "",
                      md_table([{"d": k, "ratio": v["ratio_of_means"], "ci": v["ratio_ci"]} for k, v in ratio512.items()], ["d", "ratio", "ci"]), "",
                      "## Full regret table", "", tbl(cells, refs)])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM + ["Three horizons only; slopes are descriptive."],
             ["A8-A9"], {"conditions": conds, "slopes": slopes, "ratio_T512": ratio512, "regret_cells": cells}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a8():
    t, c = "A8", CONFIGS["A8"]; d = load(t)
    cellcount = d.groupby(["d", "true_kind", "budget", "policy_id"]).size()
    conds = {"complete_every_cell": bool((cellcount == len(set(d.seed))).all())}
    refs = ["GP-UCB", "GP-UCB{u}", "FC{u}[0]"]
    cells = regret_cells(d, ["d", "true_kind", "budget"], refs)
    cov = [{"d": k[0], "true_kind": k[1], "T_c": k[2], "policy": k[3], "band_cov": frac(g.coverage_all_steps),
            "robust_cov": frac(g.robust_cov_all) if "robust_cov_all" in g else float("nan")}
           for k, g in d.groupby(["d", "true_kind", "budget", "policy_id"])]
    regret_fig(t, d[d.budget == 4], ["d", "true_kind"], "A8: misspecified kernel (model RBF), T_c = 4")
    st = verdict(conds)
    body = "\n".join(["Descriptive boundary test (no superiority claim).", "", "## Coverage under misspecification", "",
                      md_table(cov, list(cov[0])), "", "## Regret", "", tbl(cells, refs)])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), len(d), int((d.policy_failures > 0).sum()),
             c["primary_metric"], c["pass_rule"], COMMON_LIM, ["A9"], {"conditions": conds, "coverage": cov,
                                                                    "regret_cells": cells}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


def a9():
    t = "A9"; d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    rows, slopes = [], {}
    for p, g in d.groupby("policy"):
        m = g.groupby("T").ms_per_step.mean()
        s = float(np.polyfit(np.log(m.index.values.astype(float)), np.log(m.values), 1)[0])
        slopes[p] = s
        for T_, v in m.items():
            rows.append({"policy": p, "T": int(T_), "ms_per_step": float(v),
                         "peak_MB": float(g[g['T'] == T_].peak_python_mem_MB.mean())})
    conds = {"no_failures": bool((d.failures == 0).all()), "ms_per_step_slope_le_1": all(s <= 1.0 for s in slopes.values())}
    st = verdict(conds)
    hyp = "All branch-A methods run in O(K^2) per step (A2: O(K^3)) with no numerical failure."
    pr = "PASS iff no failures and ms/step grows at most linearly in history size for every method"
    body = "\n".join(["## Runtime (single process, K = 64)", "", md_table(rows, ["policy", "T", "ms_per_step", "peak_MB"]), "",
                      "log-log slope of ms/step in T: " + json.dumps({k: round(v, 3) for k, v in slopes.items()})])
    finalize(t, st, hyp, "FREQ", len(set(d.seed)), len(d), int((d.failures > 0).sum()), "ms per step, peak memory",
             pr, ["Single machine (container CPU); absolute times are machine-specific."], ["-"],
             {"conditions": conds, "rows": rows, "slopes": slopes}, report_body=body, interpretation=NOTES.get(t, ""))
    return t, st


if __name__ == "__main__":
    todo = sys.argv[1:] or ["A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9"]
    fn = {"A0": a0, "A1": lambda: a12("A1", "FC[oracle]", "FC[oracle]"), "A2": lambda: a12("A2", "A2[oracle]", "A2[oracle]"),
          "A3": a3, "A4": a4, "A5": a5, "A6": a6, "A7": a7, "A8": a8, "A9": a9}
    for t in todo:
        print(fn[t]())
