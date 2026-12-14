"""M3 - Oracle adaptation gap with a six-expert bank (beta x C).

Environment (frozen): d=2, true f = GP sample path from Matérn-nu via random Fourier features (4096 features),
nu in {1.5 ("beta=1"), 2.5 ("beta=2")}, lengthscale 0.2, unit variance; noise std 0.1;
oblivious random sparse corruption, C_true in {0, floor(T^(1/7)), floor(T^(1/4))}, additive +/-A, A=10.
Expert (beta, C): Matérn-nu kernel with nu=1.5 if beta=1 else 2.5, MLL hyperparameters refit every 10 steps,
trimming of the C observations with largest |standardised exact-LOO residual| before conditioning,
UCB (sqrt_beta=2) over 2048 random + 64 local candidates (same budget for every expert).
Aggregation (heuristic, NOT a regret theorem): w <- w * exp(eta * clip(r, -B, B)), r = predictive log-density
of the observed y at the queried x under the expert (REWARD: larger is better). eta=0.5, B=5.
The next query is the proposal of an expert sampled with probability w.
Strategies: oracle (true expert), adapt_beta (2 experts, true C), adapt_C (3 experts, true beta),
adapt_both (6 experts), fixed (nu=2.5, C=0).
Usage: python experiments/m3_adaptive_experts.py <shard> <nshards> <out> [nproc]
"""
import json, math, os, sys, time
from multiprocessing import Pool
import torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
torch.set_default_dtype(torch.float64)

CFG = {"test_id": "M3", "version": "1.0", "d": 2, "T": 100, "nus": [1.5, 2.5], "ls_true": 0.2, "noise_std": 0.1,
       "corr_magnitude": 10.0, "C_exponents": [0.0, 1 / 7, 1 / 4], "seeds": list(range(10)), "eta": 0.5, "B": 5.0,
       "refit_every": 10, "n_cand": 2048, "sqrt_beta": 2.0,
       "strategies": ["oracle", "adapt_beta", "adapt_C", "adapt_both", "fixed"],
       "score_convention": "reward = log predictive density (larger is better)",
       "primary_metric": "G_T = R_T(adaptive)/R_T(oracle), cumulative clean regret, paired seeds",
       "pass_rule": "median G_T(adapt_both) <= 1.25 across environments AND adapt_both beats fixed in median R_T in >= 4/6 environments"}
if os.environ.get("M3_CONFIRM") == "1":
    # W3-B confirmation: fresh seeds, adaptive (value-aware) corruption, best-fixed-expert-in-hindsight comparator.
    CFG.update({"test_id": "M3C", "seeds": list(range(200, 230)),
                "strategies": ["adapt_both"] + [f"single_{i}" for i in range(6)],
                "adversary": "adaptive_hide: sees x and f(x); while budget lasts, subtracts corr_magnitude from any "
                             "query whose clean value is >= the 0.9 quantile of f on a 301^2 grid (initial design not corrupted)",
                "single_order": "(1.5,0),(1.5,1),(1.5,3),(2.5,0),(2.5,1),(2.5,3); oracle = single with true (nu,C); fixed = single_3",
                "primary_metric": "G_T = R_T(adapt_both)/R_T(oracle) and H_T = R_T(adapt_both)/min_i R_T(single_i) (hindsight, per seed)",
                "pass_rule": "median over cells of median G_T(adapt_both) <= 1.25 AND adapt_both beats fixed (single_3) in median R_T in >= 4/6 cells; H_T reported"})


def rff_function(nu, ls, d, seed, m=4096):
    g = torch.Generator().manual_seed(seed)
    # Matérn spectral density: multivariate t with 2nu dof, scaled by 1/ls
    z = torch.randn(m, d, generator=g)
    # chi2 with 2nu dof (2nu in {3,5}) as a sum of squares of 2nu standard normals
    chi = (torch.randn(m, int(round(2 * nu)), generator=g) ** 2).sum(1)
    W = z / torch.sqrt(chi / (2 * nu))[:, None] / ls
    b = 2 * math.pi * torch.rand(m, generator=g)
    a = torch.randn(m, generator=g)
    def f(X):
        return math.sqrt(2.0 / m) * torch.cos(X @ W.T + b) @ a
    return f


def ref_optimum(f, d):
    g = torch.linspace(0, 1, 301)
    G = torch.stack(torch.meshgrid(g, g, indexing="ij"), -1).reshape(-1, 2)
    v = f(G)
    best = G[torch.topk(v, 20).indices]
    from scipy.optimize import minimize
    ref_optimum.q90 = float(torch.quantile(v, 0.9))
    vals = [float(v.max())]
    for x0 in best:
        r = minimize(lambda x: -float(f(torch.tensor(x)[None])[0]), x0.numpy(), bounds=[(0, 1)] * d, method="L-BFGS-B")
        vals.append(-r.fun)
    return max(vals)


class Expert:
    def __init__(self, nu, C, d, gen):
        self.nu, self.C, self.d, self.gen = nu, C, d, gen
        self.state = None

    def _model(self, X, Y, refit):
        from botorch.models import SingleTaskGP
        from botorch.fit import fit_gpytorch_mll
        from gpytorch.kernels import MaternKernel, ScaleKernel
        from gpytorch.mlls import ExactMarginalLogLikelihood
        m = SingleTaskGP(X, Y[:, None], covar_module=ScaleKernel(MaternKernel(nu=self.nu, ard_num_dims=self.d)))
        if refit or self.state is None:
            try:
                fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
            except Exception:
                pass
            self.state = {k: v.clone() for k, v in m.state_dict().items() if "train" not in k}
        else:
            m.load_state_dict(self.state, strict=False)
        m.eval()
        return m

    def fit(self, X, Y, refit):
        keep = torch.ones(len(Y), dtype=torch.bool)
        if self.C > 0 and len(Y) > self.C + 5:
            m = self._model(X, Y, refit)
            K = m.covar_module(X).to_dense() + m.likelihood.noise * torch.eye(len(Y))
            Kinv = torch.cholesky_inverse(torch.linalg.cholesky(K.detach()))
            mc = m.mean_module.constant.detach()
            # exact LOO (Established): residual alpha_i/[K^-1]_ii, var 1/[K^-1]_ii; computed in standardized space
            alpha = Kinv @ (Y - mc)
            z = (alpha / Kinv.diagonal()).abs() * Kinv.diagonal().sqrt()
            keep[torch.topk(z, self.C).indices] = False
        self.m = self._model(X[keep], Y[keep], refit)
        return self

    def propose(self, X, Y):
        Cd = torch.rand(2048, self.d, generator=self.gen)
        Cd = torch.cat([Cd, (X[torch.argmax(Y)] + 0.03 * torch.randn(64, self.d, generator=self.gen)).clamp(0, 1)])
        with torch.no_grad():
            p = self.m.posterior(Cd)
            acq = p.mean.reshape(-1) + CFG["sqrt_beta"] * p.variance.reshape(-1).sqrt()
        return Cd[torch.argmax(acq)]

    def logpred(self, x, y):
        with torch.no_grad():
            p = self.m.posterior(x[None], observation_noise=True)
            mu, v = float(p.mean), float(p.variance)
        return -0.5 * math.log(2 * math.pi * v) - 0.5 * (y - mu) ** 2 / v


def run(args):
    strat, nu_true, a, seed = args
    torch.set_num_threads(1)
    d, T = CFG["d"], CFG["T"]
    C_true = 0 if a == 0 else int(math.floor(T ** a))
    f = rff_function(nu_true, CFG["ls_true"], d, seed=1000 + seed + int(10 * nu_true))
    fstar = ref_optimum(f, d)
    gen = torch.Generator().manual_seed(seed)
    gpol = torch.Generator().manual_seed(seed + 99)
    adaptive = CFG.get("adversary", "").startswith("adaptive_hide")
    q90 = ref_optimum.q90
    corr_t = set() if adaptive else set(torch.randperm(T, generator=gen)[:C_true].tolist())
    used = 0
    Cs = sorted({0, int(math.floor(T ** (1 / 7))), int(math.floor(T ** (1 / 4)))})
    nus = {1: 1.5, 2: 2.5}
    beta_true = 1 if nu_true == 1.5 else 2
    if strat == "oracle":
        spec = [(nus[beta_true], C_true)]
    elif strat == "adapt_beta":
        spec = [(nus[b], C_true) for b in (1, 2)]
    elif strat == "adapt_C":
        spec = [(nus[beta_true], c) for c in Cs]
    elif strat.startswith("single_"):
        spec = [[(nus[b], c) for b in (1, 2) for c in Cs][int(strat.split("_")[1])]]
    elif strat == "adapt_both":
        spec = [(nus[b], c) for b in (1, 2) for c in Cs]
    else:
        spec = [(2.5, 0)]
    experts = [Expert(nu, c, d, gpol) for nu, c in spec]
    logw = torch.zeros(len(experts))
    from torch.quasirandom import SobolEngine
    n0 = min(20, max(5, 2 * d + 1))
    X = SobolEngine(d, scramble=True, seed=seed).draw(n0).double()
    clean = f(X)
    Y = clean + CFG["noise_std"] * torch.randn(n0, generator=gen)
    for i in range(n0):
        if i in corr_t:
            Y[i] += CFG["corr_magnitude"] * (1 if torch.rand((), generator=gen) < 0.5 else -1)
    wl = []
    t0 = time.time()
    for t in range(n0, T):
        refit = (t - n0) % CFG["refit_every"] == 0
        for e in experts:
            e.fit(X, Y, refit)
        w = torch.softmax(logw, 0)
        k = int(torch.multinomial(w, 1, generator=gpol))
        x = experts[k].propose(X, Y)
        fx = f(x[None])[0]
        y = fx + CFG["noise_std"] * torch.randn((), generator=gen)
        if t in corr_t:
            y = y + CFG["corr_magnitude"] * (1 if torch.rand((), generator=gen) < 0.5 else -1)
        if adaptive and used < C_true and float(fx) >= q90:
            y = y - CFG["corr_magnitude"]; used += 1
        for i, e in enumerate(experts):
            logw[i] += CFG["eta"] * max(-CFG["B"], min(CFG["B"], e.logpred(x, float(y))))
        X, Y, clean = torch.cat([X, x[None]]), torch.cat([Y, y[None]]), torch.cat([clean, fx[None]])
        wl.append(w.tolist())
    inst = fstar - clean
    return {"strategy": strat, "nu_true": nu_true, "a": a, "C_true": C_true, "seed": seed, "fstar": fstar,
            "cum_regret": float(inst.sum()), "simple_regret": float(fstar - clean.max()), "corruptions_used": used if adaptive else len(corr_t),
            "final_weights": torch.softmax(logw, 0).tolist(), "experts": spec, "seconds": time.time() - t0}


def safe(a):
    try:
        return run(a)
    except Exception as e:
        return {"strategy": a[0], "nu_true": a[1], "a": a[2], "seed": a[3], "failed": repr(e)[:300]}


def all_jobs():
    return [(s, nu, a, seed) for seed in CFG["seeds"] for nu in CFG["nus"] for a in CFG["C_exponents"] for s in CFG["strategies"]]


if __name__ == "__main__":
    shard, nsh, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs(out, exist_ok=True)
    with Pool(nproc) as p:
        res = p.map(safe, all_jobs()[shard::nsh], chunksize=1)
    json.dump({"config": CFG, "results": res}, open(os.path.join(out, f"{CFG['test_id']}_shard{shard}.json"), "w"), default=float)
