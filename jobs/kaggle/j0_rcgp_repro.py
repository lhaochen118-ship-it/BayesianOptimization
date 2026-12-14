"""J0 - Official RCGP reproduction (Kaggle CPU job).

Clones the official RCGP repo at the pinned commit, installs its original environment
with uv, runs the original unit tests and the original Forrester adversarial script
WITHOUT modifying upstream source. Artifacts are written to /kaggle/working/J0.
"""
import json, os, platform, subprocess, sys, time, shutil, glob

PIN = "68bd978dfe4de28aed02184efc64ea343cfa9afc"
OUT = "/kaggle/working/J0"
os.makedirs(OUT, exist_ok=True)
status = {"pinned_commit": PIN, "steps": {}}


def sh(name, cmd, cwd=None, timeout=None):
    t = time.time()
    with open(f"{OUT}/{name}.log", "w") as log:
        try:
            rc = subprocess.run(cmd, shell=True, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                                timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
    status["steps"][name] = {"rc": rc, "seconds": round(time.time() - t, 1)}
    json.dump(status, open(f"{OUT}/status_raw.json", "w"), indent=1)
    return rc


sh("install_uv", f"{sys.executable} -m pip install -q uv swig")
sh("clone", f"git clone -q https://github.com/EZZERG/RCGP.git /kaggle/temp/RCGP && cd /kaggle/temp/RCGP && git checkout -q {PIN} && git rev-parse HEAD")
R = "/kaggle/temp/RCGP"
sh("uv_sync", "uv sync", cwd=R, timeout=3600)
sh("pytest", "uv run pytest tests -q", cwd=R, timeout=3600)
sh("forrester_adversarial", "uv run python experiments/synthetic/forrester_adversarial.py", cwd=R, timeout=10 * 3600)
sh("env_freeze", f"uv pip freeze > {OUT}/environment.txt; uv run python -V >> {OUT}/environment.txt; nproc >> {OUT}/environment.txt; lscpu | head -20 >> {OUT}/environment.txt", cwd=R)
sh("git_status_upstream", f"git status --porcelain > {OUT}/upstream_git_status.txt", cwd=R)
for d in glob.glob(f"{R}/artifacts/*"):
    shutil.copytree(d, f"{OUT}/artifacts/{os.path.basename(d)}", dirs_exist_ok=True)
status["platform"] = platform.platform()
json.dump(status, open(f"{OUT}/status_raw.json", "w"), indent=1)
