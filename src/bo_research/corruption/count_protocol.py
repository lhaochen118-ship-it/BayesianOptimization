"""Count-corruption research evaluator, with replayable latent tapes.

Policy code receives PUBLIC constructor inputs and (arm, y) only. Attacker
code is trusted Python; QA gets no current noise or clean outcome, while VA
gets both explicitly. This does not sandbox arbitrary Python policy code.
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
import hashlib
import json
import math
from numbers import Integral
from typing import Literal

import numpy as np

from .freq_env import AdvContext, stream


def _count(name, value, *, minimum=0):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return int(value)


def _readonly_float64(values):
    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim != 1 or not len(arr) or not np.isfinite(arr).all():
        raise ValueError("expected a nonempty 1D finite float array")
    return np.frombuffer(arr.tobytes(), dtype=np.float64)


class NoiseTape:
    """Immutable one-based, horizon-prefix-stable Gaussian observations."""

    def __init__(self, draws: Sequence[float]):
        self._draws = _readonly_float64(draws)

    @classmethod
    def keyed(cls, sigma: float, T: int, *, instance: int, seed: int):
        T = _count("T", T, minimum=1)
        instance, seed = _count("instance", instance), _count("seed", seed)
        if not np.isfinite(sigma) or sigma < 0:
            raise ValueError("sigma must be nonnegative and finite")
        rng = np.random.default_rng(np.random.SeedSequence([instance, seed, 22]))
        return cls(rng.normal(0.0, sigma, T))

    @classmethod
    def legacy(cls, sigma: float, T: int, *, seed: int):
        """Exact replay for freq_env.FiniteEnv streams; no setup changes."""
        T = _count("T", T, minimum=1)
        if not np.isfinite(sigma) or sigma < 0:
            raise ValueError("sigma must be nonnegative and finite")
        return cls(stream(_count("seed", seed), 22).normal(0.0, sigma, T + 1)[1:])

    def __len__(self):
        return len(self._draws)

    def at(self, t: int) -> float:
        t = _count("t", t, minimum=1)
        if t > len(self):
            raise ValueError("noise tape exhausted")
        return float(self._draws[t - 1])

    def sha256(self) -> str:
        return hashlib.sha256(self._draws.astype("<f8", copy=False).tobytes()).hexdigest()


class Prefix(Sequence):
    """Read-only manager view with O(1) creation and fixed end."""

    __slots__ = ("__base", "__end")

    def __init__(self, base):
        self.__base = base
        self.__end = len(base)

    def __len__(self):
        return self.__end

    def __getitem__(self, i):
        ix = range(self.__end)[i]
        if isinstance(ix, range):
            return tuple(self.__base[j] for j in ix)
        return self.__base[ix]

    def __iter__(self) -> Iterator:
        for j in range(self.__end):
            yield self.__base[j]


@dataclass(frozen=True, slots=True)
class QAContext:
    t: int
    arm: int
    f: np.ndarray
    hist_arms: Prefix
    hist_y: Prefix


@dataclass(frozen=True, slots=True)
class VAContext(QAContext):
    eps_t: float
    y_clean: float


@dataclass(frozen=True, slots=True)
class Strike:
    mode: Literal["add", "replace"]
    value: float

    def __post_init__(self):
        if self.mode not in ("add", "replace") or math.isnan(float(self.value)):
            raise ValueError("unknown corruption mode or NaN strike")


class AdversaryQA:
    def decide(self, ctx: QAContext) -> Strike | None:
        raise NotImplementedError


class AdversaryVA:
    def decide(self, ctx: VAContext) -> Strike | None:
        raise NotImplementedError


class LegacyQAAdditive(AdversaryQA):
    """Bridge legacy FREQ/QA additive attackers; never passes eps to them."""

    def __init__(self, legacy):
        if legacy.model != "FREQ" or legacy.commits_before_query or "not eps_t" not in legacy.info_set:
            raise ValueError("not a legacy query-adaptive FREQ attacker")
        self._legacy = legacy

    def decide(self, ctx):
        c = float(self._legacy.corruption(AdvContext(ctx.t, ctx.arm, ctx.f, ctx.hist_arms)))
        return Strike("add", c) if c != 0.0 else None


@dataclass(frozen=True, slots=True)
class AuditRow:
    t: int
    arm: int
    f: float
    eps: float
    y_clean: float
    y: float
    c: float
    charged: bool
    attack_mode: str
    information_set: str


class CountEnv:
    def __init__(self, f, tape: NoiseTape, *, C_actual: int, adversary=None):
        self._f = _readonly_float64(f)
        self._tape = tape
        self._budget = _count("C_actual", C_actual)
        if self._budget > len(tape):
            raise ValueError("C_actual exceeds the horizon")
        if adversary is None and self._budget != 0:
            raise ValueError("nonzero C_actual requires a declared adversary")
        declared = (isinstance(adversary, AdversaryQA), isinstance(adversary, AdversaryVA))
        if adversary is not None and sum(declared) != 1:
            raise ValueError("declare exactly one of QA or VA")
        self._adv = adversary
        self._mode = "QA" if declared[0] else "VA" if declared[1] else "CLEAN"
        self._used = 0
        self._arms: list[int] = []
        self._observed: list[float] = []
        self._records: list[AuditRow] = []

    @property
    def T(self):
        return len(self._tape)

    @property
    def used(self):
        return self._used

    @property
    def audit(self) -> tuple[AuditRow, ...]:
        return tuple(self._records)

    def check_model(self):
        if not (0 <= self._used <= self._budget):
            raise RuntimeError("pathwise count budget violated")
        if self._used != sum(row.charged for row in self._records):
            raise RuntimeError("audit counters do not reconcile")

    def query(self, t, arm):
        t, arm = _count("t", t, minimum=1), _count("arm", arm)
        if t != len(self._arms) + 1 or t > self.T or arm >= len(self._f):
            raise ValueError("out-of-sequence round or invalid arm")
        fx = float(self._f[arm])
        qa = self._mode == "QA"
        ready = self._adv is not None and self._used < self._budget
        if ready:
            fields = (t, arm, self._f, Prefix(self._arms), Prefix(self._observed))
        strike = self._adv.decide(QAContext(*fields)) if qa and ready else None
        eps = self._tape.at(t)
        clean = fx + eps
        if ready and not qa:
            strike = self._adv.decide(VAContext(*fields, eps, clean))
        if strike is not None and not isinstance(strike, Strike):
            raise TypeError("attack must return None or a Strike")
        y = clean
        if strike is not None:
            y = clean + float(strike.value) if strike.mode == "add" else float(strike.value)
            if math.isnan(y):
                raise ValueError("attack yields NaN")
            # A declared/attempted replacement consumes budget even when it
            # happened to equal the atom in the latent clean transcript.
            self._used += 1
        self._arms.append(arm)
        self._observed.append(y)
        net_corruption = 0.0 if strike is None else float(strike.value) if strike.mode == "add" else y - clean
        self._records.append(AuditRow(t, arm, fx, eps, clean, y, net_corruption, strike is not None,
                                      "none" if strike is None else strike.mode, self._mode))
        return y


def run_count_policy(env: CountEnv, policy) -> tuple[tuple[int, float], ...]:
    """Drive public policy API; do not pass the env, attacker, budget or audit."""
    result = []
    for t in range(1, env.T + 1):
        arm = _count("policy arm", policy.select(t))
        y = env.query(t, arm)
        policy.observe(arm, y)
        result.append((arm, y))
    env.check_model()
    return tuple(result)


def public_jsonl(events) -> str:
    """Replay format contains no latent information; reward is binary64 hex."""
    return "".join(json.dumps({"t": t, "arm": arm, "y_f64": float(y).hex()}, separators=(",", ":")) + "\n"
                   for t, (arm, y) in enumerate(events, 1))


def replay_jsonl(policy, data: str):
    result = []
    for t, line in enumerate(data.splitlines(), 1):
        row = json.loads(line)
        if set(row) != {"t", "arm", "y_f64"} or row["t"] != t:
            raise ValueError("invalid public replay row")
        arm, y = _count("replay arm", row["arm"]), float.fromhex(row["y_f64"])
        if math.isnan(y):
            raise ValueError("NaN replay observation")
        if _count("policy arm", policy.select(t)) != arm:
            raise RuntimeError(f"public replay action mismatch at t={t}")
        policy.observe(arm, y)
        result.append((arm, y))
    return tuple(result)


def strict_add_probability(policy, t: int, K: int) -> np.ndarray:
    getter = getattr(policy, "action_distribution", None)
    if not callable(getter):
        raise ValueError("ADD requires action_distribution(t) before selection")
    pi = _readonly_float64(getter(t))
    if len(pi) != K or np.any(pi < 0) or not math.isclose(float(pi.sum()), 1.0, abs_tol=1e-12, rel_tol=0.0):
        raise ValueError("ADD requires a valid normalized action distribution")
    return pi


def run_add_policy(policy, f, tape: NoiseTape, adversary):
    """Validate and commit a legacy ADD-native attacker before sampling x_t.

    Returns evaluator metadata; never reuse this helper for FREQ claims.
    Deterministic adapters may expose a one-hot distribution via pure peek.
    """
    if adversary.model != "ADD" or not adversary.commits_before_query:
        raise ValueError("expected a distribution-aware ADD attacker")
    f = _readonly_float64(f)
    arms, events = [], []
    spent = 0.0
    for t in range(1, len(tape) + 1):
        pi = strict_add_probability(policy, t, len(f))
        cf = adversary.corruption_function(AdvContext(t, None, f, Prefix(arms), pi_t=pi))
        if cf is not None:
            cf = _readonly_float64(cf)
            if len(cf) != len(f):
                raise ValueError("ADD corruption must specify every arm")
        charged = 0.0 if cf is None else float(np.abs(cf).max())
        spent += charged
        if charged > adversary.magnitude + 1e-12 or spent > adversary.budget + 1e-9:
            raise RuntimeError("ADD pathwise budget violated")
        arm = _count("policy arm", policy.select(t))
        if arm >= len(f) or pi[arm] <= 0:
            raise RuntimeError("selected arm violates supplied action distribution")
        clean = float(f[arm]) + tape.at(t)
        c = 0.0 if cf is None else float(cf[arm])
        y = clean + c
        arms.append(arm)
        events.append((arm, y, c, charged))
        policy.observe(arm, y)
    return tuple(events)
