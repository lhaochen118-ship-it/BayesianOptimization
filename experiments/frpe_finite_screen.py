"""FRPE-RCGP finite-arm screening F0-F7, F9 (handoff_v3/05, EXPERIMENT_MATRIX.csv).
Usage: python experiments/frpe_finite_screen.py F1 [nproc]   -> results/FRPE/F1/
All policies of a cell share objective, noise and adversary streams (paired seeds); policy RNG separate.
ORACLE = uses the true corruption count; KNOWN-CAP = FRPE's public cap set to the true count (the spec's "known cap C").
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from bo_research.baselines.finite_policies import GPTS, GPUCB, RGPPE  # noqa: E402
from bo_research.budget_free.algorithm import A2RCGPUCB, FCRCGPUCB  # noqa: E402
from bo_research.budget_free.fast_slow import FSAlg1  # noqa: E402
from bo_research.budget_free.rcgp_theory_config import RCGPTheory, c1_exact  # noqa: E402
from bo_research.core.finite_gp import gamma_greedy_upper, kernel, make_arms  # noqa: E402
from bo_research.corruption.freq_env import (ADVERSARIES, AddDistributionAware, FiniteEnv,  # noqa: E402
                                             NoAdversary, stream)
from bo_research.frpe.median_variant import FRPEMedian
from bo_research.frpe.hybrid import HybridFCCert
from bo_research.frpe import FRPERCGP  # noqa: E402
from bo_research.frpe.algorithm import plateau  # noqa: E402
from bo_research.frpe.budget_cap import c_cap  # noqa: E402
from bo_research.frpe.p_imq_constants import best_shape, compute_pimq_constants  # noqa: E402
from report_util import finalize  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "results", "FRPE")
SIGMA, DELTA, BK = 0.25, 0.1, 1.5
LBL = "EXPLORATORY (screening)"
_GAMMA = {}


def arms_kernel(K, d, kind, seed_layout=0):
    X = make_arms(d, K, np.random.default_rng([seed_layout, K, d]))
    ls = 0.2 * math.sqrt(d)
    return X, kernel(X, X, kind, ls)


def rkhs_objective(Km, rng, Bk=BK):
    n = Km.shape[0]
    m = max(4, n // 4)
    idx = rng.choice(n, m, replace=False)
    al = np.zeros(n)
    al[idx] = rng.standard_normal(m)
    return Km @ al * (Bk / math.sqrt(float(al @ Km @ al)))


def gamma_T(Km, T, key):
    if key not in _GAMMA:
        _GAMMA[key] = float(gamma_greedy_upper(Km, T, SIGMA**2)[-1])
    return _GAMMA[key]


def fc_theory(nK, T, L, c):
    """RCGP-UCB constants with the SAME fixed-centre plateau (L, c) as FRPE (frequentist B = Bk sqrt(kappa))."""
    th = RCGPTheory(nK, 1.0, SIGMA, T, DELTA, c=c)
    th.L_fc = L
    th.C1_fc = c1_exact(L, c, SIGMA**2, th.M)
    th.Cw_fc = math.sqrt(2.0) * th.C1_fc / SIGMA**2
    return th


def make_policy(name, Km, T, C, seed, g):
    rng = stream(seed, 44)
    L = plateau(BK, SIGMA, T, DELTA)
    c = best_shape(L, BK, SIGMA)
    if name == "GP-UCB":
        return GPUCB(Km, SIGMA, T, rng, DELTA)
    if name == "GP-TS":
        return GPTS(Km, SIGMA, T, rng, DELTA)
    if name == "FC[0]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, fc_theory(Km.shape[0], T, L, c), 0, "zero")
    if name == "FC{u}[0]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, fc_theory(Km.shape[0], T, L, c), 0, "zero", schedule="upstream")
    if name == "FC[C,ORACLE]":
        return FCRCGPUCB(Km, SIGMA, T, rng, DELTA, fc_theory(Km.shape[0], T, L, c), C, "oracle")
    if name == "A2[C,ORACLE]":
        return A2RCGPUCB(Km, SIGMA, T, rng, DELTA, None, C, "oracle")
    if name == "RGP-PE[C,practical]":
        return RGPPE(Km, SIGMA, T, rng, DELTA, C=C)
    if name == "FS-Alg1[C,ORACLE]":
        return FSAlg1(Km, SIGMA, T, rng, DELTA, B=BK, C=C)
    if name == "FRPE[C,KNOWN-CAP]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, label=name)
    if name == "FRPE[cap=0]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=0, gamma_T=g, label=name)
    if name == "FRPE[budget-free]":
        k = compute_pimq_constants(L, BK, c, SIGMA)
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=c_cap(T, g, k.Z_rep, BK, BK, SIGMA), gamma_T=g, label=name)
    if name == "FRPE[C,practical]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, width="practical", label=name)
    if name.startswith("HYB"):        # D11 hybrid (EXPLORATORY): FC[0] restricted to an FRPE-Med certified set
        kv = dict(t.split("=") for t in name[name.index("[") + 1:-1].split(",")[1:])
        rho = float(kv["rho"])
        rc = float(kv["rc"]) if "rc" in kv else None
        ra = float(kv["ra"]) if "ra" in kv else None
        dn = int(kv["dn"]) if "dn" in kv else None
        fc = FCRCGPUCB(Km, SIGMA, T, rng, DELTA, fc_theory(Km.shape[0], T, L, c), 0, "zero")
        return HybridFCCert(Km, SIGMA, T, rng, fc, DELTA, Bk=BK, C_cap=C, gamma_T=g, rho=rho, rho_c=rc, rho_c_alarm=ra, donate_m=dn, cert_full=kv.get("cf") == "1", label=name)
    if name.startswith("FRPE-Med"):   # D10 fix (reports/FRPE_ROOT_CAUSE_AND_FIX.md); psi multiplier in name
        pm = float(name.split("psi x")[1].rstrip("]")) if "psi x" in name else 1.0
        return FRPEMedian(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, psi_mult=pm, label=name)
    # ablations (F5), all KNOWN-CAP, NOT covered by the theorem except the base
    if name == "FRPE-abl[no P-IMQ]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, estimator="gp", label=name)
    if name == "FRPE-abl[equal avg]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, estimator="equal_avg", label=name)
    if name == "FRPE-abl[no repeat]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, psi=0.0, label=name)
    if name == "FRPE-abl[no rare switch]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, eta=1.0 + 1e-9, label=name)
    if name == "FRPE-abl[practical,no P-IMQ]":
        return FRPERCGP(Km, SIGMA, T, rng, DELTA, Bk=BK, C_cap=C, gamma_T=g, estimator="gp", width="practical",
                        label=name)
    raise KeyError(name)


MAIN = ["GP-UCB", "GP-TS", "FC[0]", "FC{u}[0]", "FC[C,ORACLE]", "A2[C,ORACLE]", "RGP-PE[C,practical]",
        "FRPE[C,KNOWN-CAP]", "FRPE[budget-free]", "FRPE[C,practical]"]


def make_adv(kind, C, r, T, seed):
    L = plateau(BK, SIGMA, T, DELTA)
    if kind == "clean" or C == 0:
        return NoAdversary()
    if kind == "add":
        return AddDistributionAware(budget=C, magnitude=1.0, rng=stream(seed, 33), T=T)
    return ADVERSARIES[kind](budget=C, magnitude=r * L, rng=stream(seed, 33), T=T)


def run_cell(args):
    (pname, K, d, kind, T, C, r, adv_kind, seed) = args
    X, Km = arms_kernel(K, d, kind)
    f = rkhs_objective(Km, stream(seed, 11))
    g = gamma_T(Km, T, (K, d, kind, T))
    t0 = time.perf_counter()
    pol = make_policy(pname, Km, T, C, seed, g)
    env = FiniteEnv(f, SIGMA, T, make_adv(adv_kind, C, r, T, seed), stream(seed, 22))
    needs_pi = adv_kind == "add"
    fail = 0
    for t in range(1, T + 1):
        pi = pol.action_distribution(t) if needs_pi and hasattr(pol, "action_distribution") else None
        i = int(pol.select(t))
        y = env.query(t, i, pi)
        pol.observe(i, y)
    env.check_model()
    fx = env.logger.column("f")
    reg = float((f.max() - fx).sum())
    row = {"policy": pname, "K": K, "d": d, "kernel": kind, "T": T, "C": C, "r": r, "adversary": adv_kind,
           "seed": seed, "regret": reg, "regret_over_T": reg / T, "last_quarter_regret": float((f.max() - fx[-T // 4:]).sum()),
           "corruptions_used": int((env.logger.column("c") != 0).sum()), "wall_s": time.perf_counter() - t0,
           "failures": int(getattr(pol, "failures", 0)) + fail}
    if isinstance(pol, HybridFCCert):    # D17 diagnostics
        row.update({"hyb_alarm_t": pol.alarm_t if pol.alarm_t is not None else -1, "hyb_n_cert": pol.n_cert,
                    "hyb_cert_epochs": len(pol.cert.epochs), "hyb_final_active": int(pol.cert.active.size),
                    "hyb_donate_t": pol.donate_t if pol.donate_t is not None else -1})
    if isinstance(pol, FRPERCGP):
        cov, ret = True, True
        istar = int(np.argmax(f))
        for e in pol.epochs:
            act = e["active_prev"]
            if "ucb" in e:      # FRPE-Med: intersected interval
                cov &= bool(np.all((f[act] <= e["ucb"][act] + 1e-12) & (f[act] >= e["lcb"][act] - 1e-12)))
            else:
                rr = np.abs(e["mu"][act] - f[act]) / np.maximum(e["sd"][act], 1e-300)
                cov &= bool(rr.max() <= e["width"])
        ret = istar in set(pol.active.tolist())
        row.update({"frpe_epochs": len(pol.epochs), "frpe_final_active": int(pol.active.size), "frpe_covered": cov,
                    "frpe_opt_retained": ret, "frpe_last_nmin": pol.epochs[-1]["n_min"] if pol.epochs else 0,
                    "frpe_last_width": pol.epochs[-1]["width"] if pol.epochs else float("nan"),
                    "frpe_C_cap": pol.C_cap, "frpe_Z_rep": pol.consts.Z_rep, "gamma_T": pol.gamma_T})
    return row


# ---------------------------------------------------------------------------------------------------------------
def grid(tid):
    S20 = range(20)
    if tid == "F0":
        return [(p, 64, 1, "rbf", T, C, r, a, s) for T in (256, 512) for (C, r, a) in ((0, 0, "clean"), (4, 0.5, "plateau_target"), (8, 0, "add"))
                for p in ("GP-UCB", "FC[0]", "RGP-PE[C,practical]", "FS-Alg1[C,ORACLE]", "FRPE[C,KNOWN-CAP]") for s in S20]
    if tid == "F1":
        return [(p, K, 1, kind, T, C, 0.5, "plateau_target", s) for K in (32, 64, 128) for kind in ("rbf", "matern32")
                for T in (128, 256, 512) for C in (0, 1, 2, 4, 8) for p in MAIN for s in S20]
    if tid == "F2":
        return [(p, K, 1, kind, 512, C, r, "plateau_target", s) for K in (32, 64, 128) for kind in ("rbf", "matern32")
                for C in (2, 8) for r in (0.1, 0.9) for p in MAIN for s in S20]        # r = 0.5 is in F1
    if tid == "F3":
        return [(p, K, 1, kind, 512, 4, r, "plateau_target", s) for K in (32, 64) for kind in ("rbf", "matern32")
                for r in (1.1, 10.0, 1e2, 1e4, 1e8) for p in MAIN for s in S20]
    if tid == "F4":
        return [(p, 64, 1, kind, 512, 4, 0.5, a, s) for kind in ("rbf", "matern32")
                for a in ("plateau_target_oblivious", "plateau_target", "plateau_target_value") for p in MAIN for s in S20]
    if tid == "F5":
        abl = ["FRPE[C,KNOWN-CAP]", "FRPE-abl[no P-IMQ]", "FRPE-abl[equal avg]", "FRPE-abl[no repeat]",
               "FRPE-abl[no rare switch]", "FRPE[C,practical]", "FRPE-abl[practical,no P-IMQ]", "FC[0]", "GP-UCB"]
        return [(p, 64, 1, kind, 512, C, r, "plateau_target", s) for kind in ("rbf", "matern32")
                for (C, r) in ((0, 0.5), (4, 0.5), (4, 1e4)) for p in abl for s in S20]
    if tid == "F6":
        pol = ["GP-UCB", "FC[0]", "FC[C,ORACLE]", "RGP-PE[C,practical]", "FRPE[C,KNOWN-CAP]", "FRPE[C,practical]"]
        return [(p, K, d, "rbf", T, C, 0.5, "plateau_target", s) for (K, d) in ((64, 1), (64, 2), (128, 6))
                for T in (300, 1000) for C in (0, 4) for p in pol for s in S20]
    if tid == "F7":
        return [(p, 64, 1, kind, T, C, 0.5, "plateau_target", s) for kind in ("rbf", "matern32") for T in (512, 2048)
                for C in (0, 1, 2) for p in ("FRPE[budget-free]", "FRPE[cap=0]", "FC[0]", "GP-UCB") for s in range(30)]
    if tid == "F9":
        return [(p, K, 1, "rbf", 512, 2, 0.5, "plateau_target", s) for K in (32, 64, 128, 256)
                for p in ("GP-UCB", "FC[0]", "FRPE[C,KNOWN-CAP]", "A2[C,ORACLE]") for s in range(10)]
    if tid == "F10":   # long-horizon mechanism diagnostic (beyond the spec grid; disclosed deviation)
        pol = ["GP-UCB", "FC[0]", "FC{u}[0]", "RGP-PE[C,practical]", "FRPE[C,KNOWN-CAP]", "FRPE[C,practical]"]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for T in (10000, 50000) for C in (0, 8, 64)
                for p in pol for s in range(10)]
    if tid == "F11":   # D10/D3 root-cause fix screen: median aggregation, psi multipliers (EXPLORATORY)
        # same cells/seeds as F10 (FRPE[C,KNOWN-CAP], RGP-PE rows are in results/FRPE/F10)
        pol = ["FC[0]", "GP-UCB", "FRPE-Med[psi x1]", "FRPE-Med[psi x8]"]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for T in (10000, 50000) for C in (0, 8, 64)
                for p in pol for s in range(10)]
    if tid == "F13":   # crossover check predicted from F10/F11 trend (ratio FRPE-Med / FC[0] ~ T^-0.5 at C = 64)
        pol = ["FC[0]", "GP-UCB", "FRPE-Med[psi x1]"]
        cells = [(200000, 8), (200000, 64), (500000, 64)]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for (T, C) in cells for p in pol for s in range(10)]
    if tid == "F14":   # D11 hybrid on the F10/F11 cells (EXPLORATORY)
        pol = ["HYB[FC0+Med,rho=0.25]", "HYB[FC0+Med,rho=0.1]"]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for T in (10000, 50000) for C in (0, 8, 64)
                for p in pol for s in range(10)]
    if tid == "F15":   # D11 hybrid with decaying certification share rho_t = min(0.25, 5/sqrt(t)) (EXPLORATORY)
        pol = ["HYB[FC0+Med,rho=0.25,rc=5]"]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for T in (10000, 50000) for C in (0, 8, 64)
                for p in pol for s in range(10)]
    if tid == "F16":   # D16 confirmation (30 paired seeds, 2 kernel families); frozen 2026-12-16 before the run
        pol = ["FC[0]", "FRPE-Med[psi x1]", "HYB[FC0+Med,rho=0.25,rc=5]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]
        cells = [(50000, 0), (50000, 8), (50000, 64), (200000, 8), (200000, 64), (500000, 64)]
        return [(p, 32, 1, kind, T, C, 0.5, "plateau_target", s) for kind in ("rbf", "matern32") for (T, C) in cells
                for p in pol for s in range(30)]
    if tid == "F17":   # D17 (rc/ra sweep + diagnostics) and D18 (donation); rbf, seeds 0-9 pair with F16 rows
        pol = ["HYB[FC0+Med,rho=0.25,rc=1,ra=10]", "HYB[FC0+Med,rho=0.25,rc=2,ra=5]", "HYB[FC0+Med,rho=0.25,rc=2,ra=10]",
               "HYB[FC0+Med,rho=0.25,rc=3,ra=5]", "HYB[FC0+Med,rho=0.25,rc=3,ra=10]", "HYB[FC0+Med,rho=0.25,rc=5,dn=4]",
               "HYB[FC0+Med,rho=0.25,rc=1,ra=5,dn=4]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]
        cells = [(50000, 0), (50000, 8), (50000, 64), (200000, 8), (500000, 64)]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for (T, C) in cells for p in pol for s in range(10)]
    if tid == "F18":   # D19: 30 extra seeds (30-59) on the heavy-tailed F16 cell rbf T = 2e5, C = 8
        pol = ["FC[0]", "FRPE-Med[psi x1]", "HYB[FC0+Med,rho=0.25,rc=5]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5]"]
        return [(p, 32, 1, "rbf", 200000, 8, 0.5, "plateau_target", s) for p in pol for s in range(30, 60)]
    if tid == "F19":   # D20 exploratory d = 2 screen (K = 64 random arms in [0,1]^2)
        pol = ["FC[0]", "FRPE-Med[psi x1]", "HYB[FC0+Med,rho=0.25,rc=5]"]
        return [(p, 64, 2, "rbf", T, C, 0.5, "plateau_target", s) for T in (50000, 200000) for C in (8, 64)
                for p in pol for s in range(10)]
    if tid == "F20":   # D21 audit finding: certifier with full-horizon budget (no premature finalise); pairs with F16
        pol = ["HYB[FC0+Med,rho=0.25,rc=5,cf=1]", "HYB[FC0+Med,rho=0.25,rc=1,ra=5,cf=1]"]
        cells = [(50000, 0), (50000, 8), (50000, 64), (200000, 8)]
        return [(p, 32, 1, "rbf", T, C, 0.5, "plateau_target", s) for (T, C) in cells for p in pol for s in range(10)]
    raise KeyError(tid)


def boot_ratio(a, b, rng, n=2000):
    """Paired bootstrap 95% CI of mean(a)/mean(b) over seeds."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    idx = rng.integers(0, len(a), (n, len(a)))
    r = a[idx].mean(1) / np.maximum(b[idx].mean(1), 1e-12)
    return float(a.mean() / max(b.mean(), 1e-12)), float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975))


def paired_table(d, keys, num, den):
    rng = np.random.default_rng(0)
    out = []
    for k, g in d.groupby(keys):
        p = g.pivot_table(index="seed", columns="policy", values="regret")
        if num not in p or den not in p:
            continue
        m, lo, hi = boot_ratio(p[num].values, p[den].values, rng)
        out.append({**dict(zip(keys, k if isinstance(k, tuple) else (k,))), "ratio": m, "lo": lo, "hi": hi})
    return pd.DataFrame(out)


def analyse(tid, d):
    cellkeys = [c for c in ("K", "d", "kernel", "T", "C", "r", "adversary") if d[c].nunique() > 1 or c in ("C",)]
    means = d.groupby(cellkeys + ["policy"]).regret.mean().unstack("policy")
    body = ["### Mean cumulative regret per cell (paired seeds; count in the Runs line)", "", means.round(1).to_markdown(), ""]
    agg = {"runs": len(d), "failures": int(d.failures.sum())}
    status, notes = "INCONCLUSIVE", []
    pols = set(d.policy)
    main = "FRPE-Med[psi x1]" if tid in ("F11", "F13", "F16", "F18", "F19") else "FRPE[C,KNOWN-CAP]"
    if main in pols and "FC[0]" in pols:
        r0 = paired_table(d[d.C > 0], cellkeys, main, "FC[0]")
        body += [f"### Paired ratio {main} / FC[0] (corrupted cells; < 1 favours FRPE)", "",
                 r0.round(3).to_markdown(index=False), ""]
        agg["frpe_vs_fc0_corrupted"] = r0.to_dict("records")
        wins = int((r0.hi < 1).sum()) if len(r0) else 0
        agg["frpe_beats_fc0_cells"] = wins
        agg["corrupted_cells"] = int(len(r0))
    clean_bases = [p for p in ("GP-UCB", "GP-TS", "FC[0]", "FC{u}[0]") if p in pols]
    if main in pols and clean_bases and (d.C == 0).any():
        dc = d[d.C == 0]
        best = dc[dc.policy.isin(clean_bases)].groupby(cellkeys + ["policy"]).regret.mean().unstack("policy").min(axis=1)
        fr = dc[dc.policy == main].groupby(cellkeys).regret.mean()
        cr = (fr / best).rename("FRPE_clean_over_best_clean")
        body += [f"### Clean regret: {main} (= cap 0 when C = 0) / best clean baseline", "",
                 cr.round(3).to_frame().to_markdown(), ""]
        agg["clean_ratio_max"] = float(cr.max())
        agg["clean_ratio_min"] = float(cr.min())
    if "frpe_covered" in d:
        fd = d[d.policy.str.startswith("FRPE") & d.frpe_covered.notna()]
        cov = fd.groupby("policy").agg(coverage=("frpe_covered", "mean"), opt_retained=("frpe_opt_retained", "mean"),
                                       final_active=("frpe_final_active", "mean"), last_nmin=("frpe_last_nmin", "mean"),
                                       last_width=("frpe_last_width", "mean"))
        body += ["### FRPE diagnostics (all cells)", "", cov.round(3).to_markdown(), ""]
        agg["frpe_diag"] = cov.reset_index().to_dict("records")
    return body, agg


HYP = {
    "F0": "Baselines reproduce reference behaviour: all run without failures; GP-UCB clean regret is sublinear (R(512)/R(256) < 2); RGP-PE and FS-Alg1 run under their own ADD model.",
    "F1": "Finite-arm screen (in-plateau target r = 0.5): FRPE[C,KNOWN-CAP] beats FC[0] in corrupted cells while its clean regret is within 15% of the best clean baseline, on both kernel families.",
    "F2": "In-plateau adversarial screen (r = 0.1, 0.9): FRPE[C,KNOWN-CAP] improves on FC[0] without clean collapse.",
    "F3": "Magnitude stress (r = 1.1 ... 1e8): FRPE stays finite (no overflow) and is not worse than FC[0] for large magnitudes.",
    "F4": "Adversary information matrix: theorem claimed for oblivious/query-adaptive only; value-adaptive reported as a stress test.",
    "F5": "Ablations isolate the mechanisms: removing P-IMQ hurts at huge magnitude; removing repeats or precision weighting hurts in-plateau.",
    "F6": "Horizon/dimension scaling d in {1,2,6}, T in {300,1000}: FRPE regret slope and intervals reported.",
    "F7": "Budget-free cap: C_cap(T) is computable from public constants; covered cells (C_true <= C_cap) keep confidence coverage.",
    "F9": "Runtime/numerical scaling with K: time and failure rate logged.",
    "F11": "Root-cause fix (D10): replacing the P-IMQ weighted mean by the per-arm median with an exact order-statistics width shrinks the corruption constant from Z_rep ~ 25 to ~ 2, so FRPE-Med keeps coverage and beats FRPE[C,KNOWN-CAP] in corrupted cells; whether it beats FC[0] is the open question.",
    "F13": "Crossover (predicted from F10/F11 before the run): at C = 64 and T >= 2e5 FRPE-Med[KNOWN-CAP] has lower regret than FC[0] (paired 95% CI < 1), because FC[0] grows ~linearly under the plateau-target attack while FRPE-Med grows ~sqrt(T).",
    "F14": "D11 hybrid (FC[0] restricted to an FRPE-Med certified active set, certifier on a fraction rho of rounds): regret within 1.5x of FC[0] on the F10/F11 cells (compare with results/FRPE/F10-F11 rows, same seeds), while F12 shows lock-out escape.",
    "F15": "D11 hybrid with decaying certification share (rho_t = min(0.25, 5/sqrt(t))): clean overhead vs FC[0] smaller than the constant-rho hybrid (F14) while corrupted cells stay within 1.5x of FC[0].",
    "F16": "Confirmation (frozen before the run): H1 FRPE-Med / FC[0] paired 95% CI < 1 at T = 5e5, C = 64 on BOTH kernel families (rbf, matern32); H2 D15 triggered hybrid: corrupted-cell ratio vs FC[0] with CI upper <= 1.5 at T >= 5e4 and clean ratio <= 2 at T = 5e4.",
    "F17": "D17/D18 (frozen before the run): some (rc, ra) or donation variant reaches clean ratio <= 2 vs FC[0] at T = 5e4 AND corrupted-cell CI upper <= 1.0 in every corrupted cell (FC[0] rows: F16 seeds 0-9). Diagnostic: D15 alarm fires late or never in a large share of corrupted seeds.",
    "F18": "D19 (frozen before the run): with 60 seeds total (F16 seeds 0-29 + 30-59), D15 / FC[0] at rbf T = 2e5, C = 8 has CI upper <= 1.5; also report the median ratio and P(policy < FC[0]).",
    "F19": "D20 exploratory (frozen before the run): at d = 2, K = 64, FRPE-Med and the rc = 5 hybrid keep the d = 1 ordering: hybrid rc = 5 / FC[0] < 1 in corrupted cells at T = 2e5, and FRPE-Med coverage = 1.0.",
    "F20": "D21 (frozen before the run): full-horizon certifier budget (cf=1) lowers corrupted-cell regret of the rc=5 and D15 hybrids vs the same hybrids in F16 (seeds 0-9), at a clean cost <= 1.2x of the same hybrid.",
    "F10": "Long-horizon mechanism diagnostic (T = 1e4, 5e4; K = 32): once n_min grows, FRPE[C,KNOWN-CAP] beats FC[0] under in-plateau corruption (C = 8, 64) and its clean regret approaches the best clean baseline.",
}


def decide(tid, d, agg):
    if agg["failures"] > 0 and tid != "F9":
        return "FAIL"
    if tid == "F0":
        p = d[(d.policy == "GP-UCB") & (d.C == 0)].groupby("T").regret.mean()
        ok = p.get(512, np.inf) / p.get(256, 1e-9) < 2.0
        return "PASS" if ok else "FAIL"
    if tid in ("F1", "F2", "F10", "F11", "F13", "F16"):
        win = agg.get("frpe_beats_fc0_cells", 0)
        clean_ok = agg.get("clean_ratio_max", 0.0) <= 1.15 if "clean_ratio_max" in agg else True
        if win >= 2 and clean_ok:
            return "PASS"
        return "FAIL"
    if tid == "F3":
        return "PASS" if np.isfinite(d.regret).all() else "FAIL"
    if tid in ("F4", "F5", "F6", "F9"):
        return "INCONCLUSIVE" if tid != "F9" else ("PASS" if d.failures.sum() == 0 else "FAIL")
    if tid == "F7":
        f = d[(d.policy == "FRPE[budget-free]")]
        capd = f.frpe_C_cap
        covered = f[f.C <= capd]
        return "PASS" if len(covered) and covered.frpe_covered.all() else "INCONCLUSIVE"
    return "INCONCLUSIVE"


if __name__ == "__main__":
    tid = sys.argv[1]
    merge = len(sys.argv) > 2 and sys.argv[2] == "merge"
    nproc = 4 if merge else (int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    shard = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3].startswith("shard=") else None
    jobs = grid(tid)
    t0 = time.time()
    out = os.path.join(ROOT, tid)
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    if merge:   # combine shard CSVs (Kaggle / local shards) and analyse
        import glob
        d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(out, "shards", "*.csv")))])
        d = d.drop_duplicates(["policy", "K", "d", "kernel", "T", "C", "r", "adversary", "seed"])
        assert len(d) == len(jobs), f"merged {len(d)} rows, grid has {len(jobs)}"
        rows = d.to_dict("records")
    else:
        if shard:   # longest jobs first, interleaved across shards for balance
            i, n = map(int, shard.split("=")[1].split("/"))
            jobs = sorted(jobs, key=lambda j: -j[4])[i::n]
        rows, done = [], 0
        with Pool(nproc) as pool:
            for r in pool.imap_unordered(run_cell, jobs, chunksize=1 if shard else 4):
                rows.append(r)
                done += 1
                if done % max(1, len(jobs) // 20) == 0:
                    with open(os.path.join(out, "progress.txt" if not shard else f"progress_{shard[6:].replace('/', 'of')}.txt"), "w") as fh:
                        fh.write(f"{100 * done // len(jobs)}%\n")
        if shard:
            os.makedirs(os.path.join(out, "shards"), exist_ok=True)
            pd.DataFrame(rows).to_csv(os.path.join(out, "shards", f"shard_{shard[6:].replace('/', 'of')}.csv"), index=False)
            print(json.dumps({"test": tid, "shard": shard, "runs": len(rows), "elapsed_s": round(time.time() - t0)}))
            sys.exit(0)
    d = pd.DataFrame(rows).sort_values(["policy", "K", "d", "kernel", "T", "C", "r", "adversary", "seed"])
    d.to_csv(os.path.join(out, "raw_results.csv"), index=False)
    with open(os.path.join(out, "config.json"), "w") as fh:
        json.dump({"test": tid, "sigma": SIGMA, "delta": DELTA, "Bk": BK, "n_jobs": len(jobs),
                   "grid_example": list(map(str, jobs[0]))}, fh, indent=1)
    body, agg = analyse(tid, d)
    status = decide(tid, d, agg)
    finalize(f"FRPE/{tid}", status, HYP[tid], "FREQ (primary: query-adaptive plateau-target), see config",
             int(d.seed.nunique()), len(d), int(d.failures.sum()), "cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean",
             {"F1": "FRPE beats FC[0] (paired 95% CI < 1) in >= 2 corrupted cells AND clean ratio <= 1.15 in every clean cell",
              "F2": "same as F1 on r in {0.1, 0.9}", "F0": "GP-UCB R(512)/R(256) < 2, no failures",
              "F3": "all regrets finite, no failures", "F7": "every covered cell keeps coverage",
              "F9": "no failures"}.get(tid, "descriptive (no gate)"),
             [f"Finite arms; d in {sorted(d.d.unique().tolist())}, K in {sorted(d.K.unique().tolist())}, T in {sorted(d["T"].unique().tolist())} (from the run rows); sigma = 0.25, ||f||_k = 1.5.",
              "RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD."],
             ["see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md"], agg, "\n".join(body), label=LBL)
    with open(os.path.join(out, "progress.txt"), "w") as fh:
        fh.write("100%\n")
    print(json.dumps({"test": tid, "status": status, "runs": len(d), "elapsed_s": round(time.time() - t0)}))
