"""J1 - Exact influence decomposition verification (float64, fixed hyperparameters)."""
import csv
import math
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bo_research.core.gp import KernelParams, kernel  # noqa: E402
from bo_research.core.linalg import JitterLog, cond_number  # noqa: E402
from bo_research.experiment_runner.artifacts import TestDir  # noqa: E402
from bo_research.jarbo.gaussian_conditioning import influence_decomposition  # noqa: E402

torch.set_default_dtype(torch.float64)

CFG = {
    "test_id": "J1", "version": "1.0", "dtype": "float64", "fixed_hyperparameters": True,
    "dimensions": [1, 2, 6, 10], "corrupted_points": [1, 2, 3, 4], "seeds": list(range(20)),
    "n_points": 30, "n_query": 1000, "kernel": "rbf", "outputscale": 1.0,
    "lengthscale_rule": "0.25*sqrt(d) (isotropic)", "noise_regimes": {"well": 1e-2, "ill": 1e-8},
    "corruption_magnitudes": [10.0, 100.0], "identity_tolerance": 1e-7, "bound_tolerance": 1e-8,
    "well_conditioned_threshold_condK": 1e8,
    "primary_metric": "max identity error over well-conditioned cases",
    "pass_rule": "all well-conditioned cases identity_error<1e-7 and bound_violation<1e-8",
}


def run():
    td = TestDir("J1")
    td.write_config(CFG)
    rows, log = [], JitterLog()
    for d, nc in zip(CFG["dimensions"], CFG["corrupted_points"]):
        kp = KernelParams(lengthscale=torch.full((d,), 0.25 * math.sqrt(d)), outputscale=1.0, kind="rbf")
        for regime, nv in CFG["noise_regimes"].items():
            for A in CFG["corruption_magnitudes"]:
                for seed in CFG["seeds"]:
                    g = torch.Generator().manual_seed(1000 * d + seed)
                    n = CFG["n_points"]
                    X = torch.rand(n, d, generator=g)
                    Kx = kernel(X, X, kp) + 1e-10 * torch.eye(n)
                    f = torch.linalg.cholesky(Kx) @ torch.randn(n, generator=g)
                    y = f + math.sqrt(nv) * torch.randn(n, generator=g)
                    mask = torch.zeros(n, dtype=torch.bool)
                    idx = torch.randperm(n, generator=g)[:nc]
                    mask[idx] = True
                    signs = torch.where(torch.rand(nc, generator=g) < 0.5, -1.0, 1.0)
                    y = y.clone()
                    y[idx] += A * signs
                    Xq = torch.linspace(0, 1, CFG["n_query"]).unsqueeze(-1) if d == 1 else torch.rand(CFG["n_query"], d, generator=g)
                    try:
                        r = influence_decomposition(X, y, mask, Xq, kp, nv, 0.0, log)
                        err = (r["delta_actual"] - r["delta_pred"]).abs()
                        viol = (r["delta_actual"].abs() - r["bound"]).clamp_min(0)
                        condK = cond_number(kernel(X, X, kp) + nv * torch.eye(n))
                        rows.append({
                            "d": d, "n_corrupt": nc, "noise_regime": regime, "noise_var": nv, "magnitude": A,
                            "seed": seed, "identity_error_abs": float(err.max()),
                            "identity_error_rel": float(err.max() / r["delta_actual"].abs().max().clamp_min(1e-300)),
                            "bound_violation": float(viol.max()),
                            "bound_tightness_max": float((r["delta_actual"].abs() / r["bound"].clamp_min(1e-300)).max()),
                            "influence": float(r["influence"]), "max_abs_delta": float(r["delta_actual"].abs().max()),
                            "condK": condK, "condS": cond_number(r["S"]),
                            "well_conditioned": condK < CFG["well_conditioned_threshold_condK"], "failed": False,
                        })
                    except Exception as e:  # never silently drop
                        rows.append({"d": d, "n_corrupt": nc, "noise_regime": regime, "noise_var": nv,
                                     "magnitude": A, "seed": seed, "failed": True, "error": repr(e)})
    keys = sorted({k for r in rows for k in r})
    with open(td.path("raw_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

    ok = [r for r in rows if not r["failed"]]
    well = [r for r in ok if r["well_conditioned"]]
    ill = [r for r in ok if not r["well_conditioned"]]
    agg = {"total_runs": len(rows), "failed_runs": len(rows) - len(ok),
           "n_well": len(well), "n_ill": len(ill),
           "well_max_identity_error_abs": max(r["identity_error_abs"] for r in well),
           "well_max_bound_violation": max(r["bound_violation"] for r in well),
           "ill_max_identity_error_abs": max((r["identity_error_abs"] for r in ill), default=None),
           "ill_max_identity_error_rel": max((r["identity_error_rel"] for r in ill), default=None),
           "ill_max_bound_violation": max((r["bound_violation"] for r in ill), default=None),
           "max_bound_tightness": max(r["bound_tightness_max"] for r in ok),
           "by_dim": {}}
    for d in CFG["dimensions"]:
        sub = [r for r in well if r["d"] == d]
        agg["by_dim"][d] = {"n": len(sub), "max_err": max(r["identity_error_abs"] for r in sub),
                            "median_err": float(np.median([r["identity_error_abs"] for r in sub])),
                            "max_viol": max(r["bound_violation"] for r in sub),
                            "median_tightness": float(np.median([r["bound_tightness_max"] for r in sub]))}
    td.write_json("aggregate_results.json", agg)
    td.write_json("numerical_diagnostics.json", {"jitter_events": log.events[:200], "n_jitter_events": len(log.events),
                                                  "max_condK_well": max(r["condK"] for r in well),
                                                  "max_condK_ill": max((r["condK"] for r in ill), default=None)})
    passed = (agg["well_max_identity_error_abs"] < CFG["identity_tolerance"]
              and agg["well_max_bound_violation"] < CFG["bound_tolerance"] and agg["failed_runs"] == 0)
    td.write_manifest(0, notes=["CPU local container"])
    return td, agg, passed


if __name__ == "__main__":
    td, agg, passed = run()
    import json
    print(json.dumps({k: v for k, v in agg.items() if k != "by_dim"}, default=float))
    print("PASS" if passed else "FAIL")
