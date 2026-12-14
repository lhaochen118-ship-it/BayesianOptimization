"""Minimal Kaggle job launcher / watchdog for this project.

Credentials are never stored in the repo. Accounts are read from the file named by
the BO_KAGGLE_ACCOUNTS env var: one "username TOKEN" pair per line.

Usage:
  python tools/kaggle_ops.py push   <acct_idx> <slug> <script.py> [--gpu]
  python tools/kaggle_ops.py status <acct_idx> <slug>
  python tools/kaggle_ops.py fetch  <acct_idx> <slug> <dest_dir>
  python tools/kaggle_ops.py watch  <jobs.json>      # queue>10min -> delete + re-push

Operating rule: a session queued (not running) for more than 10 minutes is deleted
and pushed again (OPERATING_RULES.md section 2).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

QUEUE_LIMIT_S = 600


def _accounts():
    path = os.environ["BO_KAGGLE_ACCOUNTS"]
    with open(path) as fh:
        return [ln.split() for ln in fh if ln.strip()]


def _env(idx: int):
    user, token = _accounts()[idx - 1]
    env = dict(os.environ)
    env["KAGGLE_USERNAME"] = user
    env["KAGGLE_API_TOKEN"] = token
    cfg = os.path.join(tempfile.gettempdir(), f"kagcfg{idx}")
    os.makedirs(cfg, exist_ok=True)
    env["KAGGLE_CONFIG_DIR"] = cfg
    return user, env


def _run(args, env):
    r = subprocess.run(["kaggle", *args], env=env, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def push(idx: int, slug: str, script: str, gpu: bool = False, extra_files=()):
    user, env = _env(idx)
    d = tempfile.mkdtemp()
    shutil.copy(script, os.path.join(d, "main.py"))
    for f in extra_files:
        shutil.copy(f, d)
    meta = {
        "id": f"{user}/{slug}",
        "title": slug,
        "code_file": "main.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": gpu,
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
    }
    with open(os.path.join(d, "kernel-metadata.json"), "w") as fh:
        json.dump(meta, fh)
    return _run(["kernels", "push", "-p", d], env)


def status(idx: int, slug: str) -> str:
    user, env = _env(idx)
    rc, out = _run(["kernels", "status", f"{user}/{slug}"], env)
    low = out.lower()
    for s in ("queued", "running", "complete", "error", "cancel"):
        if s in low:
            return s
    return "unknown:" + out[-200:]


def fetch(idx: int, slug: str, dest: str):
    user, env = _env(idx)
    os.makedirs(dest, exist_ok=True)
    return _run(["kernels", "output", f"{user}/{slug}", "-p", dest, "-o"], env)


def delete(idx: int, slug: str):
    user, env = _env(idx)
    return _run(["kernels", "delete", f"{user}/{slug}", "-y"], env)


def watch(jobs_path: str, poll_s: int = 60):
    """jobs.json: [{"acct":1,"slug":"...","script":"...","gpu":false}]. Returns when all done."""
    jobs = json.load(open(jobs_path))
    t0 = {j["slug"]: time.time() for j in jobs}
    final = {}
    while len(final) < len(jobs):
        for j in jobs:
            s = j["slug"]
            if s in final:
                continue
            st = status(j["acct"], s)
            if st in ("complete", "error", "cancel"):
                final[s] = st
                print(f"[kaggle] {s}: {st}", flush=True)
            elif st == "queued" and time.time() - t0[s] > QUEUE_LIMIT_S:
                delete(j["acct"], s)
                time.sleep(5)
                push(j["acct"], s, j["script"], j.get("gpu", False))
                t0[s] = time.time()
                print(f"[kaggle] {s}: queued >10min -> re-pushed", flush=True)
            elif st == "running":
                t0[s] = float("inf")  # never re-push a running job
        time.sleep(poll_s)
    return final


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    if cmd == "push":
        print(push(int(a[0]), a[1], a[2], gpu="--gpu" in a)[1])
    elif cmd == "status":
        print(status(int(a[0]), a[1]))
    elif cmd == "fetch":
        print(fetch(int(a[0]), a[1], a[2])[1])
    elif cmd == "watch":
        print(json.dumps(watch(a[0])))


def make_repo_job(commit: str, cmd: str, dest: str) -> str:
    tpl = open(os.path.join(os.path.dirname(__file__), "..", "jobs", "kaggle", "repo_job_template.py")).read()
    open(dest, "w").write(tpl.replace("__COMMIT__", commit).replace("__CMD__", cmd))
    return dest


def make_rcgp_job(commit: str, cmd: str, dest: str) -> str:
    tpl = open(os.path.join(os.path.dirname(__file__), "..", "jobs", "kaggle", "rcgp_env_job_template.py")).read()
    open(dest, "w").write(tpl.replace("__COMMIT__", commit).replace("__CMD__", cmd))
    return dest
