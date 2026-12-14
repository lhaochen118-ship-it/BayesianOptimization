"""Kaggle CPU job in the ORIGINAL RCGP environment (uv sync @ pinned commit) running a command from this repo.
Placeholders: __COMMIT__, __CMD__ (use $PY for the RCGP-env python). Outputs -> /kaggle/working/out"""
import subprocess, sys, os, json, time
COMMIT = "__COMMIT__"
CMD = "__CMD__"
PIN = "68bd978dfe4de28aed02184efc64ea343cfa9afc"
os.makedirs("/kaggle/working/out", exist_ok=True)
def sh(c):
    return subprocess.run(c, shell=True, stdout=open("/kaggle/working/out/job.log", "a"), stderr=subprocess.STDOUT).returncode
t = time.time(); rc = {}
rc["clone"] = sh(f"git clone -q https://github.com/lhaochen118-ship-it/BayesianOptimization.git /kaggle/temp/repo && cd /kaggle/temp/repo && git checkout -q {COMMIT}")
rc["rcgp"] = sh(f"git clone -q https://github.com/EZZERG/RCGP.git /kaggle/temp/RCGP && cd /kaggle/temp/RCGP && git checkout -q {PIN}")
rc["uv"] = sh(f"{sys.executable} -m pip install -q uv swig && cd /kaggle/temp/RCGP && uv sync -q")
env = "RCGP_ROOT=/kaggle/temp/RCGP PYTHONPATH=/kaggle/temp/repo/src PY=/kaggle/temp/RCGP/.venv/bin/python"
rc["run"] = sh(f"cd /kaggle/temp/repo && {env} bash -c '{CMD}'")
rc["nproc"] = os.cpu_count(); rc["seconds"] = time.time() - t
json.dump(rc, open("/kaggle/working/out/rc.json", "w"))
