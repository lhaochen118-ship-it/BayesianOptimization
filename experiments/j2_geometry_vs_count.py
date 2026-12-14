"""J2 - Influence geometry vs corruption count (fixed hyperparameters, float64).

Equal count k and equal magnitude A for three corruption sets: high-leverage, low-leverage, correlated cluster.
Leverage_i = [H]_ii with H = K (K + s2 I)^{-1} (hat matrix of the clean GP smoother) — a design-only quantity.
Oracle influence I = sqrt(g^T S^{-1} g) computed with the true partition (analysis only).
Distortion: RMS and max of |mu_bad - mu_clean| and |var_bad - var_clean| on a common query grid.
Note: with fixed hyperparameters the posterior variance does not depend on y, so variance distortion is 0 by
construction (Established); we record it to make that explicit.
"""
import csv, json, math, os, sys
import numpy as np
import torch
from scipy import stats
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.core.gp import FixedGP, KernelParams, kernel
from bo_research.core.linalg import chol_solve, safe_cholesky
from bo_research.experiment_runner.artifacts import TestDir
from bo_research.jarbo.gaussian_conditioning import influence_decomposition

torch.set_default_dtype(torch.float64)
CFG = {"test_id": "J2", "version": "1.0", "dimensions": [1, 2, 6], "n_points": 40, "k_corrupt": 3,
       "magnitude": 100.0, "sign": "random +/- per point", "noise_var": 1e-2, "seeds": list(range(20)),
       "sets": ["high_leverage", "low_leverage", "correlated_cluster", "random"], "n_query": 2000,
       "primary_metric": "RMS posterior-mean distortion; Spearman(oracle influence, distortion) within equal-count sets",
       "pass_rule": "distortion differs materially between equal-count sets (median ratio high/low >= 2, paired Wilcoxon p<0.01) AND Spearman rho(I, RMS distortion) >= 0.7 pooled"}


def run():
    td = TestDir(CFG["test_id"]); td.write_config(CFG)
    rows = []
    for d in CFG["dimensions"]:
        kp = KernelParams(torch.full((d,), 0.25 * math.sqrt(d)), 1.0, "rbf")
        nv, n, k = CFG["noise_var"], CFG["n_points"], CFG["k_corrupt"]
        for seed in CFG["seeds"]:
            g = torch.Generator().manual_seed(31 * d + seed)
            X = torch.rand(n, d, generator=g)
            K = kernel(X, X, kp)
            f = torch.linalg.cholesky(K + 1e-10 * torch.eye(n)) @ torch.randn(n, generator=g)
            y = f + math.sqrt(nv) * torch.randn(n, generator=g)
            L = safe_cholesky(K + nv * torch.eye(n))
            lev = (K * chol_solve(L, torch.eye(n))).sum(1)  # diag(K (K+s2I)^-1) (symmetric)
            order = torch.argsort(lev)
            seed_pt = int(torch.randint(n, (1,), generator=g))
            corr = K[seed_pt]
            sets = {"high_leverage": order[-k:], "low_leverage": order[:k],
                    "correlated_cluster": torch.argsort(corr, descending=True)[:k],
                    "random": torch.randperm(n, generator=g)[:k]}
            signs = torch.where(torch.rand(k, generator=g) < 0.5, -1.0, 1.0)
            Xq = torch.rand(CFG["n_query"], d, generator=g)
            gp0 = FixedGP(X, y, kp, nv)
            mu0, v0 = gp0.mean(Xq), gp0.var(Xq)
            for name, idx in sets.items():
                yb = y.clone(); yb[idx] += CFG["magnitude"] * signs
                mask = torch.zeros(n, dtype=torch.bool); mask[idx] = True
                gpb = FixedGP(X, yb, kp, nv)
                dm = gpb.mean(Xq) - mu0
                r = influence_decomposition(X, yb, mask, Xq, kp, nv)
                rows.append({"d": d, "seed": seed, "set": name, "count": k, "mean_leverage": float(lev[idx].mean()),
                             "rms_mean_distortion": float(dm.pow(2).mean().sqrt()), "max_mean_distortion": float(dm.abs().max()),
                             "max_var_distortion": float((gpb.var(Xq) - v0).abs().max()),
                             "oracle_influence": float(r["influence"]),
                             "mean_geometric_factor": float(r["geometric_factor"].mean())})
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    import pandas as pd
    df = pd.DataFrame(rows)
    agg = {"total_runs": len(df), "by_set": df.groupby("set")[["rms_mean_distortion", "oracle_influence", "mean_leverage"]].median().to_dict()}
    piv = df.pivot_table(index=["d", "seed"], columns="set", values="rms_mean_distortion")
    ratio = piv["high_leverage"] / piv["low_leverage"]
    agg["median_ratio_high_over_low"] = float(ratio.median())
    agg["ratio_ci95_bootstrap"] = [float(np.percentile([np.median(np.random.default_rng(b).choice(ratio.values, len(ratio))) for b in range(2000)], q)) for q in (2.5, 97.5)]
    agg["wilcoxon_p_high_vs_low"] = float(stats.wilcoxon(piv["high_leverage"], piv["low_leverage"]).pvalue)
    agg["cluster_over_random_median_ratio"] = float((piv["correlated_cluster"] / piv["random"]).median())
    rho = stats.spearmanr(df.oracle_influence, df.rms_mean_distortion)
    agg["spearman_influence_vs_rms"] = float(rho.statistic)
    # count-only proxy: count is constant (=k) so it cannot explain any variance; contrast with influence*geometry
    df["I_times_geo"] = df.oracle_influence * df.mean_geometric_factor
    agg["spearman_I_times_geo_vs_rms"] = float(stats.spearmanr(df.I_times_geo, df.rms_mean_distortion).statistic)
    agg["within_dim_spearman_influence"] = {int(dd): float(stats.spearmanr(s.oracle_influence, s.rms_mean_distortion).statistic) for dd, s in df.groupby("d")}
    agg["within_dim_spearman_I_times_geo"] = {int(dd): float(stats.spearmanr(s.oracle_influence * s.mean_geometric_factor, s.rms_mean_distortion).statistic) for dd, s in df.groupby("d")}
    agg["max_var_distortion"] = float(df.max_var_distortion.max())
    agg["distortion_cv_equal_count"] = float((df.rms_mean_distortion.std() / df.rms_mean_distortion.mean()))
    td.write_json("aggregate_results.json", agg)
    td.write_json("numerical_diagnostics.json", {"note": "fixed hyperparameters; Cholesky solves"})
    td.write_manifest(0, notes=["CPU local container"])
    return agg


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "J2R":
        # Pre-registered confirmatory re-test on FRESH seeds after the J2 finding (decided before running):
        CFG.update({"test_id": "J2R", "seeds": list(range(100, 120)),
                    "primary_metric": "Spearman(I * mean geometric factor, RMS mean distortion), pooled",
                    "pass_rule": "rho(I*geo, RMS) >= 0.7 pooled AND >= 0.5 within every dimension; rho(I, RMS) reported (J2 found it negative)"})
    print(json.dumps(run(), default=float))
