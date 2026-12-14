"""Unit tests for the shared finite-arm engine (branches A/B/C).  Run: python -m pytest -q tests/"""
import gc
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bo_research.core.finite_gp import ArmPosterior, kernel, make_arms, pimq_terms, gamma_greedy_upper  # noqa
from bo_research.corruption.freq_env import (FiniteEnv, FreqQueryAdaptive, Logger, NoAdversary, run_policy,  # noqa
                                             stream, AddDistributionAware, FreqValueAdaptive)
from bo_research.baselines.finite_policies import GPUCB, GPTS, RGPPE  # noqa
from bo_research.budget_free.algorithm import FCRCGPUCB, A2RCGPUCB, ms_frcgp  # noqa
from bo_research.budget_free.fast_slow import fs_alg3, FSAlg1  # noqa
from bo_research.budget_free.rcgp_theory_config import RCGPTheory, c1_exact, c1_lemma14  # noqa


def setup(K=32, seed=0):
    X = make_arms(1, K)
    Km = kernel(X, X, "rbf", 0.1)
    f = np.linalg.cholesky(Km + 1e-10 * np.eye(K)) @ stream(seed, 11).standard_normal(K)
    return X, Km, f


def dense_posterior(Km, arms, yt, v):
    A = Km[np.ix_(arms, arms)] + np.diag(v)
    Kx = Km[:, arms]
    mu = Kx @ np.linalg.solve(A, yt)
    S = Km - Kx @ np.linalg.solve(A, Kx.T)
    return mu, S


def test_rank1_equals_exact_and_aggregation():
    X, Km, f = setup()
    rng = np.random.default_rng(1)
    arms = rng.integers(0, 32, 200)
    v = rng.uniform(0.01, 2.0, 200)
    yt = rng.normal(size=200)
    p = ArmPosterior(Km, refresh=10**9)
    for i, a in enumerate(arms):
        p.add(int(a), yt[i], v[i])
    mu, S = dense_posterior(Km, arms, yt, v)
    assert np.max(np.abs(p.mu - mu)) < 1e-9 and np.max(np.abs(p.S - S)) < 1e-9
    q = p.copy(); q.recompute()   # aggregated per-arm exact solve
    assert np.max(np.abs(q.mu - mu)) < 1e-9 and np.max(np.abs(q.S - S)) < 1e-9


def test_pimq_terms_match_definition():
    s2, L, c, g = 0.0625, 1.0, 0.5, 0.2
    y = np.linspace(-10, 10, 2001)
    yt, v, inside, w = pimq_terms(y, g, L, c, s2)
    W = np.sqrt(s2 / 2)
    e = np.maximum(np.abs(y - g) - L, 0)
    assert np.allclose(w, W * (1 + e**2 / c**2) ** -0.5)
    assert np.allclose(v, s2**2 / (2 * w**2))                        # sigma^2 J_w = sigma^4/(2 w^2)
    h = 1e-6                                                          # m_w = sigma^2 d/dy log w^2 (numerical)
    lw = lambda yy: 2 * np.log(pimq_terms(yy, g, L, c, s2)[3])
    mw = s2 * (lw(y + h) - lw(y - h)) / (2 * h)
    ok = np.abs(np.abs(y - g) - L) > 1e-4
    assert np.allclose((y - mw)[ok], yt[ok], atol=1e-6)


def test_rcgp_matches_upstream_formula():
    """Dense RCGP formula of upstream robust_gp.py (K + noise*J)^{-1}(y - noise*grad log w^2), no jitter."""
    X, Km, f = setup()
    rng = np.random.default_rng(3)
    arms = rng.integers(0, 32, 40)
    y = f[arms] + 0.25 * rng.normal(size=40)
    y[[3, 7, 11]] += np.array([8.0, -50.0, 3.0])
    s2, L, c = 0.0625, 1.5, 0.4
    yt, v, inside, w = pimq_terms(y, 0.0, L, c, s2)
    J = s2 / (2 * w**2)
    e = np.maximum(np.abs(y) - L, 0)
    grad = -2 * np.sign(y) * e / (c**2 + e**2)          # upstream gradient_log_weight (w/o 1e-8)
    A = Km[np.ix_(arms, arms)] + s2 * np.diag(J)
    mu_up = Km[:, arms] @ np.linalg.solve(A, y - s2 * grad)
    p = ArmPosterior(Km)
    for i, a in enumerate(arms):
        p.add(int(a), yt[i], v[i])
    assert np.max(np.abs(p.mu - mu_up)) < 1e-9


def test_c1_exact_below_lemma14():
    for L in (0.5, 2.0, 5.0):
        for c in (0.1, 0.5, 2.0):
            for D in (0.0, 1.0, 10.0):
                assert c1_exact(L, c, 0.0625, D) <= c1_lemma14(L, c, 0.0625, D) + 1e-12


def test_gamma_upper_is_upper_bound_of_greedy():
    X, Km, f = setup(16)
    g = gamma_greedy_upper(Km, 20, 1.0)
    assert np.all(np.diff(g) >= -1e-12) and g[0] == 0


def _run(pol, f, adv=None, T=40, seed=0):
    env = FiniteEnv(f, 0.25, T, adv or NoAdversary(), stream(seed, 22))
    return run_policy(pol, env, T, needs_pi=isinstance(adv, AddDistributionAware)), env


def all_policies(Km, T, rng_seed=0):
    r = lambda: stream(rng_seed, 44)
    return [GPUCB(Km, 0.25, T, r()), GPTS(Km, 0.25, T, r()), RGPPE(Km, 0.25, T, r(), C=2),
            FCRCGPUCB(Km, 0.25, T, r(), Tc=2, Tc_mode="oracle"), FCRCGPUCB(Km, 0.25, T, r(), Tc_mode="plateau_count"),
            A2RCGPUCB(Km, 0.25, T, r(), Tc=1), ms_frcgp(Km, 0.25, T, r()), fs_alg3(Km, 0.25, T, r(), B=2, B0=2),
            FSAlg1(Km, 0.25, T, r(), B=2, C=1)]


def test_no_logger_reachable_from_policy():
    X, Km, f = setup()
    for pol in all_policies(Km, 30):
        res, env = _run(pol, f, FreqQueryAdaptive(budget=3, magnitude=5.0), T=30)
        seen, stack = set(), [pol]
        while stack:
            o = stack.pop()
            if id(o) in seen:
                continue
            seen.add(id(o))
            assert not isinstance(o, (Logger, FiniteEnv)), f"{pol.name} reaches logger/env"
            if isinstance(o, (np.ndarray, str, bytes, int, float, np.random.Generator)):
                continue
            stack.extend(gc.get_referents(o))


def test_replay_and_metadata_scramble_invariance():
    X, Km, f = setup()
    for mk in range(9):
        trajs = []
        for scramble in (False, True, False):
            pol = all_policies(Km, 30)[mk]
            env = FiniteEnv(f, 0.25, 30, FreqQueryAdaptive(budget=3, magnitude=5.0), stream(0, 22))
            for t in range(1, 31):
                i = pol.select(t)
                y = env.query(t, i)
                if scramble:   # corrupt logger metadata after each query: must not affect the policy
                    env.logger.rows[-1].update(f=1e9, eps=-1e9, c=123.0, corrupted=not env.logger.rows[-1]["corrupted"])
                pol.observe(i, y)
            trajs.append(env.logger.column("arm"))
        assert np.array_equal(trajs[0], trajs[1]) and np.array_equal(trajs[0], trajs[2]), all_policies(Km, 30)[mk].name


def test_fc_tc0_equals_gpucb_when_all_inside_plateau():
    X, Km, f = setup()
    th = RCGPTheory(32, 1.0, 0.25, 40, 0.1)
    a, _ = _run(FCRCGPUCB(Km, 0.25, 40, stream(0, 44), theory=th, Tc_mode="zero"), f)
    # same width as FC with Tc=0: GP-UCB with beta'_t(delta/3)
    class G(GPUCB):
        def width(self, t):
            return float(np.sqrt(th.beta_prime(t)))
    b, _ = _run(G(Km, 0.25, 40, stream(0, 44)), f)
    assert np.all(np.abs(a.y) <= th.L_fc)
    assert np.array_equal(a.arms, b.arms)


def test_layer_nesting_and_monotonicity():
    X, Km, f = setup()
    for mk in (lambda r: ms_frcgp(Km, 0.25, 64, r, keep_masks=True),
               lambda r: fs_alg3(Km, 0.25, 64, r, B=2, B0=2, keep_masks=True)):
        pol = mk(stream(0, 44))
        env = FiniteEnv(f, 0.25, 64, FreqQueryAdaptive(budget=4, magnitude=5.0), stream(0, 22))
        res = run_policy(pol, env, 64, collect_diag=True)
        prev = None
        for d in res.diag:
            M = d["M"]
            for l in range(M.shape[0] - 1):
                assert not np.any(M[l] & ~M[l + 1])           # M^(l) ⊆ M^(l+1)
            if prev is not None:
                assert not np.any(M & ~prev)                  # sets never grow
            prev = M


def test_add_adversary_budget_and_pi():
    X, Km, f = setup()
    pol = fs_alg3(Km, 0.25, 40, stream(0, 44), B=2, B0=2)
    adv = AddDistributionAware(budget=3.0, magnitude=1.0)
    res, env = _run(pol, f, adv)
    assert env.logger.column("charged").sum() <= 3.0 + 1e-12
    pi = pol.action_distribution(41)
    assert abs(pi.sum() - 1) < 1e-12
