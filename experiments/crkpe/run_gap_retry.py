"""Predeclared GAP-DESIGN retry: stock MVR and two frozen alternatives.

Candidate traces share objective and latent noise. An independent MVR
counterfactual from each candidate's own pre-y epoch state isolates design
width from prior elimination. Never reruns legacy profiles or blind seeds.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import importlib
import inspect
import json
import math
import os
from pathlib import Path
import sys
import time

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np

ROOT = Path(os.environ.get("BO_REPO", str(Path(__file__).resolve().parents[2])))
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from bo_research.corruption.count_protocol import CountEnv, NoiseTape, run_count_policy
from bo_research.crkpe.prototype import CRKPE, certificate
from experiments.crkpe.analyze import score_run
from experiments.crkpe import run_gap_design as common

B, SIGMA, DELTA = common.B, common.SIGMA, common.DELTA
BASE = "dfd7a81ed959591397d535e6d60d8586736a665f"
CANDIDATES = ("v2-envelope", "v3-gap")
MODES = ("mvr", *CANDIDATES)
ATTACKS = ("clean", "qa-target", "va-positive", "qa-half-cap")
PROFILE = ("regime", "kernel", "K", "T", "C_cap", "attack")
KEY = (*PROFILE, "instance", "replicate")
REGIMES = (("rkhs", "matern32"), ("rkhs", "matern52"),
           ("near-tie-correlated", "matern32"), ("near-tie-separated", "matern32"))
REGIME_S11 = (("rkhs", "matern32"), ("near-tie-correlated", "matern32"))


def frozen_manifest(tier):
    if tier == "check":
        specs, K, T, caps, ids, attacks = REGIMES, 8, 63, (8,), range(934001, 934003), ATTACKS
    elif tier == "retry":
        specs, K, T, caps, ids, attacks = REGIMES, 32, 1023, (8, 64), range(935001, 935007), ATTACKS
    elif tier == "coverage":
        specs, K, T, caps, ids, attacks = REGIME_S11, 4, 63, (3,), range(936001, 936513), ATTACKS
    else:
        raise ValueError("unknown tier")
    tasks = [dict(zip(KEY, (r, kernel, K, T, cap, attack, iid, 0)))
             for (r, kernel) in specs for cap in caps for attack in attacks for iid in ids]
    for task in tasks:
        if task["regime"] != "rkhs":
            task["gap"] = .025
    return {
        "schema": "gap-design-retry-v2-v3-v1", "tier": tier, "base_commit": BASE, "tasks": tasks,
        "scope": "fresh finite single-thread BLAS exploratory retry; no blind or regret efficacy claim",
        "shadow": tier != "coverage", "B": B, "sigma": SIGMA, "delta": DELTA,
        "frozen": {
            "primary": "median across profiles of median across runs of median across completed same-state shadow blocks",
            "width_measure": "maximum off-diagonal actual signed contrast half-width; fallback gains zero",
            "minimum_relative_signed_width_gain": .15, "coverage_cp95_upper": .15,
            "coverage_required_per_profile": 512, "coverage_gap_policy_no_more_failures_than_mvr": True,
            "zero_denominator": "null; cannot silently omit runs or profiles from primary gate",
            "data": "prior exact historical generator on fresh instance IDs; two near-tie topologies use same target gap",
        },
    }


def key(r):
    return tuple(r[k] for k in KEY)


def profile(r):
    return tuple(r[k] for k in PROFILE)


def load_manifest(path):
    m = json.loads(path.read_text())
    if m != frozen_manifest(m.get("tier")):
        raise ValueError("manifest differs from frozen retry declaration")
    return m


@lru_cache(None)
def modules():
    if overlay := os.environ.get("GAP2_DEV_OVERLAY"):
        # Tests only: packages loaded from the unmodified base tree, then
        # additional files appended. Production packages use no overlay.
        srcp, expp = overlay.split(os.pathsep)
        import bo_research.crkpe
        import experiments.crkpe
        bo_research.crkpe.__path__.append(srcp)
        if hasattr(experiments.crkpe.__path__, "append"):
            experiments.crkpe.__path__.append(expp)
    p = importlib.import_module("bo_research.crkpe.gap_policy_v2")
    g = importlib.import_module("bo_research.crkpe.gap_exchange")
    d = importlib.import_module("experiments.crkpe.gap2_data")
    return {"mvr": CRKPE, "v2-envelope": p.AllPairEnvelope, "v3-gap": g.GapExchange}, d


def source_hashes():
    policies, data = modules()
    files = {"runner": __file__, "prior_driver": inspect.getsourcefile(common.make_instance),
             "v2_envelope": inspect.getsourcefile(policies["v2-envelope"]),
             "v3_gap": inspect.getsourcefile(policies["v3-gap"]), "data": data.__file__,
             "mvr_prototype": inspect.getsourcefile(CRKPE),
             "count_protocol": inspect.getsourcefile(run_count_policy), "scorer": inspect.getsourcefile(score_run)}
    return {k: common.sha(Path(v).read_bytes()) for k, v in files.items()}


def finite_or_none(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else None


def shadows(task, name, p, f, tape, audit):
    ans, position, past_charged = [], 0, 0
    planted = np.argsort(-f, kind="stable")[:2].tolist() if task["regime"].startswith("near-tie") else None
    for block, ep in enumerate(p.epochs):
        n = int(ep["n"])
        observed = audit[position:position + n]
        if len(observed) != n:
            raise ValueError("epoch lengths do not match evaluator transcript")
        if ep.get("commit_status") == "completed":
            active = np.asarray(ep["active_prev"], dtype=np.int64)
            if len(active) >= 2:
                a = np.array([x.arm for x in observed], np.int64)
                chosen = ep["design_selected"]
                alt = ep.get("nominal_mvr_actions")
                if alt is None and chosen == "mvr":
                    alt = a
                alt = np.asarray(alt, dtype=np.int64)
                if alt.ndim != 1 or len(alt) != n or not np.all(np.isin(alt, active)):
                    raise ValueError("required pre-y MVR shadow is unavailable or invalid")
                yc, charged = common.replay_block(task, f, tape, position, a, past_charged, p.L)
                if not np.array_equal(yc, [r.y for r in observed]) or charged != [r.charged for r in observed]:
                    raise RuntimeError("exact actual schedule replay failed")
                width = common.signed_width(ep["lower"], ep["upper"])
                y0, mvr_charged = common.replay_block(task, f, tape, position, alt, past_charged, p.L)
                cf = certificate(p.F, active, alt, y0, lam=ep["lambda"], B=p.B, sigma=p.sigma, q=p.q,
                                 L=p.L, C_cap=p.C_cap, mode="signed", qmax=ep.get("q_mvr") or ep["qmax"])
                width0 = common.signed_width(cf["lower"], cf["upper"])
                ceiling, worst_pre = finite_or_none(ep.get("ceiling_ref")), finite_or_none(ep.get("worst_all_gap"))
                if chosen == "mvr" and (not np.array_equal(a, alt) or not math.isclose(width, width0, rel_tol=1e-10, abs_tol=1e-10)):
                    raise RuntimeError("same-state MVR fallback differs from stock machine")
                if chosen == "gap":
                    if ceiling is None or worst_pre is None:
                        raise RuntimeError("selected candidate lacks unnormalized all-pair ceiling audit")
                    tol = 1e-9 * max(1., ceiling, worst_pre)
                    if worst_pre > ceiling + tol or width > worst_pre + tol:
                        raise RuntimeError("selected candidate violates all-pair ceiling")
                top_width = top_width0 = None
                if planted is not None and set(planted).issubset(active):
                    i, j = [int(np.flatnonzero(active == t)[0]) for t in planted]
                    top_width = float((ep["upper"][i, j] - ep["lower"][i, j]) / 2)
                    top_width0 = float((cf["upper"][i, j] - cf["lower"][i, j]) / 2)
                qgap = finite_or_none(ep.get("q_gap"))
                s_mvr, s_gap = finite_or_none(ep.get("score_mvr")), finite_or_none(ep.get("score_gap"))
                ambiguity_gap = finite_or_none(ep.get("ambiguity_score_gap"))
                ambiguity_mvr = finite_or_none(ep.get("ambiguity_score_mvr"))
                ans.append({**task, "policy": name, "block": block, "n": n, "n_active": len(active),
                            "selected": chosen, "reason": ep.get("design_reason"), "width_candidate": width,
                            "width_mvr_shadow": width0, "gain": (0.0 if chosen == "mvr" else 1 - width / width0) if width0 > 0 else None,
                            "proposal_objective": s_gap, "mvr_objective": s_mvr,
                            "proposal_objective_gain": 1 - s_gap / s_mvr if s_gap is not None and s_mvr is not None and s_mvr > 0 else None,
                            "proposal_ambiguity_score": ambiguity_gap, "mvr_ambiguity_score": ambiguity_mvr,
                            "proposal_ambiguity_gain": 1 - ambiguity_gap / ambiguity_mvr if ambiguity_gap is not None and ambiguity_mvr is not None and ambiguity_mvr > 0 else None,
                            "planted_top2_width": top_width, "planted_top2_width_mvr_shadow": top_width0,
                            "planted_top2_gain_EXTRA": 1 - top_width / top_width0 if top_width0 is not None and top_width0 > 0 else None,
                            "strict_positive_lower_count": int(np.count_nonzero(ep["lower"] > 1e-10)),
                            "strict_positive_lower_count_mvr_shadow": int(np.count_nonzero(cf["lower"] > 1e-10)),
                            "proposal_objective_identity": ("max_exact_all_pair_envelope" if name == "v2-envelope"
                                                            else "median_symmetric_full_pair_radius"),
                            "q_mvr": finite_or_none(ep.get("q_mvr")), "q_gap": qgap,
                            "ceiling_ref": ceiling, "worst_all_gap": worst_pre,
                            "selected_worst_all": finite_or_none(ep.get("selected_worst_all")),
                            "candidate_charged": sum(charged), "mvr_shadow_charged": sum(mvr_charged)})
        position += n
        past_charged += sum(r.charged for r in observed)
    return ans


def worker(arg):
    task, keep_shadow = arg
    policies, data = modules()
    Kmat, f = common.make_instance(task) if task["regime"] == "rkhs" else data.make_instance(task)
    f = np.asarray(f, np.float64)
    Kmat = np.asarray(Kmat, np.float64)
    if Kmat.shape != (task["K"], task["K"]) or f.shape != (task["K"],):
        raise ValueError("instance has incorrect shape")
    tape = NoiseTape.keyed(SIGMA, task["T"], instance=task["instance"], seed=task["replicate"])
    gram_sha, f_sha = [common.sha(x.astype("<f8").tobytes()) for x in (Kmat, f)]
    L = B + SIGMA * math.sqrt(2 * math.log(4 * task["T"] / DELTA))
    obj_gap = float(np.sort(f)[-1] - np.sort(f)[-2])
    rows, bounds = [], []
    # Latin rotation by instance ID avoids a systematic order advantage in timing.
    rotate = task["instance"] % len(MODES)
    modes = MODES[rotate:] + MODES[:rotate]
    for mode in modes:
        opt = dict(B=B, C_cap=task["C_cap"], delta=DELTA, regularization="adaptive",
                   exponent=1 / (2 * common.NU[task["kernel"]] + 1))
        start, cpu0 = time.perf_counter(), time.process_time()
        if mode == "mvr":
            p = policies[mode](Kmat, SIGMA, task["T"], mode="signed", **opt)
        else:
            p = policies[mode](Kmat, SIGMA, task["T"], design_mode="gap", store_shadow_actions=keep_shadow, **opt)
        env = CountEnv(f, tape, C_actual=common.c_actual(task), adversary=common.attacker(task["attack"], L))
        trace = run_count_policy(env, p)
        wall, cpu = time.perf_counter() - start, time.process_time() - cpu0
        actions = [a for a, _ in trace]
        score = score_run(f, actions, p.epochs, p.active, normalization_B=B)
        if keep_shadow and mode != "mvr":
            bounds.extend(shadows(task, mode, p, f, tape, env.audit))
        rows.append({**task, **score, "policy": mode, "C_actual": common.c_actual(task), "C_used": env.used,
                     "action_sha": common.sha(np.asarray(actions, dtype="<i8").tobytes()), "tape_sha": tape.sha256(),
                     "gram_sha": gram_sha, "f_sha": f_sha, "top_two_gap": obj_gap,
                     "wall_s": wall, "cpu_s": cpu, "failures": int(p.failures),
                     "arm_recommended": int(p.recommend()), "active_final": len(p.active), "epochs": len(p.epochs),
                     "selected_gap": sum(e.get("design_selected") == "gap" for e in p.epochs)})
    return sorted(rows, key=lambda row: MODES.index(row["policy"])), bounds


def run(m, out, index, count, workers):
    if not 0 <= index < count or workers < 1:
        raise ValueError("invalid shard/workers")
    tasks = m["tasks"][index::count]
    if not tasks:
        raise ValueError("empty shard")
    source = source_hashes()
    h = common.digest(m)
    out.mkdir(parents=True, exist_ok=False)
    (out / "manifest.sha256").write_text(h + "\n")
    start, nr, nb = time.perf_counter(), 0, 0
    with (out / "raw.jsonl").open("w") as rp, (out / "blocks.jsonl").open("w") as bp:
        args = [(t, m["shadow"]) for t in tasks]
        pool = ProcessPoolExecutor(max_workers=workers) if workers > 1 else None
        try:
            jobs = pool.map(worker, args, chunksize=1) if pool else map(worker, args)
            for i, (rows, blocks) in enumerate(jobs, 1):
                rp.writelines(common.canon(row) + "\n" for row in rows)
                bp.writelines(common.canon(row) + "\n" for row in blocks)
                rp.flush()
                bp.flush()
                nr += len(rows)
                nb += len(blocks)
                (out / "progress.txt").write_text(f"{100*i/len(tasks):.1f}%\n")
        finally:
            if pool:
                pool.shutdown()
    common.write_json(out / "run_meta.json", {"manifest_sha256": h, "source_sha256": source,
                                              "base_commit": BASE, "shard_index": index, "shard_count": count,
                                              "run_rows": nr, "block_rows": nb, "workers": workers,
                                              "wall_seconds": time.perf_counter() - start})


def median(x):
    return float(np.median(x)) if len(x) else None


def summarize(m, rows, blocks):
    expected = {key(t) for t in m["tasks"]}
    observed = Counter((key(r), r["policy"]) for r in rows)
    if set(observed) != {(k, p) for k in expected for p in MODES} or set(observed.values()) != {1}:
        raise ValueError("missing, extra, or duplicate matched policy rows")
    bcounts = Counter((key(row), row["policy"], row["block"]) for row in blocks)
    if any(k not in expected or p not in CANDIDATES or v != 1 for (k, p, _), v in bcounts.items()):
        raise ValueError("invalid block keys")
    paired, groups, by_bl = defaultdict(dict), defaultdict(set), defaultdict(list)
    for r in rows:
        if not 0 <= r["C_used"] <= r["C_actual"] == common.c_actual(r) <= r["C_cap"]:
            raise ValueError("count budget mismatch")
        paired[key(r)][r["policy"]] = r
        groups[profile(r)].add(key(r))
    for b in blocks:
        by_bl[(key(b), b["policy"])].append(b)
    for k, rep in paired.items():
        base = rep["mvr"]
        for cand in CANDIDATES:
            cand_row = rep[cand]
            if any(base[q] != cand_row[q] for q in ("f_sha", "gram_sha", "tape_sha", "C_actual", "C_cap", "top_two_gap")):
                raise ValueError("paired public/latent conditions disagree")
            if m["shadow"] and cand_row["pair_total"] > 0 and not by_bl[(k, cand)]:
                raise ValueError("a scorable run has no matched signed-width shadow")
    profiles = {}
    for pr, keys in sorted(groups.items()):
        these = [paired[k] for k in sorted(keys)]
        listed = {}
        for name in MODES:
            rr = [p[name] for p in these]
            valid = [r["joint_coverage"] for r in rr if r["joint_coverage"] is not None]
            fail = sum(not x for x in valid)
            item = {"n": len(rr), "joint_scored": len(valid), "joint_fail": fail,
                    "joint_null": len(rr) - len(valid), "joint_fail_cp95_upper": common.cp_upper(fail, len(valid)),
                    "policy_failures": sum(r["failures"] for r in rr), "invalid_epochs": sum(r["invalid_epochs"] for r in rr),
                    "selected_gap": sum(r["selected_gap"] for r in rr), "wall_median_s": median([r["wall_s"] for r in rr]),
                    "cpu_median_s": median([r["cpu_s"] for r in rr]), "top_two_gap_median": median([r["top_two_gap"] for r in rr]),
                    "regret_median": median([r["regret"] for r in rr])}
            if name in CANDIDATES:
                ds = [p[name]["normalized_regret"] - p["mvr"]["normalized_regret"] for p in these]
                shadow = [by_bl[(k, name)] for k in sorted(keys)]
                run_gains = [median([b["gain"] for b in rs if b["gain"] is not None]) for rs in shadow]
                all_blocks = [b for rs in shadow for b in rs]
                real = [x for x in run_gains if x is not None]
                item.update({
                    "signed_gain": median(real),
                    "shadow_scored_runs": len(real),
                    "shadow_null_runs": len(run_gains) - len(real),
                    "blocks": len(all_blocks),
                    "fallback_blocks": sum(b["selected"] == "mvr" for b in all_blocks),
                    "proposal_objective_gain_median": median([b["proposal_objective_gain"] for b in all_blocks
                                                               if b["proposal_objective_gain"] is not None]),
                    "proposal_ambiguity_gain_median_EXTRA": median([b["proposal_ambiguity_gain"] for b in all_blocks
                                                                      if b["proposal_ambiguity_gain"] is not None]),
                    "planted_top2_gain_median_EXTRA": median([b["planted_top2_gain_EXTRA"] for b in all_blocks
                                                               if b["planted_top2_gain_EXTRA"] is not None]),
                    "planted_top2_comparable_blocks_EXTRA": sum(b["planted_top2_gain_EXTRA"] is not None for b in all_blocks),
                    "strict_positive_lower_count_candidate_EXTRA": sum(b["strict_positive_lower_count"] for b in all_blocks),
                    "strict_positive_lower_count_mvr_shadow_EXTRA": sum(b["strict_positive_lower_count_mvr_shadow"] for b in all_blocks),
                    "realized_gain_selected_only_median_EXTRA": median([b["gain"] for b in all_blocks
                                                                       if b["selected"] == "gap" and b["gain"] is not None]),
                    "width_candidate_median": median([b["width_candidate"] for b in all_blocks]),
                    "width_mvr_shadow_median": median([b["width_mvr_shadow"] for b in all_blocks]),
                    "mean_normalized_regret_diff": float(np.mean(ds)),
                    "median_normalized_regret_diff": median(ds),
                    "wins_ties_losses": [sum(d < -1e-12 for d in ds), sum(abs(d) <= 1e-12 for d in ds),
                                         sum(d > 1e-12 for d in ds)],
                    "runtime_cpu_ratio_vs_mvr": item["cpu_median_s"] / median([p["mvr"]["cpu_s"] for p in these]),
                })
            listed[name] = item
        profiles["|".join(map(str, pr))] = listed
    decisions = {}
    for name in CANDIDATES:
        pp = [x[name] for x in profiles.values()]
        gains = [x["signed_gain"] for x in pp if x["signed_gain"] is not None]
        complete = (len(gains) == len(pp) and not any(x["shadow_null_runs"] or x["policy_failures"] or x["invalid_epochs"] for x in pp))
        rel = median(gains)
        threshold = m["frozen"]["minimum_relative_signed_width_gain"]
        width_met = bool(complete and rel >= threshold) if m["tier"] == "retry" else None
        n_req = m["frozen"]["coverage_required_per_profile"]
        s11 = all(q[name]["joint_scored"] == q["mvr"]["joint_scored"] == n_req
                  and q[name]["joint_fail_cp95_upper"] <= m["frozen"]["coverage_cp95_upper"]
                  and q[name]["joint_fail"] <= q["mvr"]["joint_fail"]
                  and not q[name]["policy_failures"] and not q[name]["invalid_epochs"]
                  for q in profiles.values()) if m["tier"] == "coverage" else None
        if m["tier"] == "check":
            note = "CHECK_ONLY"
        elif m["tier"] == "coverage":
            note = "S11_PASS" if s11 else "S11_HOLD"
        elif not complete:
            note = "INCONCLUSIVE"
        elif width_met:
            note = "WIDTH_PASS_PENDING_S11"
        else:
            note = "WEAK-NEG -> VARIANTS"
        decisions[name] = {"status": note, "median_equal_profile_signed_gain": rel,
                           "frozen_width_target_met": width_met, "frozen_s11_target_met": s11,
                           "profiles_with_signed_gain": len(gains), "declared_profiles": len(pp),
                           "total_policy_failures": sum(x["policy_failures"] for x in pp)}
    return {"scope": m["scope"], "tier": m["tier"], "base_commit": BASE,
            "runs": len(rows), "shadow_blocks": len(blocks), "decisions": decisions, "profiles": profiles,
            "status_note": "The 15% frozen signed-width threshold is unchanged. Separate coverage required; no automatic FAIL. Do not characterize regret winners from this mechanism screen."}


def merge(m, out, dirs):
    h = common.digest(m)
    source = source_hashes()
    meta = [json.loads((p / "run_meta.json").read_text()) for p in dirs]
    counts = {x["shard_count"] for x in meta}
    if len(counts) != 1 or sorted(x["shard_index"] for x in meta) != list(range(next(iter(counts)))):
        raise ValueError("incomplete or duplicate shard list")
    rows, blocks = [], []
    for p, info in zip(dirs, meta):
        rr, bb = common.read_jsonl(p / "raw.jsonl"), common.read_jsonl(p / "blocks.jsonl")
        if ((p / "manifest.sha256").read_text().strip() != h or info["manifest_sha256"] != h
                or info["source_sha256"] != source or len(rr) != info["run_rows"] or len(bb) != info["block_rows"]):
            raise ValueError("shard hash, source fingerprint or row count mismatch")
        claimed = {key(t) for t in m["tasks"][info["shard_index"]::info["shard_count"]]}
        if {key(r) for r in rr} != claimed or not {key(b) for b in bb} <= claimed:
            raise ValueError("tasks in wrong shard")
        rows.extend(rr)
        blocks.extend(bb)
    summary = summarize(m, rows, blocks)
    out.mkdir(parents=True, exist_ok=False)
    for name, data in (("raw", rows), ("blocks", blocks)):
        (out / (name + ".jsonl")).write_text("".join(common.canon(r) + "\n" for r in data))
    (out / "manifest.sha256").write_text(h + "\n")
    common.write_json(out / "summary.json", summary)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("--tier", required=True, choices=("check", "retry", "coverage"))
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
        common.write_json(a.output, frozen_manifest(a.tier))
    elif a.cmd == "run":
        run(load_manifest(a.manifest), a.out, a.shard_index, a.shard_count, a.workers)
    else:
        merge(load_manifest(a.manifest), a.out, a.shard_dirs)


if __name__ == "__main__":
    main()
