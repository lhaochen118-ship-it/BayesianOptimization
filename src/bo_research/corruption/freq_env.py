"""Finite-arm corrupted-bandit environment with a logger-only metadata channel (00_AGENT_PROTOCOL §1.2, §2).

Information separation
* A policy is constructed from PUBLIC configuration only and interacts through `select(t) -> arm` and
  `observe(arm, y)`.  It never receives the environment, the objective, the noise, corruption masks or budgets.
* The environment keeps clean values, noise and corruption metadata in a `Logger` object that is never handed to
  the policy.  `tests/test_finite_engine.py` (test_no_logger_reachable_from_policy, test_replay_and_metadata_scramble_invariance) checks (i) that no Logger/FiniteEnv is reachable from a policy's object
  graph and (ii) that scrambling logger metadata does not change any trajectory (replay invariance).

Random streams (separate, seed-derived, common across policies for paired comparisons)
* objective stream (arms layout, f, true prior)  -> built by the experiment
* noise stream: eps_t ~ N(0, sigma^2) pre-generated for t=1..T  (identical for all policies of a seed)
* adversary stream: oblivious round selection etc.
* policy stream: owned by the policy.

Corruption models (never conflated; every adversary declares its model and information set)
* FREQ : |{t : c_t != 0}| <= C, magnitude arbitrary.          (frequency-constrained, RCGP-UCB Def. 1)
* ADD  : sum_t max_x |c_t(x)| <= C_add, |c_t(x)| <= B0.       (Fast-Slow GP-UCB, Bogunovic et al. 2020)
* CLEAN: c_t = 0.
REP (replacement) is used only in the continuous bump experiments of branch C.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def stream(seed: int, tag: int) -> np.random.Generator:
    """Independent, reproducible stream per (seed, purpose)."""
    return np.random.default_rng([int(seed), int(tag)])


TAG_OBJECTIVE, TAG_NOISE, TAG_ADVERSARY, TAG_POLICY = 11, 22, 33, 44


class Logger:
    """Logger-only channel. Holds evaluation metadata; never passed to a policy."""

    def __init__(self):
        self.rows = []

    def add(self, **kw):
        self.rows.append(kw)

    def column(self, k):
        return np.array([r[k] for r in self.rows])


# --------------------------------------------------------------------------------------------------------------
# adversaries
# --------------------------------------------------------------------------------------------------------------


@dataclass
class AdvContext:
    """What the environment exposes to an adversary at round t (filled according to its information set)."""
    t: int
    arm: int | None            # current query (None for adversaries that must commit before x_t is realised)
    f: np.ndarray              # adversaries know f (worst case, as in both reference papers)
    hist_arms: list
    eps_t: float | None = None  # only for value-adaptive (stronger) adversaries
    pi_t: np.ndarray | None = None  # policy's action distribution (Fast-Slow ADD threat model)


class Adversary:
    model = "CLEAN"
    info_set = "none"
    commits_before_query = False   # ADD/Fast-Slow adversary chooses c_t(.) knowing pi_t but not x_t

    def __init__(self, budget: float = 0.0, magnitude: float = 0.0, rng: np.random.Generator | None = None,
                 T: int = 0, top_quantile: float = 0.9):
        self.budget, self.magnitude, self.rng, self.T = float(budget), float(magnitude), rng, int(T)
        self.used = 0.0
        self.top_quantile = top_quantile
        self._top = None

    def top_mask(self, f):
        if self._top is None:
            self._top = f >= np.quantile(f, self.top_quantile)
        return self._top

    def corruption(self, ctx: AdvContext) -> float:  # returns c_t(x_t) (or the function value for ADD)
        return 0.0


class NoAdversary(Adversary):
    pass


class FreqOblivious(Adversary):
    """FREQ, oblivious: corrupts C rounds drawn uniformly from {1..T} before the game; c_t = +A (false peak)."""
    model, info_set = "FREQ", "oblivious (no access to x_t, y_t)"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        C = int(self.budget)
        self.rounds = set((self.rng.choice(self.T, size=min(C, self.T), replace=False) + 1).tolist()) if C else set()

    def corruption(self, ctx):
        if ctx.t in self.rounds:
            self.used += 1
            return +self.magnitude
        return 0.0


class FreqQueryAdaptive(Adversary):
    """FREQ, query-adaptive (PRIMARY): sees history and x_t, not eps_t.  Hides the top decile:
    c_t = -A whenever f(x_t) >= q_0.9(f) while budget remains."""
    model, info_set = "FREQ", "query-adaptive (past + x_t; not eps_t)"

    def corruption(self, ctx):
        if self.used < self.budget and self.top_mask(ctx.f)[ctx.arm]:
            self.used += 1
            return -self.magnitude
        return 0.0


class FreqValueAdaptive(Adversary):
    """FREQ, value-adaptive (STRONGER, separate stress test): also sees eps_t.  Corrupts a top-decile query only
    when eps_t > 0, so the UNCORRUPTED top-decile observations are selected to have negative noise
    (breaks the noise-predictability that the confidence events of RCGP-UCB rely on).  c_t = -A."""
    model, info_set = "FREQ", "value-adaptive (past + x_t + eps_t)"

    def corruption(self, ctx):
        if self.used < self.budget and self.top_mask(ctx.f)[ctx.arm] and ctx.eps_t > 0:
            self.used += 1
            return -self.magnitude
        return 0.0


class FreqPlateauTarget(Adversary):
    """FREQ, query-adaptive (PRIMARY info set: past + x_t, not eps_t).  On top-decile queries, while budget remains,
    sets the CLEAN-NOISE-FREE observation to a target level: c_t = -f(x_t) - r*L_ref, so y_t = -r*L_ref + eps_t.
    r < 1 places the corruption inside the P-IMQ plateau |y - 0| <= L_ref (invisible to P-IMQ); r > 1 outside.
    `magnitude` holds r * L_ref (the target depth below the centre 0)."""
    model, info_set = "FREQ", "query-adaptive (past + x_t; not eps_t)"

    def corruption(self, ctx):
        if self.used < self.budget and self.top_mask(ctx.f)[ctx.arm]:
            self.used += 1
            return -float(ctx.f[ctx.arm]) - self.magnitude
        return 0.0


class FreqPlateauTargetOblivious(Adversary):
    """FREQ, oblivious: C rounds fixed in advance (uniform); on those rounds y_t = -r*L_ref + eps_t whatever x_t is.
    (Uses f(x_t) only to place the level; the round choice ignores the history.)"""
    model, info_set = "FREQ", "oblivious rounds (level placement uses f(x_t))"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        C = int(self.budget)
        self.rounds = set((self.rng.choice(self.T, size=min(C, self.T), replace=False) + 1).tolist()) if C else set()

    def corruption(self, ctx):
        if ctx.t in self.rounds:
            self.used += 1
            return -float(ctx.f[ctx.arm]) - self.magnitude
        return 0.0


class FreqPlateauTargetValue(Adversary):
    """FREQ, value-adaptive STRESS TEST (sees eps_t): corrupts a top-decile query only when eps_t > 0."""
    model, info_set = "FREQ", "value-adaptive (past + x_t + eps_t)"

    def corruption(self, ctx):
        if self.used < self.budget and self.top_mask(ctx.f)[ctx.arm] and ctx.eps_t > 0:
            self.used += 1
            return -float(ctx.f[ctx.arm]) - self.magnitude
        return 0.0


class AddDistributionAware(Adversary):
    """ADD (Fast-Slow threat model): knows f, history and the policy's action distribution pi_t but NOT x_t.
    Chooses c_t(x) = -a * 1{x in top decile} with a = min(magnitude, remaining budget) on rounds where
    pi_t(top decile) >= 1/2.  The budget is charged max_x |c_t(x)| = a whether or not x_t hits the top set."""
    model, info_set = "ADD", "distribution-aware (knows pi_t, not x_t)"
    commits_before_query = True

    def corruption_function(self, ctx):
        top = self.top_mask(ctx.f)
        rem = self.budget - self.used
        if rem <= 1e-12 or ctx.pi_t is None or float(ctx.pi_t[top].sum()) < 0.5:
            return None
        a = min(self.magnitude, rem)
        self.used += a
        return -a * top.astype(float)


class RepInSupport(Adversary):
    """REP (M1/M2 replacement): sees x_t (and f_j); while budget remains, every in-support query (f(x_t) > 0)
    is replaced by f_0(x_t) + eps_t = eps_t, i.e. c_t = -f(x_t).  Zero conditional KL between P_j and P_0."""
    model, info_set = "REP", "query-adaptive (past + x_t; knows j)"

    def corruption(self, ctx):
        fx = float(ctx.f[ctx.arm])
        if self.used < self.budget and fx > 0.0:
            self.used += 1
            return -fx
        return 0.0


class RepValueAdaptive(RepInSupport):
    """REP, M2 'query_value_adaptive': replaces only if f_j(x_t) >= Delta/2 (Delta = max f)."""
    info_set = "query+value-adaptive (sees f_j(x_t))"

    def corruption(self, ctx):
        fx = float(ctx.f[ctx.arm])
        if self.used < self.budget and fx >= 0.5 * float(ctx.f.max()) and fx > 0:
            self.used += 1
            return -fx
        return 0.0


ADVERSARIES = {"clean": NoAdversary, "oblivious": FreqOblivious, "query_adaptive": FreqQueryAdaptive,
               "value_adaptive": FreqValueAdaptive, "add_dist_aware": AddDistributionAware,
               "rep_in_support": RepInSupport, "rep_value": RepValueAdaptive,
               "plateau_target": FreqPlateauTarget, "plateau_target_oblivious": FreqPlateauTargetOblivious,
               "plateau_target_value": FreqPlateauTargetValue}


# --------------------------------------------------------------------------------------------------------------
# environment
# --------------------------------------------------------------------------------------------------------------


class FiniteEnv:
    def __init__(self, f: np.ndarray, sigma: float, T: int, adversary: Adversary, noise_rng: np.random.Generator):
        self._f = np.asarray(f, float)
        self._sigma = float(sigma)
        self._eps = noise_rng.normal(0.0, self._sigma, size=T + 1)  # index t = 1..T
        self._adv = adversary
        self._hist = []
        self.logger = Logger()

    def query(self, t: int, arm: int, pi_t: np.ndarray | None = None) -> float:
        f, eps = self._f, float(self._eps[t])
        adv = self._adv
        if adv.commits_before_query:
            cf = adv.corruption_function(AdvContext(t=t, arm=None, f=f, hist_arms=list(self._hist), pi_t=pi_t))
            c = 0.0 if cf is None else float(cf[arm])
            charged = 0.0 if cf is None else float(np.abs(cf).max())
        else:
            ctx = AdvContext(t=t, arm=arm, f=f, hist_arms=list(self._hist),
                             eps_t=eps if isinstance(adv, (FreqValueAdaptive, FreqPlateauTargetValue)) else None)
            c = float(adv.corruption(ctx))
            charged = abs(c)
        y = float(f[arm]) + eps + c
        self._hist.append(arm)
        self.logger.add(t=t, arm=arm, f=float(f[arm]), eps=eps, c=c, charged=charged, corrupted=c != 0.0,
                        y_clean=float(f[arm]) + eps, y=y)
        return y

    def check_model(self):
        """Hard check that the realised corruption respects the declared model."""
        adv = self._adv
        c = self.logger.column("c") if self.logger.rows else np.zeros(0)
        if adv.model in ("FREQ", "REP"):
            assert int((c != 0).sum()) <= int(adv.budget), "FREQ budget violated"
        elif adv.model == "ADD":
            assert float(self.logger.column("charged").sum()) <= adv.budget + 1e-9, "ADD budget violated"
        elif adv.model == "CLEAN":
            assert not np.any(c != 0)


# --------------------------------------------------------------------------------------------------------------
# runner + metrics
# --------------------------------------------------------------------------------------------------------------


@dataclass
class RunResult:
    arms: np.ndarray
    y: np.ndarray
    fx: np.ndarray
    c: np.ndarray
    eps: np.ndarray
    diag: list = field(default_factory=list)
    policy_failures: int = 0
    wall: float = 0.0


def run_policy(policy, env: FiniteEnv, T: int, collect_diag: bool = False, needs_pi: bool = False) -> RunResult:
    import time
    t0 = time.perf_counter()
    diag = []
    for t in range(1, T + 1):
        pi = policy.action_distribution(t) if needs_pi else None
        i = int(policy.select(t))
        y = env.query(t, i, pi)
        policy.observe(i, y)
        if collect_diag:
            diag.append(policy.diagnostics())
    env.check_model()
    lg = env.logger
    return RunResult(arms=lg.column("arm"), y=lg.column("y"), fx=lg.column("f"), c=lg.column("c"),
                     eps=lg.column("eps"), diag=diag, policy_failures=int(getattr(policy, "failures", 0)),
                     wall=time.perf_counter() - t0)


def regret_metrics(f: np.ndarray, fx: np.ndarray) -> dict:
    fstar = float(f.max())
    inst = fstar - fx
    cum = np.cumsum(inst)
    best = np.maximum.accumulate(fx)
    return {"cum_regret": float(cum[-1]), "simple_regret": float(fstar - best[-1]),
            "best_so_far": float(best[-1]), "mean_inst_regret_last_quarter": float(inst[-max(1, len(inst) // 4):].mean())}


def detection_metrics(flags: np.ndarray, truth: np.ndarray) -> dict:
    flags, truth = np.asarray(flags, bool), np.asarray(truth, bool)
    tp, fp = int((flags & truth).sum()), int((flags & ~truth).sum())
    fn, tn = int((~flags & truth).sum()), int((~flags & ~truth).sum())
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if (tp and (prec + rec) > 0) else (0.0 if tp + fn else float("nan"))
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": prec, "recall": rec, "f1": f1,
            "fpr": fp / (fp + tn) if fp + tn else float("nan"), "fnr": fn / (fn + tp) if fn + tp else float("nan")}
