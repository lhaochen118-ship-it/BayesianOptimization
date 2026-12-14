"""J4-R - Pointwise influence certificate: coverage and sharpness (redesign after J2).

Derived (this project): with U the clean set and fixed hyperparameters,
  f(x) - mu_full(x) = [f(x) - mu_U(x)] - Δμ(x),  |Δμ(x)| <= I * geo(x)   (J1)
so if |f - mu_U| <= sqrt(beta) sigma_U(x) then |f - mu_full| <= sqrt(beta) sigma_U(x) + I*geo(x).
Candidate bands (all centred as stated, sqrt(beta)=2 ~ 95% nominal):
  gp_ucb        : mu_full ± 2 sigma_full                          (standard GP on all data)
  rcgp          : mu_R ± 2 sigma_R                                 (upstream RCGP posterior)
  count_infl    : mu_full ± (2 + C_hat) sigma_full                 (count-based inflation, C_hat from RCGP)
  scalar_jarbo  : mu_full ± (2 + I_hat) sigma_full                 (ORIGINAL JARBO form; reference only)
  pointwise     : mu_full ± (2 sigma_Uhat(x) + I_hat geo_hat(x))   (REDESIGN; observable)
  trimmed       : mu_Uhat ± 2 sigma_Uhat                           (drop RCGP-flagged points; natural competitor)
  oracle_pw     : mu_full ± (2 sigma_U(x) + I geo(x))              (ORACLE, diagnostic only)
Usage: RCGP_ROOT=.. PYTHONPATH=src <rcgp-venv-python> experiments/j4r_pointwise_certificate.py <out> [nproc]
"""
import json, math, os, sys
from multiprocessing import Pool
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from j3_observable_influence import gp_fit, hyper  # noqa: E402
torch.set_default_dtype(torch.float64)

CFG = {"test_id": "J4R", "version": "1.0", "dimensions": [1, 2, 6], "n_points": 40, "noise_std": 0.1,
       "budgets": [0, 2, 4], "magnitudes": [10.0, 100.0], "regimes": ["random_sparse", "leverage_targeted"],
       "seeds": list(range(200, 220)), "sqrt_beta": 2.0, "n_eval": 1000,
       "methods": ["gp_ucb", "rcgp", "count_infl", "scalar_jarbo", "pointwise", "trimmed", "oracle_pw"],
       "primary_metric": "coverage of f on eval grid (per run) and mean width",
       "pass_rule": "pointwise: median coverage >= 0.93 in every (d, corrupted) cell AND median width <= count_infl width AND <= 1.5x oracle_pw width; comparison to trimmed reported"}


def one(args):
    d, C, A, regime, seed = args
    torch.set_num_threads(1)
    from bo_research.core.gp import FixedGP, KernelParams, kernel
    from bo_research.jarbo.gaussian_conditioning import influence_decomposition
    from bo_research.baselines.rcgp_adapter import fit_rcgp, rcgp_outliers, posterior_mean_var
    g = torch.Generator().manual_seed(hash((d, seed, "j4r")) % 2**31)
    n = CFG["n_points"]
    kp0 = KernelParams(torch.full((d,), 0.25 * math.sqrt(d)), 1.0, "rbf")
    Xe = torch.rand(CFG["n_eval"], d, generator=g)
    X = torch.rand(n, d, generator=g)
    Z = torch.cat([X, Xe])
    fz = torch.linalg.cholesky(kernel(Z, Z, kp0) + 1e-8 * torch.eye(len(Z))) @ torch.randn(len(Z), generator=g)
    f, fe = fz[:n], fz[n:]
    y = f + CFG["noise_std"] * torch.randn(n, generator=g)
    mask = torch.zeros(n, dtype=torch.bool)
    if C > 0:
        if regime == "random_sparse":
            idx = torch.randperm(n, generator=g)[:C]
        else:
            K = kernel(X, X, kp0)
            idx = torch.argsort(torch.linalg.solve(K + 0.01 * torch.eye(n), K).diagonal())[-C:]
        mask[idx] = True
        y = y.clone(); y[idx] += A * torch.where(torch.rand(C, generator=g) < 0.5, -1.0, 1.0)
    sb = CFG["sqrt_beta"]
    bands = {}
    mF, _ = gp_fit(X, y); kpF, nvF, mcF = hyper(mF)
    gF = FixedGP(X, y, kpF, nvF, mcF); muF, sF = gF.mean(Xe), gF.var(Xe).sqrt()
    bands["gp_ucb"] = (muF, sb * sF)
    rc = fit_rcgp(X, y); muR, vR = posterior_mean_var(rc, Xe)
    bands["rcgp"] = (muR, sb * vR.sqrt())
    sus = rcgp_outliers(rc).bool()
    Chat = int(sus.sum())
    bands["count_infl"] = (muF, (sb + Chat) * sF)

    def pieces(m_sus, fitmask):
        """hyperparameters fitted on the (estimated) clean set; return mu_U, sigma_U, I, geo on Xe."""
        mU, _ = gp_fit(X[~fitmask], y[~fitmask]); kp, nv, mc = hyper(mU)
        gU = FixedGP(X[~fitmask], y[~fitmask], kp, nv, mc)
        muU, sU = gU.mean(Xe), gU.var(Xe).sqrt()
        if m_sus.sum() == 0:
            return muU, sU, 0.0, torch.zeros(len(Xe)), (kp, nv, mc)
        r = influence_decomposition(X, y, m_sus, Xe, kp, nv, mc)
        return muU, sU, float(r["influence"]), r["geometric_factor"], (kp, nv, mc)

    ok_hat = 0 < Chat < n - 5
    if ok_hat:
        muU, sU, Ih, geoh, hp = pieces(sus, sus)
        gFh = FixedGP(X, y, *hp)  # full-data mean with the SAME hyperparameters as the decomposition
        mu_full_h = gFh.mean(Xe)
        bands["pointwise"] = (mu_full_h, sb * sU + Ih * geoh)
        bands["scalar_jarbo"] = (muF, (sb + Ih) * sF)
        bands["trimmed"] = (muU, sb * sU)
    else:
        bands["pointwise"] = bands["gp_ucb"]; bands["scalar_jarbo"] = bands["gp_ucb"]; bands["trimmed"] = bands["gp_ucb"]
    if C > 0:
        muU, sU, I, geo, hp = pieces(mask, mask)
        bands["oracle_pw"] = (FixedGP(X, y, *hp).mean(Xe), sb * sU + I * geo)
    else:
        bands["oracle_pw"] = bands["gp_ucb"]
    out = {"d": d, "C": C, "A": A, "regime": regime, "seed": seed, "C_hat": Chat, "ok_hat": ok_hat}
    for k, (m, w) in bands.items():
        out[f"{k}_cov"] = float(((fe - m).abs() <= w).double().mean())
        out[f"{k}_width"] = float((2 * w).mean())
    return out


def safe(a):
    try:
        return one(a)
    except Exception as e:
        return {"d": a[0], "C": a[1], "A": a[2], "regime": a[3], "seed": a[4], "failed": repr(e)[:300]}


if __name__ == "__main__":
    out = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    jobs = []
    for d in CFG["dimensions"]:
        for seed in CFG["seeds"]:
            jobs.append((d, 0, 0.0, "random_sparse", seed))
            for reg in CFG["regimes"]:
                for C in CFG["budgets"][1:]:
                    for A in CFG["magnitudes"]:
                        jobs.append((d, C, A, reg, seed))
    os.makedirs(out, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(safe, jobs, chunksize=1)
    json.dump({"config": CFG, "results": res}, open(os.path.join(out, "J4R.json"), "w"), default=float)
