"""Generic Kaggle CPU job: clone this repo at a pinned commit and run one command. Outputs -> /kaggle/working/out"""
import subprocess, sys, os, json, time
COMMIT = "ec9f57e76ec36758551285fc9f6d19bacad3ef35"
CMD = "OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python experiments/frpe_finite_screen.py F17 4 shard=2/7; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python experiments/frpe_finite_screen.py F18 4 shard=2/7; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python experiments/frpe_finite_screen.py F19 4 shard=2/7; cp results/FRPE/F1[789]/shards/*.csv /kaggle/working/out/ ; for t in F17 F18 F19; do mkdir -p /kaggle/working/out/$t; cp results/FRPE/$t/shards/*.csv /kaggle/working/out/$t/; done"
os.makedirs("/kaggle/working/out", exist_ok=True)
def sh(c):
    return subprocess.run(c, shell=True, stdout=open("/kaggle/working/out/job.log", "a"), stderr=subprocess.STDOUT).returncode
t = time.time()
rc = {"clone": sh(f"git clone -q https://github.com/lhaochen118-ship-it/BayesianOptimization.git /kaggle/temp/repo && cd /kaggle/temp/repo && git checkout -q {COMMIT}")}
rc["pip"] = sh(f"{sys.executable} -m pip install -q botorch gpytorch pyyaml")
rc["run"] = sh(f"cd /kaggle/temp/repo && {CMD}")
rc["nproc"] = os.cpu_count(); rc["seconds"] = time.time() - t
json.dump(rc, open("/kaggle/working/out/rc.json", "w"))
