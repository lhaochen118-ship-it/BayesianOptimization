"""F3 - Fisher geometry under corruption: standard GP vs RCGP (upstream config), with clean-model controls.

Run in the upstream RCGP env: RCGP_ROOT=<rcgp> PYTHONPATH=src <rcgp>/.venv/bin/python experiments/f3_geometry_corruption.py <shard> <nsh> <out> [nproc]
Distortions (same query points):
  GP   : D(G[gp_corrupt],   G[gp_clean])
  RCGP : D(G[rcgp_corrupt], G[rcgp_clean])     (same model class -> isolates corruption effect)
  RCGPvsTruthGP : D(G[rcgp_corrupt], G[gp_clean])
Also FITR box-weight distortion ||log w_corrupt - log w_clean||_inf (damped diagonal, FITR eq.12),
to check whether apparent stability is produced by damping.
"""
import json, math, os, sys, time
from multiprocessing import Pool
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
torch.set_default_dtype(torch.float64)

CFG = {"test_id": "F3", "version": "1.0", "benchmarks": ["branin", "hartmann6", "anisoquad10"],
       "n_rule": "10*d+10 scrambled Sobol points", "noise_std_rel": 0.05, "budgets": [2, 4, 8],
       "magnitudes_rel": [10.0, 100.0], "magnitude_unit": "std of clean f over design", "seeds": list(range(10)),
       "n_query": 48, "query_design": "Sobol + incumbent", "models": ["gp (BoTorch MLL, Standardize)", "rcgp (upstream forrester config)"],
       "primary_metric": "median relative Frobenius distortion D_G, paired RCGP vs GP per (bench, C, A) cell",
       "pass_rule": "RCGP median D_G < GP median D_G with paired Wilcoxon p<0.01 in >= 9 of 18 cells, and RCGP-vs-clean-GP distortion also lower than GP in those cells"}


def one(args):
    bench, C, A, seed = args
    torch.set_num_threads(1)
    from torch.quasirandom import SobolEngine
    from bo_research.objectives.benchmarks import make
    from bo_research.baselines.rcgp_adapter import fit_rcgp, fit_standard_gp
    from bo_research.frg_bo.fisher_metric import fisher_metric_model, metric_distortion
    obj = make(bench); d = obj.d; n = 10 * d + 10
    X = SobolEngine(d, scramble=True, seed=seed).draw(n).double()
    f = obj.evaluate(X); sd = float(f.std())
    g = torch.Generator().manual_seed(seed * 7 + C)
    y = f + CFG["noise_std_rel"] * sd * torch.randn(n, generator=g)
    idx = torch.randperm(n, generator=g)[:C]
    yc = y.clone(); yc[idx] += A * sd * torch.where(torch.rand(C, generator=g) < 0.5, -1.0, 1.0)
    t0 = time.time()
    if os.environ.get("F3_ROBUST_SCALE") == "1":
        # F3-R redesign: robust outcome scaling (median / 1.4826*MAD) computed from the OBSERVED data only,
        # then upstream RCGP with standardize=False (adapter-level change; upstream code untouched).
        def rs(v):
            med = v.median(); mad = 1.4826 * (v - med).abs().median()
            return (v - med) / mad
        models = {"gp_clean": fit_standard_gp(X, y), "gp_corrupt": fit_standard_gp(X, yc),
                  "rcgp_clean": fit_rcgp(X, rs(y), standardize=False), "rcgp_corrupt": fit_rcgp(X, rs(yc), standardize=False)}
    else:
        models = {"gp_clean": fit_standard_gp(X, y), "gp_corrupt": fit_standard_gp(X, yc),
                  "rcgp_clean": fit_rcgp(X, y), "rcgp_corrupt": fit_rcgp(X, yc)}
    Q = torch.cat([SobolEngine(d, scramble=True, seed=1000 + seed).draw(CFG["n_query"]).double(), X[torch.argmax(y)][None]])
    acc = {k: [] for k in ["gp", "rcgp", "rcgp_vs_gpclean", "gp_l", "rcgp_l", "gp_ang", "rcgp_ang", "gp_w", "rcgp_w", "rank_rcgp", "trace_ratio_rcgp_gp_clean", "tr_ratio_gp", "tr_ratio_rcgp"]}
    def wlog(G):
        dg = G.diagonal(); w = (dg + dg.mean() + 1e-12).rsqrt(); w = w / w.prod() ** (1 / d); return w.log()
    for x in Q:
        G = {k: fisher_metric_model(m, x)[0] for k, m in models.items()}
        a = metric_distortion(G["gp_clean"], G["gp_corrupt"]); b = metric_distortion(G["rcgp_clean"], G["rcgp_corrupt"])
        acc["gp"].append(a[0]); acc["gp_l"].append(a[1]); acc["gp_ang"].append(a[2])
        acc["rcgp"].append(b[0]); acc["rcgp_l"].append(b[1]); acc["rcgp_ang"].append(b[2])
        acc["rcgp_vs_gpclean"].append(metric_distortion(G["gp_clean"], G["rcgp_corrupt"])[0])
        acc["gp_w"].append(float((wlog(G["gp_corrupt"]) - wlog(G["gp_clean"])).abs().max()))
        acc["rcgp_w"].append(float((wlog(G["rcgp_corrupt"]) - wlog(G["rcgp_clean"])).abs().max()))
        ev = torch.linalg.eigvalsh(G["rcgp_corrupt"]); acc["rank_rcgp"].append(int((ev > 1e-10 * ev.max()).sum()))
        acc["tr_ratio_gp"].append(float(G["gp_corrupt"].trace() / (G["gp_clean"].trace() + 1e-300)))
        acc["tr_ratio_rcgp"].append(float(G["rcgp_corrupt"].trace() / (G["rcgp_clean"].trace() + 1e-300)))
        acc["trace_ratio_rcgp_gp_clean"].append(float(G["rcgp_clean"].trace() / (G["gp_clean"].trace() + 1e-300)))
    fq = obj.evaluate(Q)
    rmse = {}
    for k, m in models.items():
        with torch.no_grad():
            mq = m.posterior(Q).mean.reshape(-1)
            if os.environ.get("F3_ROBUST_SCALE") == "1" and k.startswith("rcgp"):
                v = y if k == "rcgp_clean" else yc
                med = v.median(); mad = 1.4826 * (v - med).abs().median(); mq = mq * mad + med
            rmse[f"rmse_rel_{k}"] = float((mq - fq).pow(2).mean().sqrt() / sd)
    med = lambda v: float(torch.tensor(v, dtype=torch.float64).median())
    return {"bench": bench, "C": C, "A": A, "seed": seed, "d": d, "seconds": time.time() - t0,
            **rmse, **{f"med_{k}": med(v) for k, v in acc.items()}}


def safe_one(a):
    try:
        return one(a)
    except Exception as e:
        return {"bench": a[0], "C": a[1], "A": a[2], "seed": a[3], "failed": repr(e)[:300]}


def all_jobs():
    return [(b, C, A, s) for s in CFG["seeds"] for b in CFG["benchmarks"] for C in CFG["budgets"] for A in CFG["magnitudes_rel"]]


if __name__ == "__main__":
    shard, nsh, outdir = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs(outdir, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(safe_one, all_jobs()[shard::nsh], chunksize=1)
    if os.environ.get("F3_ROBUST_SCALE") == "1":
        CFG.update({"test_id": "F3R", "redesign": "robust outcome scaling (median/MAD) before RCGP, standardize=False"})
    json.dump({"config": CFG, "results": res}, open(os.path.join(outdir, f"F3_shard{shard}.json"), "w"), default=float)
