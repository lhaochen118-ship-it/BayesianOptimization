import math

import numpy as np
import pytest

from bo_research.corruption.count_protocol import (
    AdversaryQA, AdversaryVA, CountEnv, LegacyQAAdditive, NoiseTape, Prefix,
    Strike, public_jsonl, replay_jsonl, run_add_policy, run_count_policy,
)
from bo_research.corruption.freq_env import AddDistributionAware, FiniteEnv, FreqPlateauTarget, stream


class ToyPolicy:
    def __init__(self, draws=0, invert=False):
        self.rng = stream(10, 44)
        self.draws, self.invert = draws, invert
        self.rewards = []

    def select(self, t):
        self.rng.normal(size=self.draws * t)
        return (int(self.rewards[-1] < 0) if self.rewards else 0) ^ self.invert

    def observe(self, arm, y):
        assert type(arm) is int and type(y) is float
        self.rewards.append(y)


class QA(AdversaryQA):
    def __init__(self):
        self.contexts = []

    def decide(self, ctx):
        self.contexts.append(ctx)
        assert not hasattr(ctx, "eps_t") and not hasattr(ctx, "y_clean")
        assert not ctx.f.flags.writeable
        return Strike("replace", -3.0) if ctx.arm == 0 else None


class VA(AdversaryVA):
    def decide(self, ctx):
        return Strike("replace", ctx.y_clean) if abs(ctx.eps_t) >= 2 else None


def test_s4_information_and_budget_with_idempotent_replacement():
    tape = NoiseTape([2., -2., 3., -3.])
    env = CountEnv([1., 0.], tape, C_actual=2, adversary=VA())
    assert [env.query(i, 0) for i in range(1, 5)] == [3., -1., 4., -2.]
    assert [r.charged for r in env.audit] == [True, True, False, False]
    assert all(r.c == 0 for r in env.audit)
    assert env.used == 2
    env.check_model()
    clean = CountEnv([1., 0.], NoiseTape([0., 0.]), C_actual=0)
    assert run_count_policy(clean, ToyPolicy()) == ((0, 1.), (0, 1.))
    assert clean.used == 0


def test_s4_qa_zero_noise_lockout_and_prefix_sealed():
    qa = QA()
    env = CountEnv([1., 0.], NoiseTape([0., 0., 0., 0.]), C_actual=2, adversary=qa)
    assert [env.query(t, i) for t, i in enumerate([0, 1, 0, 0], 1)] == [-3., 0., -3., 1.]
    snap = qa.contexts[1]
    assert isinstance(snap.hist_arms, Prefix) and tuple(snap.hist_arms) == (0,)
    assert snap.hist_arms[-1] == 0 and snap.hist_y[:] == (-3.,)
    with pytest.raises(IndexError):
        snap.hist_arms[1]
    with pytest.raises(ValueError):
        snap.f.setflags(write=True)


def test_s8_add_missing_pi_errors_and_positive_charge_before_select():
    tape = NoiseTape([0., 0., 0., 0.])
    adv = AddDistributionAware(budget=2, magnitude=1)
    with pytest.raises(ValueError, match="action_distribution"):
        run_add_policy(ToyPolicy(), [1., 0.], tape, adv)
    assert adv.used == 0

    class AddPolicy:
        def action_distribution(self, t):
            assert adv.used == min(t-1, 2)
            return np.array([1., 0.])

        def select(self, t):
            assert adv.used == min(t, 2)
            return 0

        def observe(self, arm, y):
            pass

    run = run_add_policy(AddPolicy(), [1., 0.], tape, adv)
    assert [r[2] for r in run] == [-1., -1., 0., 0.]
    assert [r[3] for r in run] == [1., 1., 0., 0.]


def test_s9_paired_latents_not_forced_attacks_and_jsonl():
    f = [1., 0.]
    tape = NoiseTape.keyed(.25, 30, instance=57, seed=11)
    assert all(tape.at(t) == NoiseTape.keyed(.25, 31, instance=57, seed=11).at(t) for t in range(1, 31))
    envs = [CountEnv(f, tape, C_actual=4, adversary=QA()) for _ in range(3)]
    paths = [run_count_policy(e, ToyPolicy(draws=i, invert=i == 2)) for i, e in enumerate(envs)]
    assert paths[0] == paths[1] and paths[0] != paths[2]
    assert [(r.eps) for r in envs[0].audit] == [(r.eps) for r in envs[2].audit]
    assert [r.charged for r in envs[0].audit] != [r.charged for r in envs[2].audit]
    payload = public_jsonl(paths[0])
    assert replay_jsonl(ToyPolicy(draws=9), payload) == paths[0]
    for field in ('"f"', '"eps"', '"charged"', '"C_actual"'):
        assert field not in payload
    with pytest.raises(RuntimeError, match="mismatch"):
        replay_jsonl(ToyPolicy(invert=True), payload)


def test_s9_extreme_float_roundtrip_and_no_nan_attacks():
    data = public_jsonl(((0, math.inf), (0, -0.0)))
    assert replay_jsonl(ToyPolicy(), data)[0] == (0, math.inf)
    assert math.copysign(1.0, replay_jsonl(ToyPolicy(), data)[1][1]) == -1
    with pytest.raises(ValueError, match="NaN"):
        Strike("replace", math.nan)


def test_s14_exact_legacy_row_replay():
    T, seed, C = 100, 52, 5
    f = np.linspace(-0.5, 1, 8)
    def attacker():
        return FreqPlateauTarget(budget=C, magnitude=1.3, rng=stream(seed, 33), T=T)
    old = FiniteEnv(f, 0.25, T, attacker(), stream(seed, 22))
    new = CountEnv(f, NoiseTape.legacy(.25, T, seed=seed), C_actual=C,
                   adversary=LegacyQAAdditive(attacker()))
    for t in range(1, T + 1):
        arm = (t + 1) % len(f)
        assert old.query(t, arm) == new.query(t, arm)
    old.check_model()
    new.check_model()
    for original, current in zip(old.logger.rows, new.audit):
        assert all(original[k] == getattr(current, k) for k in ('t', 'arm', 'f', 'eps', 'y_clean', 'y'))
        assert original["corrupted"] == current.charged
        assert original["c"] == current.c


def test_s8_actual_frpe_requires_explicit_safe_deterministic_adapter():
    from bo_research.frpe.median_variant import FRPEMedian

    f = [1.0, 0.0, 0.0, 0.0]
    T = 64
    eye = np.eye(4)
    tape = NoiseTape.keyed(.25, T, instance=3, seed=8)
    policy = FRPEMedian(eye, .25, T, stream(3, 44), C_cap=2, gamma_T=1.)
    attacker = AddDistributionAware(budget=2, magnitude=1.0)
    with pytest.raises(ValueError, match="action_distribution"):
        run_add_policy(policy, f, tape, attacker)

    class ExplicitFRPEAdapter:
        def action_distribution(self, t):
            # Legacy FRPE select is pure: it peeks at a fixed scheduled queue.
            # Do not emulate this for stochastic or stateful select methods.
            return eye[policy.select(t)]

        def select(self, t):
            return policy.select(t)

        def observe(self, arm, y):
            policy.observe(arm, y)

    trace = run_add_policy(ExplicitFRPEAdapter(), f, tape, attacker)
    assert sum(c != 0 for _, _, c, _ in trace) == 2
    assert sum(charged for _, _, _, charged in trace) == 2.0
