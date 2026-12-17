"""Fresh, manifest-frozen GAP-DESIGN screens. No legacy reruns or blind tier."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
from itertools import product
import json
import math
import os
from pathlib import Path
import sys
import time

# Prevent BLAS oversubscription before NumPy or SciPy imports.
for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
from scipy.stats import beta

ROOT = Path(os.environ.get("BO_REPO", str(Path(__file__).resolve().parents[2])))
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "src" / "bo_research" / "crkpe"),
                str(ROOT / "experiments" / "crkpe")]
from bo_research.corruption.count_protocol import (
    AdversaryQA, AdversaryVA, CountEnv, NoiseTape, Strike, run_count_policy,
)
from experiments.crkpe.analyze import score_run
try:
    from bo_research.crkpe.gap_policy import GapDirected
    from bo_research.crkpe.prototype import certificate
except ModuleNotFoundError as exc:
    if exc.name not in {"bo_research.crkpe", "bo_research.crkpe.gap_policy", "bo_research.crkpe.prototype"}:
        raise
    from gap_policy import GapDirected
    from prototype import certificate

B, SIGMA, DELTA = 1.5, .25, .10
NU = {"matern32": 1.5, "matern52": 2.5}
MODES = ("mvr", "gap")
ATTACKS = ("clean", "qa-target", "va-positive", "qa-half-cap")
FIELDS = ("kernel", "K", "T", "C_cap", "attack", "instance", "replicate")


def canon(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(x):
    return sha(canon(x).encode())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def frozen_manifest(tier):
    if tier == "check":
        Ks, Ts, caps, seeds = (8,), (63,), (8,), range(930001, 930003)
    elif tier == "mechanism":
        Ks, Ts, caps, seeds = (32,), (2047,), (8, 64), range(931001, 931011)
    elif tier == "coverage":
        Ks, Ts, caps, seeds = (4,), (63,), (3,), range(932001, 932513)
    else:
        raise ValueError("unknown tier")
    tasks = [dict(zip(FIELDS, items)) for items in product(NU, Ks, Ts, caps, ATTACKS, seeds, (0,))]
    return {"schema": "gap-design-v1", "tier": tier, "scope": "fresh mechanism/coverage; not blind or efficacy",
            "B": B, "sigma": SIGMA, "delta": DELTA, "tasks": tasks, "shadow": tier != "coverage",
            "frozen": {"minimum_relative_signed_width_gain": .15,
                       "coverage_cp95_upper": .15, "coverage_required_per_profile": 512,
                       "coverage_gap_policy_no_more_failures_than_mvr": True}}


def key(task):
    return tuple(task[x] for x in FIELDS)


def load_manifest(path):
    m = json.loads(path.read_text())
    if m != frozen_manifest(m.get("tier")):
        raise ValueError("manifest differs from frozen tier; do not change after observing outcomes")
    return m


def make_instance(task):
    kind, K, iid = task["kernel"], task["K"], task["instance"]
    rng = np.random.default_rng([20261217, iid, K, 11])
    x = np.sort(rng.uniform(0.0, 1.0, K))
    nu = NU[kind]
    d = math.sqrt(2 * nu) * np.abs(x[:, None] - x[None, :]) / .20
    Kmat = (1 + d + (d * d / 3 if kind == "matern52" else 0.0)) * np.exp(-d)
    support = rng.choice(K, max(2, K // 4), replace=False)
    a = np.zeros(K)
    a[support] = rng.standard_normal(len(support))
    f = Kmat @ a
    f *= B / math.sqrt(float(a @ f))
    return Kmat, f


def c_actual(task):
    cap, attack = task["C_cap"], task["attack"]
    return 0 if attack == "clean" else max(1, cap // 2) if attack == "qa-half-cap" else cap


def targeted(f, arm):
    return float(f[arm]) >= float(f.max())


class QATarget(AdversaryQA):
    def __init__(self, L):
        self.L = L

    def decide(self, ctx):
        return Strike("replace", -self.L) if targeted(ctx.f, ctx.arm) else None


class VAPositive(AdversaryVA):
    def __init__(self, L):
        self.L = L

    def decide(self, ctx):
        if targeted(ctx.f, ctx.arm) and ctx.eps_t > 0.0:
            return Strike("replace", ctx.y_clean - 2 * self.L - .125)
        return None


def attacker(attack, L):
    if attack == "clean":
        return None
    if attack == "va-positive":
        return VAPositive(L)
    if attack in ("qa-target", "qa-half-cap"):
        return QATarget(L)
    raise ValueError("unknown attacker")


def replay_block(task, f, tape, pos, actions, used, L):
    """Clone the same attack state for a fixed, registered episode game.

    The three frozen attackers have no history dependency except budget.
    Shadow walks alter when that budget is consumed, not the latent epsilon.
    """
    cap, at = c_actual(task), task["attack"]
    y, charged = [], []
    for offset, arm in enumerate(actions, 1):
        eps = tape.at(pos + offset)
        z = float(f[arm]) + eps
        fire = (at != "clean" and used < cap and targeted(f, arm)
                and (at != "va-positive" or eps > 0.0))
        if fire:
            z = z - 2 * L - .125 if at == "va-positive" else -L
            used += 1
        y.append(z)
        charged.append(bool(fire))
    return np.asarray(y, np.float64), charged


def signed_width(lo, hi):
    lo, hi = np.asarray(lo), np.asarray(hi)
    if lo.shape != hi.shape or lo.ndim != 2 or lo.shape[0] != lo.shape[1] or len(lo) < 2:
        raise ValueError("expected at least two active arms and a square contrast certificate")
    offdiag = ~np.eye(len(lo), dtype=bool)
    half = (hi[offdiag] - lo[offdiag]) / 2
    if not np.isfinite(half).all() or np.any(half < 0):
        raise ValueError("invalid signed width")
    return float(half.max())


def shadows(task, p, f, tape, audit):
    ans, position, past_charged = [], 0, 0
    for block, ep in enumerate(p.epochs):
        n = ep["n"]
        observed = audit[position:position + n]
        if ep.get("commit_status") == "completed":
            active = np.asarray(ep["active_prev"], dtype=np.int64)
            if len(active) >= 2:
                a = np.array([x.arm for x in observed], dtype=np.int64)
                select = ep["design_selected"]
                alt = ep.get("nominal_mvr_actions")
                if alt is None:
                    if select != "mvr":
                        raise ValueError("GAP selection missing same-state MVR shadow")
                    alt = a
                alt = np.asarray(alt, dtype=np.int64)
                if len(alt) != n or not np.all(np.isin(alt, active)):
                    raise ValueError("invalid pre-y MVR shadow actions")
                y, charged = replay_block(task, f, tape, position, a, past_charged, p.L)
                if not np.array_equal(y, [r.y for r in observed]) or charged != [r.charged for r in observed]:
                    raise RuntimeError("shadow attack/noise replay diverges on the identical actual schedule")
                width = signed_width(ep["lower"], ep["upper"])
                y_alt, charged_alt = replay_block(task, f, tape, position, alt, past_charged, p.L)
                ret = certificate(p.F, active, alt, y_alt, lam=ep["lambda"], B=p.B,
                                  sigma=p.sigma, q=p.q, L=p.L, C_cap=task["C_cap"],
                                  mode="signed", qmax=ep.get("q_mvr") or ep["qmax"])
                width_alt = signed_width(ret["lower"], ret["upper"])
                if select == "mvr" and (not np.array_equal(a, alt) or abs(width - width_alt) > 1e-10):
                    raise RuntimeError("fallback failed same-schedule parity")
                ans.append({**task, "block": block, "n": n, "n_active": len(active),
                            "selected": select, "reason": ep.get("design_reason"), "width_candidate": width,
                            "width_mvr_shadow": width_alt, "gain": 1 - width / width_alt if width_alt > 0 else None,
                            "score_candidate": ep.get("score_gap"), "score_mvr": ep.get("score_mvr"),
                            "q_candidate": ep.get("q_gap"), "q_mvr": ep.get("q_mvr"),
                            "candidate_charged": sum(charged), "mvr_shadow_charged": sum(charged_alt)})
        position += n
        past_charged += sum(r.charged for r in observed)
    return ans


def worker(arg):
    task, keep_shadow = arg
    Kmat, f = make_instance(task)
    tape = NoiseTape.keyed(SIGMA, task["T"], instance=task["instance"], seed=task["replicate"])
    gram_sha = sha(Kmat.astype("<f8").tobytes())
    f_sha = sha(f.astype("<f8").tobytes())
    L = B + SIGMA * math.sqrt(2 * math.log(4 * task["T"] / DELTA))
    bounds, rows = [], []
    for mode in MODES:
        started = time.perf_counter()
        p = GapDirected(Kmat, SIGMA, task["T"], B=B, C_cap=task["C_cap"], delta=DELTA,
                        exponent=1 / (2 * NU[task["kernel"]] + 1), regularization="adaptive",
                        design_mode=mode, store_shadow_actions=(keep_shadow and mode == "gap"))
        env = CountEnv(f, tape, C_actual=c_actual(task), adversary=attacker(task["attack"], L))
        trace = run_count_policy(env, p)
        wall = time.perf_counter() - started
        actions = [arm for arm, _ in trace]
        score = score_run(f, actions, p.epochs, p.active, normalization_B=B)
        if mode == "gap" and keep_shadow:
            bounds = shadows(task, p, f, tape, env.audit)
        rows.append({**task, **score, "policy": mode, "C_actual": c_actual(task), "C_used": env.used,
                     "action_sha": sha(np.asarray(actions, dtype="<i8").tobytes()), "tape_sha": tape.sha256(),
                     "gram_sha": gram_sha, "f_sha": f_sha, "wall_s": wall, "failures": int(p.failures),
                     "active_final": len(p.active), "epochs": len(p.epochs),
                     "selected_gap": sum(e.get("design_selected") == "gap" for e in p.epochs)})
    return rows, bounds


def run(m, out, index, count, workers):
    if not 0 <= index < count or workers < 1:
        raise ValueError("invalid shard/workers")
    tasks = m["tasks"][index::count]
    if not tasks:
        raise ValueError("empty shard")
    h = digest(m)
    out.mkdir(parents=True, exist_ok=False)
    (out / "manifest.sha256").write_text(h + "\n")
    start, nr, nb = time.perf_counter(), 0, 0
    with (out / "raw.jsonl").open("w") as rp, (out / "blocks.jsonl").open("w") as bp:
        args = [(t, m["shadow"]) for t in tasks]
        pool = ProcessPoolExecutor(max_workers=workers) if workers > 1 else None
        try:
            jobs = pool.map(worker, args, chunksize=1) if pool else map(worker, args)
            for i, (rows, blocks) in enumerate(jobs, 1):
                rp.writelines(canon(row) + "\n" for row in rows)
                bp.writelines(canon(row) + "\n" for row in blocks)
                rp.flush()
                bp.flush()
                nr += len(rows)
                nb += len(blocks)
                (out / "progress.txt").write_text(f"{100*i/len(tasks):.1f}%\n")
        finally:
            if pool:
                pool.shutdown()
    write_json(out / "run_meta.json", {"manifest_sha256": h, "shard_index": index, "shard_count": count,
                                       "run_rows": nr, "block_rows": nb, "workers": workers,
                                       "wall_seconds": time.perf_counter() - start})


def read_jsonl(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def cp_upper(fail, n):
    return 1.0 if n == 0 or fail == n else float(beta.ppf(.95, fail + 1, n - fail))


def summarized(m, rows, blocks):
    expected = {(key(t), p) for t in m["tasks"] for p in MODES}
    counts = Counter((key(r), r["policy"]) for r in rows)
    if set(counts) != expected or set(counts.values()) != {1}:
        raise ValueError("missing, extra, or duplicate run keys")
    expected_tasks = {k for k, _ in expected}
    bkeys = Counter((key(b), b["block"]) for b in blocks)
    if any(k not in expected_tasks or n != 1 for (k, _), n in bkeys.items()):
        raise ValueError("bad shadow block keys")
    profiles = defaultdict(list)
    shadow_by_run = defaultdict(list)
    for b in blocks:
        if b["gain"] is not None:
            shadow_by_run[key(b)].append(b["gain"])
    paired = defaultdict(dict)
    for r in rows:
        if not 0 <= r["C_used"] <= r["C_actual"] == c_actual(r) <= r["C_cap"]:
            raise ValueError("count-budget audit mismatch")
        pkey = key(r)[:5]
        profiles[pkey].append(r)
        paired[key(r)][r["policy"]] = r
    if m["shadow"]:
        # Any completed policy run with a scorable epoch must emit a shadow row.
        for k, pp in paired.items():
            if pp["gap"]["pair_total"] > 0 and k not in shadow_by_run:
                raise ValueError("missing comparable GAP shadow run")
    for pair in paired.values():
        a, b = pair["mvr"], pair["gap"]
        if any(a[k] != b[k] for k in ("f_sha", "gram_sha", "tape_sha", "C_cap", "C_actual")):
            raise ValueError("paired public/latent conditions disagree")
    gains = []
    report = {}
    for pkey, members in profiles.items():
        entry = {}
        for mode in MODES:
            rr = [r for r in members if r["policy"] == mode]
            eligible = [r["joint_coverage"] for r in rr if r["joint_coverage"] is not None]
            f = sum(not x for x in eligible)
            entry[mode] = {"runs": len(rr), "scored": len(eligible), "joint_fail": f,
                           "joint_fail_cp95_upper": cp_upper(f, len(eligible)),
                           "null_coverage": len(rr) - len(eligible),
                           "policy_failures": sum(r["failures"] for r in rr),
                           "selected_gap": sum(r["selected_gap"] for r in rr),
                           "runtime_median_s": float(np.median([r["wall_s"] for r in rr]))}
        gids = [float(np.median(v)) for k, v in shadow_by_run.items() if k[:5] == pkey]
        if gids:
            entry["gain_median_pair_blocks_then_runs"] = float(np.median(gids))
            gains.append(entry["gain_median_pair_blocks_then_runs"])
        ds = [p["gap"]["normalized_regret"] - p["mvr"]["normalized_regret"]
              for k, p in paired.items() if k[:5] == pkey]
        entry["regret_diff_mean_gap_minus_mvr"] = float(np.mean(ds))
        entry["regret_diff_median_gap_minus_mvr"] = float(np.median(ds))
        entry["wins_ties_losses"] = [sum(d < -1e-12 for d in ds), sum(abs(d) <= 1e-12 for d in ds), sum(d > 1e-12 for d in ds)]
        entry["runtime_ratio_gap_mvr"] = entry["gap"]["runtime_median_s"] / entry["mvr"]["runtime_median_s"]
        report["|".join(map(str, pkey))] = entry
    aggregate_gain = float(np.median(gains)) if gains else None
    width_met = (aggregate_gain >= m["frozen"]["minimum_relative_signed_width_gain"]) if aggregate_gain is not None else None
    need = m["frozen"]["coverage_required_per_profile"]
    coverage_met = all(
        e["gap"]["scored"] == e["mvr"]["scored"] == need
        and e["gap"]["joint_fail_cp95_upper"] <= m["frozen"]["coverage_cp95_upper"]
        and e["gap"]["joint_fail"] <= e["mvr"]["joint_fail"]
        and not e["gap"]["policy_failures"] and not e["mvr"]["policy_failures"]
        for e in report.values()) if m["tier"] == "coverage" else None
    return {"scope": m["scope"], "tier": m["tier"], "rows": len(rows), "shadow_blocks": len(blocks),
            "total_policy_failures": sum(r["failures"] for r in rows),
            "frozen_width_target_met": width_met if m["tier"] == "mechanism" else None,
            "frozen_s11_target_met": coverage_met, "mechanism_median_equal_profile_gain": aggregate_gain,
            "profiles": report,
            "status_note": "No overall PASS from one tier: require mechanism signed width >=15% AND fresh S11. A width miss does not meet OPERATING_RULES criteria for research FAIL."}


def merge(m, out, dirs):
    h = digest(m)
    metas = [json.loads((p / "run_meta.json").read_text()) for p in dirs]
    counts = {x["shard_count"] for x in metas}
    if len(counts) != 1 or sorted(x["shard_index"] for x in metas) != list(range(next(iter(counts)))):
        raise ValueError("incomplete or duplicate shard list")
    rows, blocks = [], []
    for p, meta in zip(dirs, metas):
        rr, bb = read_jsonl(p / "raw.jsonl"), read_jsonl(p / "blocks.jsonl")
        if ((p / "manifest.sha256").read_text().strip() != h or meta["manifest_sha256"] != h
                or len(rr) != meta["run_rows"] or len(bb) != meta["block_rows"]):
            raise ValueError("shard hash or row count mismatch")
        claimed = {key(t) for t in m["tasks"][meta["shard_index"]::meta["shard_count"]]}
        if {key(r) for r in rr} != claimed or not {key(b) for b in bb} <= claimed:
            raise ValueError("rows in wrong shard")
        rows.extend(rr)
        blocks.extend(bb)
    summary = summarized(m, rows, blocks)
    out.mkdir(parents=True, exist_ok=False)
    for name, data in (("raw", rows), ("blocks", blocks)):
        (out / (name + ".jsonl")).write_text("".join(canon(r) + "\n" for r in data))
    (out / "manifest.sha256").write_text(h + "\n")
    write_json(out / "summary.json", summary)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("--tier", required=True, choices=("check", "mechanism", "coverage"))
    m.add_argument("--output", required=True, type=Path)
    for command in ("run", "merge"):
        q = sub.add_parser(command)
        q.add_argument("--manifest", required=True, type=Path)
        q.add_argument("--out", required=True, type=Path)
        if command == "run":
            q.add_argument("--shard-index", type=int, default=0)
            q.add_argument("--shard-count", type=int, default=1)
            q.add_argument("--workers", type=int, default=1)
        else:
            q.add_argument("shard_dirs", nargs="+", type=Path)
    a = p.parse_args()
    if a.cmd == "manifest":
        write_json(a.output, frozen_manifest(a.tier))
    else:
        data = load_manifest(a.manifest)
        if a.cmd == "run":
            run(data, a.out, a.shard_index, a.shard_count, a.workers)
        else:
            merge(data, a.out, a.shard_dirs)


if __name__ == "__main__":
    main()
