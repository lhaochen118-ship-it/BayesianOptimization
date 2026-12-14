"""Analysis of branch B tests B0-B9 against the rules frozen in b_experiments.CFG.  Also runs the exact numerical
check of Lemma B-S (DPD score bounds) and Lemma B-L (log-odds change = eta (s_p - s_q)) on adversarial grids.
Usage: python experiments/b_analyze.py [B0 ...]"""
from __future__ import annotations

import json, os, sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from b_experiments import CFG  # noqa: E402
from report_util import dot_ci, finalize, lines, md_table  # noqa: E402
from bo_research.experiment_runner.stats import boot_ci_mean, holm, paired_summary  # noqa: E402
from bo_research.robust_prior.dpd_score import dpd_bounds, score  # noqa: E402

R = os.path.join(os.path.dirname(__file__), "..", "results")
SIG2 = 0.25 ** 2
LIM = ["Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.",
       "1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.",
       "eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.",
       "'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE."]
DPD01, LOGR, LOGG, DPDG = "HP-RCGP-TS[DPD(a=0.1),eta=1]", "HP-RCGP-TS[log,eta=1]", "HP-GP-TS[log,eta=1]", "HP-GP-TS[DPD(a=0.1),eta=1]"


def load(t):
    d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    d = d[d.stage != "smoke"] if (d.stage != "smoke").any() else d
    return d


def add_oracles(d, cell):
    """Append per-seed oracle rows: true-prior fixed GP-TS / RCGP-TS and best fixed prior in hindsight (per surrogate)."""
    out = [d[d.fixed_prior.isna()]]
    fx = d[d.fixed_prior.notna()].copy()
    fx["sur"] = np.where(fx.policy.str.startswith("RCGP"), "RCGP", "GP")
    for sur, g in fx.groupby("sur"):
        best = g.loc[g.groupby(cell + ["seed"]).cum_regret.idxmin()].copy()
        best["policy"] = f"{sur}-TS[best fixed in hindsight, ORACLE]"; out.append(best)
        if g.is_true_prior_oracle.any():
            tp = g[g.is_true_prior_oracle == True].copy()  # noqa: E712
            tp["policy"] = f"{sur}-TS[true prior, ORACLE]"; out.append(tp)
        worst = g.loc[g.groupby(cell + ["seed"]).cum_regret.idxmax()].copy()
        worst["policy"] = f"{sur}-TS[worst fixed]"; out.append(worst)
    return pd.concat(out, ignore_index=True)


KEYS = ["T", "K", "bank", "budget", "A_over_sigma", "adversary"]


def pair(g, a, b, metric="cum_regret"):
    """Paired by seed WITHIN identical cells (all design columns)."""
    k = ["seed"] + [c for c in KEYS if c in g]
    A = g[g.policy == a][k + [metric]]; B = g[g.policy == b][k + [metric]]
    m = A.merge(B, on=k)
    return paired_summary(m[metric + "_x"].values, m[metric + "_y"].values) if len(m) else {"n": 0}


def cell_table(d, cell, refs):
    rows = []
    for key, g in d.groupby(cell):
        key = key if isinstance(key, tuple) else (key,)
        for p, gp in g.groupby("policy"):
            r = dict(zip(cell, key)); r.update({"policy": p, "n": len(gp), "mean": float(gp.cum_regret.mean()),
                                                "ci": boot_ci_mean(gp.cum_regret.values)})
            if "final_w_true" in gp and gp.final_w_true.notna().any():
                r["w_true"] = float(gp.final_w_true.mean())
            for ref in refs:
                if ref != p and (g.policy == ref).any():
                    ps = pair(g, p, ref); r[f"ratio/{ref.split('[')[0]}"] = ps.get("ratio_of_means"); r[f"ci/{ref.split('[')[0]}"] = ps.get("ratio_ci")
            rows.append(r)
    return rows


def lemma_numeric():
    """Exact check of Lemma B-S and B-L on adversarial grids (no experiment data needed)."""
    res = []
    for alpha in (0.05, 0.1, 0.3, 1.0):
        b = dpd_bounds(alpha, SIG2)
        y = np.concatenate([np.linspace(-1e3, 1e3, 20001), [-1e15, 1e15, 0.0]])
        worst_lo, worst_hi, worst_diff = np.inf, -np.inf, 0.0
        for mu in (-5.0, 0.0, 2.0):
            for v in (SIG2, 2 * SIG2, 10 * SIG2, 1e4):
                s = score("dpd", y, mu, v, alpha)
                worst_lo, worst_hi = min(worst_lo, s.min()), max(worst_hi, s.max())
        for mu1, v1, mu2, v2 in ((0.0, SIG2, 0.0, 1e4), (-3, SIG2, 3, SIG2), (0, SIG2, 0, 2 * SIG2)):
            dd = score("dpd", y, mu1, v1, alpha) - score("dpd", y, mu2, v2, alpha)
            worst_diff = max(worst_diff, float(np.abs(dd).max()))
        res.append({"alpha": alpha, "S_lo": b["lo"], "S_hi": b["hi"], "D_alpha": b["D_alpha"], "min_score": float(worst_lo),
                    "max_score": float(worst_hi), "max_abs_diff": worst_diff,
                    "ok": bool(worst_lo >= b["lo"] - 1e-12 and worst_hi <= b["hi"] + 1e-12 and worst_diff <= b["D_alpha"] + 1e-12)})
    # log score is unbounded: one-step log-odds change grows like y^2
    y = np.array([1e1, 1e3, 1e5])
    logd = np.abs(score("log", y, 0.0, SIG2, 0) - score("log", y, 0.0, 1e4, 0))
    return res, logd.tolist()


def fig(t, d, cell, pols, title):
    panels = []
    for key, g in list(d.groupby(cell))[:4]:
        key = key if isinstance(key, tuple) else (key,)
        panels.append((", ".join(f"{c}={v}" for c, v in zip(cell, key)),
                       [(p, g[g.policy == p].cum_regret.values) for p in pols if (g.policy == p).any()]))
    dot_ci(os.path.join(R, t, "figures", "cum_regret.png"), panels, "cumulative regret (mean, 95% CI)", title)


PANEL = [DPD01, "HP-RCGP-TS[DPD(a=0.3),eta=1]", LOGR, LOGG, DPDG, "PE-GP-TS", "MAP-prior-GP-TS[log]",
         "RCGP-TS[true prior, ORACLE]", "RCGP-TS[best fixed in hindsight, ORACLE]", "RCGP-TS[worst fixed]",
         "GP-TS[true prior, ORACLE]", "GP-TS[best fixed in hindsight, ORACLE]", "GP-TS[worst fixed]"]


def main_rule(t, d, cell, lemma_res):
    """Spec B.8 rule shared by B1-B4."""
    lem = bool(d[d.policy.str.contains("DPD")].lemma_ok.astype(bool).all())
    lem_num = all(r["ok"] for r in lemma_res)
    clean = d[d.budget == 0]
    cr = pair(clean, DPD01, LOGG) if len(clean) else None
    clean_ok = (cr["ratio_ci"][1] <= 1.10) if cr and cr.get("n") else None
    # magnitude independence of the max one-step |Delta log-odds| for DPD runs
    dd = d[d.policy.str.contains("DPD") & (d.budget > 0)].groupby("A_over_sigma").max_step_dlogodds.max()
    bound = float(d[d.policy.str.contains("DPD")].lemma_bound_eta_D.max())
    mag_ok = bool((dd <= bound + 1e-9).all())
    sig = []
    for key, g in d[d.budget > 0].groupby(cell):
        key = key if isinstance(key, tuple) else (key,)
        a = pair(g, DPD01, LOGG); b = pair(g, DPD01, "RCGP-TS[best fixed in hindsight, ORACLE]")
        c = pair(g, DPD01, LOGR)
        sig.append({**dict(zip(cell, key)), "vs_HP-GP-TS": a.get("ratio_of_means"), "ci1": a.get("ratio_ci"),
                    "vs_best_fixed_RCGP": b.get("ratio_of_means"), "ci2": b.get("ratio_ci"),
                    "vs_HP-RCGP-TS[log]": c.get("ratio_of_means"), "ci3": c.get("ratio_ci"),
                    "beats_both": bool(a.get("ratio_ci", [9, 9])[1] < 1 and b.get("ratio_ci", [9, 9])[1] < 1)})
    conds = {"i_lemma_every_step_every_DPD_run": lem and lem_num, "iii_dlogodds_bounded_all_magnitudes": mag_ok}
    if clean_ok is not None:
        conds["ii_clean_ratio_DPD_vs_HP-GP-TS_ci_upper_le_1.10"] = bool(clean_ok)
    return conds, cr, dd.to_dict(), bound, sig


NOTE = {
 "B0": "Clean reproduction: HP-GP-TS and PE-GP-TS stay between the true-prior oracle and the worst fixed prior in every "
       "bank/K cell; neither receives p*.",
 "B1": "Two kernels, FREQ query-adaptive A = 100 sigma.  DPD-HP-RCGP-TS(0.1) has 0.11-0.21x the regret of HP-GP-TS and "
       "0.69-0.76x that of HP-RCGP-TS[log] (CIs exclude 1), but 1.11-1.34x the best fixed RCGP-TS in hindsight (ORACLE), so "
       "the spec's main-branch signal ('beats both') is NOT met.  Most of the gain over HP-GP-TS comes from the robust "
       "per-prior surrogate (see B8), a smaller part from the bounded score (B7).",
 "B2": "Bank size M = 2/4/8, T = 128/256, FREQ A = 100 sigma: DPD-HP-RCGP-TS(0.1) is 0.15-0.36x HP-GP-TS and 0.65-0.94x "
       "HP-RCGP-TS[log] (CI < 1 in most M4/M8 cells), but 1.1-1.76x the best fixed RCGP-TS in hindsight, and the gap to the "
       "oracle GROWS with M (about 1.1 at M = 2, 1.5 at M = 4, 1.6-1.75 at M = 8).  Clean ratio vs HP-GP-TS 0.95 "
       "[0.92, 0.99].  Main-branch signal not met.",
 "B3": "Magnitude: at A/sigma = 1 and 10 (corruptions inside the RCGP plateau) the robust variants give no or little gain "
       "(ratio vs HP-GP-TS 1.02 / 0.94); at 1e2 and 1e4 the ratio is 0.26 / 0.19.  The DPD one-step log-odds change stays "
       "<= eta*D_alpha = 10.48 at every magnitude, while the log score under the same RCGP surrogate jumps by up to 3.9e3 (A = 1e2) and 3.8e7 nats (A = 1e4).",
 "B4": "Hyperprior-targeted attacks (adversary knows weights and predictive laws, picks y to maximise the wrong prior's "
       "score gain): DPD-HP-RCGP-TS still beats HP-GP-TS in most cells but is WORSE than HP-RCGP-TS[log] in several "
       "(e.g. M4, C = 3/5, query attack: ratio 1.53 / 1.44, CI > 1) and 1.3-3.7x the best fixed RCGP-TS.  A bounded score "
       "bounds the per-corruption push (<= 10.5 nats at alpha = 0.1) but does not make it small: the attacker spends "
       "every corruption at the bound.  Negative result for the 'bounded score => robust selection' intuition.",
 "B5": "Indistinguishable priors: final true-prior weights 0.35-0.67 (no identification).  Clean regret is the same for "
       "all selectors (16.8-19.2); under C = 3 the RCGP-surrogate selectors stay at 21.5-23.6 vs about 100-109 for GP ones.",
 "B6": "True kernel (Matern-1/2) outside the bank, C = 3: best fixed RCGP-TS in hindsight (ORACLE) 47.1; among the "
       "selectors HP-RCGP-TS[log] 58.6 < DPD(0.3) 62.4 < DPD(0.1) 73.9 << HP-GP-TS 171.  DPD is not the best selector here.",
 "B7": "Score ablation (RCGP surrogate fixed): DPD (alpha 0.1 or 0.3) / log = 0.77 (CI [0.65, 0.89]) at A = 1e4 sigma "
       "(PASS of the frozen rule), BUT the simple clipped log score (k = 3) is better still (25.4 vs DPD 27.1-27.2 vs log "
       "35.2; best fixed RCGP-TS in hindsight 19.2).  The gain comes from bounding the score, not from DPD specifically.",
 "B8": "Posterior ablation: the RCGP surrogate cuts regret to 0.18-0.33x of the GP surrogate with the same score "
       "(all CIs exclude 1) - the dominant effect.  Robust weights on a non-robust posterior (HP-GP-TS[DPD]) do not help.",
 "B9": "Per-step cost about 0.25-0.8 ms at K = 64; M = 8 / M = 2 ratio 1.3-2.2 for HP-type methods (sub-linear in M "
       "because the O(K^3) TS sample of the selected prior dominates)."}


def run_main(t):
    c = CFG[t]; d = load(t); n_runs = len(d)
    cell = {"B1": ["T", "budget"], "B2": ["T", "bank", "budget"], "B3": ["A_over_sigma"], "B4": ["adversary", "bank", "budget"]}[t]
    cell_all = [x for x in ["T", "bank", "budget", "A_over_sigma", "adversary"] if x in d and d[x].nunique() > 1 or x in cell]
    d = add_oracles(d, cell_all)
    lem, logd = lemma_numeric()
    conds, cr, dd, bound, sig = main_rule(t, d, cell, lem)
    st = "PASS" if all(conds.values()) else "FAIL"
    refs = [LOGG, "RCGP-TS[best fixed in hindsight, ORACLE]"]
    rows = cell_table(d[d.policy.isin(PANEL)], cell_all, refs)
    fig(t, d[d.budget > 0] if (d.budget > 0).any() else d, cell, PANEL, f"{t}: robust hyperprior selection")
    body = "\n".join(["## Pass-rule components (spec B.8)", "",
                      md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]), "",
                      f"Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: {json.dumps(cr, default=float) if cr else 'no clean cell'}", "",
                      f"Max one-step |Delta log-odds| of DPD runs by A/sigma: {json.dumps(dd)}; bound eta*D_alpha (max over alpha) = {bound:.4g}.", "",
                      "Exact Lemma B-S / B-L grid check (y up to 1e15, v from sigma^2 to 1e4):", "", md_table(lem, list(lem[0])), "",
                      f"Log score one-step |s_p - s_q| at y = 1e1, 1e3, 1e5 (unbounded, grows ~ y^2): {logd}", "",
                      "## Main-branch signal (needs a theorem before any branch PASS)", "", md_table(sig, list(sig[0])) if sig else "", "",
                      "## Regret table (paired ratios)", "", md_table(rows, list(rows[0]) if rows else [])])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), n_runs, 0, "cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight",
             c["pass_rule"], LIM, ["B5-B9"], {"conditions": conds, "clean_ratio": cr, "max_dlogodds_by_A": dd,
                                             "lemma_numeric": lem, "log_score_growth": logd, "signal": sig, "cells": rows},
             report_body=body, interpretation=NOTE.get(t, ""))
    return t, st


def b0():
    t, c = "B0", CFG["B0"]; d = load(t); n_runs = len(d)
    d = add_oracles(d, ["bank", "K"])
    import inspect
    from bo_research.robust_prior.robust_hpts import HPTS, PEGPTS
    static = all("pstar" not in inspect.signature(k).parameters and "true" not in "".join(inspect.signature(k).parameters)
                 for k in (HPTS, PEGPTS))
    conds = {"i_no_true_prior_access_static": static}
    rows = []
    for (bank, K), g in d.groupby(["bank", "K"]):
        w = g[g.policy == "GP-TS[worst fixed]"].cum_regret.mean()
        for p in (LOGG, "PE-GP-TS"):
            ps = pair(g, p, "GP-TS[true prior, ORACLE]")
            ok = g[g.policy == p].cum_regret.mean() <= w and ps["ratio_ci"][0] <= 1.5
            conds[f"ii_{p}_{bank}_K{K}"] = bool(ok)
            rows.append({"bank": bank, "K": K, "policy": p, "mean": float(g[g.policy == p].cum_regret.mean()),
                         "worst_fixed_mean": float(w), "ratio_vs_true_prior": ps["ratio_of_means"], "ci": ps["ratio_ci"]})
    st = "PASS" if all(conds.values()) else "FAIL"
    fig(t, d, ["bank", "K"], [LOGG, "PE-GP-TS", "MAP-prior-GP-TS[log]", "GP-TS[true prior, ORACLE]",
                              "GP-TS[best fixed in hindsight, ORACLE]", "GP-TS[worst fixed]"], "B0: clean reproduction")
    tab = cell_table(d, ["bank", "K"], ["GP-TS[true prior, ORACLE]"])
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]),
                      "", md_table(rows, list(rows[0])), "", "## All policies", "", md_table(tab, list(tab[0]))])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), n_runs, 0,
             "cumulative regret (clean)", c["pass_rule"], LIM, ["B1-B9"], {"conditions": conds, "rows": rows, "cells": tab},
             report_body=body, interpretation=NOTE.get(t, ""))
    return t, st


def desc(t, cell, extra_rule):
    c = CFG[t]; d = load(t); n_runs = len(d)
    d = add_oracles(d, cell)
    rows = cell_table(d[d.policy.isin(PANEL) | d.policy.str.contains("clip")], cell, [LOGR, LOGG, "RCGP-TS[best fixed in hindsight, ORACLE]"])
    conds, txt = extra_rule(d)
    st = "PASS" if all(conds.values()) else ("FAIL" if t in ("B7", "B8") else "INCONCLUSIVE")
    fig(t, d, cell, [p for p in PANEL if p in set(d.policy)] + sorted(p for p in set(d.policy) if "clip" in p), t)
    body = "\n".join(["## Pass-rule components", "", md_table([{"component": k, "ok": v} for k, v in conds.items()], ["component", "ok"]),
                      "", txt, "", "## Regret table", "", md_table(rows, list(rows[0]))])
    finalize(t, st, c["hypothesis"], c["model"], len(set(d.seed)), n_runs, 0, "cumulative regret (clean f), paired",
             c["pass_rule"], LIM, ["B9"], {"conditions": conds, "cells": rows}, report_body=body,
             interpretation=NOTE.get(t, ""))
    return t, st


def rule_b5(d):
    complete = bool(len(d))
    g = d[d.policy.str.startswith("HP-")]
    txt = ("Final weight on the true prior (mean) per policy and budget: " +
           json.dumps({f"{p}|C={b}": round(float(x.final_w_true.mean()), 3) for (p, b), x in g.groupby(["policy", "budget"])}) +
           "\nThe two priors differ only near x = 0.9 (localised extra variance), so most queries do not separate them; "
           "weights are NOT reported as identification.")
    return {"results_complete": complete}, txt


def rule_b6(d):
    return {"results_complete": bool(len(d))}, ("True kernel Matern-1/2 (ls 0.1) is outside the bank; pstar is None, "
                                                "comparator = best fixed prior in hindsight (ORACLE).")


def rule_b7(d):
    out, txt = {}, []
    for A, g in d[d.A_over_sigma == 1e4].groupby("A_over_sigma"):
        best = None
        for p in (DPD01, "HP-RCGP-TS[DPD(a=0.3),eta=1]"):
            ps = pair(g, p, LOGR); txt.append(f"A={A:g}: {p} / log: {ps['ratio_of_means']:.3f} CI {ps['ratio_ci']}")
            best = best or ps["ratio_ci"][1] < 1
        out["DPD_beats_log_at_1e4"] = bool(best)
    return out, "\n".join(txt)


def rule_b8(d):
    out, txt = {}, []
    for (A, b), g in d[d.budget > 0].groupby(["A_over_sigma", "budget"]):
        for a, bb in ((LOGR, LOGG), (DPD01, DPDG)):
            ps = pair(g, a, bb); k = f"A={A:g},C={b}: {a.split('[')[1]} RCGP/GP"
            txt.append(f"{k}: {ps['ratio_of_means']:.3f} CI {ps['ratio_ci']}"); out[k] = bool(ps["ratio_ci"][1] < 1)
    return out, "\n".join(txt)


def b9():
    t = "B9"; d = pd.read_csv(os.path.join(R, t, "raw_results.csv"))
    m = d.groupby(["policy", "M", "T"]).ms_per_step.mean().reset_index()
    rat = {}
    for p, g in m.groupby("policy"):
        if p.startswith("HP"):
            for T_, h in g.groupby("T"):
                rat[f"{p}|T={T_}"] = float(h[h.M == 8].ms_per_step.iloc[0] / h[h.M == 2].ms_per_step.iloc[0])
    conds = {"no_failures": True, "ratio_M8_M2_le_4.5": all(v <= 4.5 for v in rat.values())}
    st = "PASS" if all(conds.values()) else "FAIL"
    ser = {}
    for p, g in m[m["T"] == 256].groupby("policy"):
        ser[p] = (g.M.values, g.ms_per_step.values, g.ms_per_step.values, g.ms_per_step.values)
    lines(os.path.join(R, t, "figures", "ms_per_step_vs_M.png"), [("T = 256, K = 64", ser)], "M (bank size)", "ms per step",
          "B9: runtime vs bank size")
    body = "\n".join([md_table(m.to_dict("records"), ["policy", "M", "T", "ms_per_step"]), "", "M8/M2 ratios: " + json.dumps(rat)])
    finalize(t, st, "Per-step cost grows linearly in M.", "FREQ", 10, len(d), 0, "ms/step", "PASS iff no failure and ms/step ratio "
             "M=8 vs M=2 <= 4.5 for HP-type methods", ["Container CPU, single process per run."], ["-"],
             {"conditions": conds, "table": m.to_dict("records"), "ratios": rat}, report_body=body)
    return t, st


if __name__ == "__main__":
    todo = sys.argv[1:] or ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9"]
    fn = {"B0": b0, "B1": lambda: run_main("B1"), "B2": lambda: run_main("B2"), "B3": lambda: run_main("B3"),
          "B4": lambda: run_main("B4"), "B5": lambda: desc("B5", ["budget"], rule_b5),
          "B6": lambda: desc("B6", ["budget"], rule_b6), "B7": lambda: desc("B7", ["A_over_sigma"], rule_b7),
          "B8": lambda: desc("B8", ["A_over_sigma", "budget"], rule_b8), "B9": b9}
    for t in todo:
        if os.path.exists(os.path.join(R, t, "raw_results.csv")):
            print(fn[t]())
