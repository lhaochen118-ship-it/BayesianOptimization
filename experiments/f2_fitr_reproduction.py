"""F2 - FITR re-implementation audit vs Euclidean TR and lengthscale-scaled TR (TuRBO), matched budgets.

Usage: python experiments/f2_fitr_reproduction.py <shard_idx> <n_shards> <out_dir> [nproc]
"""
import csv, json, os, sys, time
from multiprocessing import Pool
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.objectives.benchmarks import make
from bo_research.frg_bo.trust_region import run_tr_bo

CFG = {"test_id": "F2", "version": "1.0", "benchmarks": ["hartmann6", "ackley20", "anisoquad20"],
       "methods": ["euclidean", "lengthscale", "fitr"], "T": 200, "seeds": list(range(10)),
       "noise_std": 0.0, "acquisition": "LogEI", "optimizer": {"restarts": 5, "raw_samples": 256},
       "init": "scrambled Sobol, n_init=min(20,max(5,2d+1))", "primary_metric": "simple regret at T (clean)",
       "deviations_from_paper": ["paper benchmarks (Mujoco, MOPTA, Rover, SVM, LassoDNA ...) replaced by synthetic ones",
                                 "exact autodiff Fisher diagonal instead of MC score estimate (same expectation)",
                                 "protocol n_init instead of paper's 30", "TR re-init at incumbent instead of full restart",
                                 "no official FITR code available; re-implemented from arXiv:2609.31107v3 text"]}


def one(args):
    bench, method, seed = args
    torch.set_num_threads(1)
    obj = make(bench)
    fopt = obj.optimum()
    def observe(x, t):
        f = float(obj.evaluate(x[None])[0])
        return f, {"clean_y": f}
    t0 = time.time()
    X, Y, rows, log = run_tr_bo(obj, method, CFG["T"], seed, observe)
    clean = torch.tensor([r["clean_y"] for r in rows])
    return {"benchmark": bench, "method": method, "seed": seed, "simple_regret": fopt - float(clean.max()),
            "cum_regret": float((fopt - clean).sum()), "seconds": time.time() - t0,
            "n_fit_failed": sum(e["event"] == "fit_failed" for e in log),
            "n_acq_failed": sum(e["event"] == "acqopt_failed" for e in log),
            "n_restarts": sum(bool(r.get("restart")) for r in rows),
            "traj": [fopt - float(clean[:i + 1].max()) for i in range(len(clean))]}


if __name__ == "__main__":
    shard, nsh, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    jobs = [(b, m, s) for s in CFG["seeds"] for b in CFG["benchmarks"] for m in CFG["methods"]]
    jobs = jobs[shard::nsh]
    os.makedirs(out, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(one, jobs, chunksize=1)
    json.dump({"config": CFG, "results": res}, open(os.path.join(out, f"F2_shard{shard}.json"), "w"))
