"""Per-test artifact contract (docs/08): config, manifest, raw csv, aggregates, diagnostics, status."""
from __future__ import annotations

import datetime as _dt
import json
import os
import platform
import subprocess
import sys

import yaml

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat()


def manifest(test_id: str, run_id: str, config_path: str, seed: int, notes=None, **extra) -> dict:
    m = {
        "test_id": test_id, "run_id": run_id, "git_commit": git_commit(), "config_path": config_path,
        "seed": int(seed), "python_version": sys.version.split()[0], "platform": platform.platform(),
        "device": "cpu", "cuda_version": None, "notes": notes or [],
    }
    for mod in ("torch", "botorch", "gpytorch"):
        try:
            m[f"{mod}_version"] = __import__(mod).__version__
        except Exception:
            pass
    m.update(extra)
    return m


class TestDir:
    def __init__(self, test_id: str, root: str = None):
        self.test_id = test_id
        self.dir = os.path.join(root or os.path.join(REPO, "results"), test_id)
        os.makedirs(os.path.join(self.dir, "figures"), exist_ok=True)
        self.start = now()

    def path(self, name):
        return os.path.join(self.dir, name)

    def write_config(self, cfg: dict):
        with open(self.path("config.yaml"), "w") as fh:
            yaml.safe_dump(cfg, fh, sort_keys=False)

    def write_json(self, name, obj):
        with open(self.path(name), "w") as fh:
            json.dump(obj, fh, indent=1, default=float)

    def write_manifest(self, seed_base: int, notes=None, **extra):
        m = manifest(self.test_id, f"{self.test_id}-{self.start}", f"results/{self.test_id}/config.yaml",
                     seed_base, notes, start_time_utc=self.start, end_time_utc=now(), **extra)
        self.write_json("run_manifest.json", m)

    def write_status(self, status, hypothesis, seeds, total_runs, failed_runs, limitations, next_jobs, **extra):
        arts = sorted(os.path.relpath(os.path.join(dp, f), REPO)
                      for dp, _, fs in os.walk(self.dir) for f in fs)
        st = {"test_id": self.test_id, "status": status, "hypothesis": hypothesis, "seeds": int(seeds),
              "total_runs": int(total_runs), "failed_runs": int(failed_runs), "artifacts": arts,
              "limitations": limitations, "next_jobs_allowed": next_jobs, "commit": git_commit(),
              "timestamp_utc": now()}
        st.update(extra)
        self.write_json("status.json", st)
        return st
