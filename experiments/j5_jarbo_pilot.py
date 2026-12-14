"""J5 pilot - sequential JARBO vs robust baselines (5 pilot seeds, T=100).
Run in the upstream RCGP env. Usage: <py> experiments/j5_jarbo_pilot.py <shard> <nshards> <out> [nproc]
"""
import json, math, os, sys, time
from multiprocessing import Pool
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
torch.set_default_dtype(torch.float64)
CFG = {"test_id": "J5", "version": "1.0-pilot", "T": 100, "seeds": list(range(5)), "lambda_I": 1.0,
       "noise_std_rel": 0.1, "magnitude_rel": 10.0, "budget_rule": "C = floor(T^(1/3)) = 4",
       "scale_rule": "noise and magnitude relative to std of f over 4096 Sobol points", "adaptive_radius": "0.2*sqrt(d)",
       "settings": {"J5-A": ["forrester", "clean"], "J5-B": ["forrester", "random"], "J5-C": ["branin", "random"],
                    "J5-D": ["branin", "adaptive"], "J5-E": ["hartmann6", "adaptive"], "J5-F": ["ackley10", "random"]},
       "methods": ["gp_ucb", "rcgp_ucb", "rcgp_adaptive", "a2rcgp", "jarbo_oracle_clean", "jarbo_oracle_rcgp",
                   "jarbo_loo", "jarbo_rw", "jarbo_count", "jarbo_pw", "trimmed_ucb"],
       "primary_metric": "median cumulative clean regret at T, paired seeds",
       "pass_rule": "a deployable JARBO variant improves median cumulative regret by >=10% over the best of (rcgp_ucb, rcgp_adaptive, a2rcgp) in >=2 settings, paired bootstrap CI excluding 0, and clean-setting regret within 10% of gp_ucb"}


def one(args):
    setting, method, seed = args
    torch.set_num_threads(1)
    from torch.quasirandom import SobolEngine
    from bo_research.objectives.benchmarks import make, argmax_points
    from bo_research.corruption.processes import Clean, RandomSparse, AdaptiveHide
    from bo_research.jarbo.policy import run_sequential
    from bo_research.baselines.rcgp_adapter import fit_rcgp, rcgp_outliers
    bench, reg = CFG["settings"][setting]
    obj = make(bench); T = CFG["T"]
    sd = float(obj.evaluate(SobolEngine(obj.d, scramble=True, seed=0).draw(4096).double()).std())
    ns, A, C = CFG["noise_std_rel"] * sd, CFG["magnitude_rel"] * sd, int(math.floor(T ** (1 / 3)))
    if reg == "clean":
        cp = Clean(T, ns, seed)
    elif reg == "random":
        cp = RandomSparse(T, ns, seed, C, A)
    else:
        xs = argmax_points(obj)[0]
        cp = AdaptiveHide(T, ns, seed, C, A, xs, 0.2 * math.sqrt(obj.d))
    t0 = time.time()
    rows, log = run_sequential(obj, method, T, seed, cp, lam=CFG["lambda_I"], fit_rcgp=fit_rcgp, outliers=rcgp_outliers)
    fopt = obj.optimum()
    clean = torch.tensor([r["clean_y"] for r in rows])
    return {"setting": setting, "bench": bench, "regime": reg, "method": method, "seed": seed,
            "oracle": method.startswith("jarbo_oracle"), "cum_regret": float((fopt - clean).sum()),
            "simple_regret": float(fopt - clean.max()), "n_corrupted": int(sum(bool(r.get("corrupted")) for r in rows)),
            "n_failed_steps": sum(e["event"] == "step_failed" for e in log), "n_fit_failed": sum(e["event"] == "fit_failed" for e in log),
            "seconds": time.time() - t0, "median_I_hat": float(torch.tensor([r.get("I_hat", float("nan")) for r in rows]).nanmedian()),
            "inst_regret": (fopt - clean).tolist(), "errors": [e for e in log if e["event"] == "step_failed"][:3]}


def safe(a):
    try:
        return one(a)
    except Exception as e:
        return {"setting": a[0], "method": a[1], "seed": a[2], "failed": repr(e)[:300]}


def all_jobs():
    return [(s, m, seed) for seed in CFG["seeds"] for s in CFG["settings"] for m in CFG["methods"]]


if __name__ == "__main__":
    shard, nsh, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs(out, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(safe, all_jobs()[shard::nsh], chunksize=1)
    json.dump({"config": CFG, "results": res}, open(os.path.join(out, f"J5_shard{shard}.json"), "w"), default=float)
