"""Isolated S14 timing; no benchmarks run and no tables are overwritten."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import gc
import json
from pathlib import Path
import statistics
import sys
import time
import tracemalloc

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from bo_research.corruption.count_protocol import AdversaryQA, CountEnv, NoiseTape
from bo_research.corruption.freq_env import Adversary, FiniteEnv, stream


class ProbeLegacy(Adversary):
    model = "FREQ"

    def corruption(self, ctx):
        assert len(ctx.hist_arms) == ctx.t - 1
        return 0.0


class ProbeCurrent(AdversaryQA):
    def decide(self, ctx):
        assert len(ctx.hist_arms) == ctx.t - 1 and len(ctx.hist_y) == ctx.t - 1
        return None


def one(T, old, materialize=False):
    f = np.linspace(0.0, 1.0, 128)
    env = FiniteEnv(f, .25, T, ProbeLegacy(budget=1), stream(91412, 22)) if old else CountEnv(
        f, NoiseTape.legacy(.25, T, seed=91412), C_actual=1, adversary=ProbeCurrent())
    started = time.perf_counter()
    for t in range(1, T + 1):
        env.query(t, (t * 1027) % len(f))
    dt = time.perf_counter() - started
    env.check_model()
    trace = None
    if materialize:
        trace = env.logger.rows if old else tuple(asdict(r) for r in env.audit)
    return dt, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.repeats < 3:
        parser.error("at least three repeats required")
    medians = {}
    parity = {}
    for T in (2000, 4000, 8000):
        trials = {False: [], True: []}
        for i in range(args.repeats):
            for old in ((False, True) if i % 2 == 0 else (True, False)):
                gc.collect()
                trials[old].append(one(T, old)[0])
        medians[T] = {"legacy": statistics.median(trials[True]), "current": statistics.median(trials[False])}
        oldrows, currows = one(T, True, True)[1], one(T, False, True)[1]
        fields = ("t", "arm", "f", "eps", "y_clean", "y", "c")
        parity[T] = all(all(a[k] == b[k] for k in fields) and a["corrupted"] == b["charged"]
                        for a, b in zip(oldrows, currows, strict=True))
    tracemalloc.start()
    one(50_000, False)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    scale = medians[8000]["current"] / medians[4000]["current"]
    okay = all(parity.values()) and peak < 2_000_000_000 and scale < 3.2
    print(json.dumps({"T_50000_peak_tracemalloc_bytes": peak, "scope": "evaluator only; includes Python/NumPy allocations tracked by tracemalloc", 
                      "profile_checksum_parity": parity, "query_wall_medians_s": medians, "repeats": args.repeats,
                      "T8000_T4000_ratio": scale, "S14": "PASS" if okay else "FAIL"}, sort_keys=True, indent=2))
    return 0 if okay else 1


if __name__ == "__main__":
    raise SystemExit(main())
