"""Frozen mixed cloud/Kaggle exploratory replication, not adaptive holdout."""
from concurrent.futures import ProcessPoolExecutor
import argparse, hashlib, itertools, json, pathlib
from run_pcce import run

CFG=dict(tier="stealth",kernels=["matern32","matern52"],horizons=[8191],caps=[8,64],
         seeds=list(range(8100,8112)),attacks=["clean","qa-inner","qa-boost","va-hidden"],arms=[32],shards=2,
         scope="fresh independent-instance exploratory replication of PCCE-R vs same-cap Clip-K-CW-OFUL")

def main():
    p=argparse.ArgumentParser();p.add_argument("--index",type=int,choices=[0,1],required=True)
    p.add_argument("--workers",type=int,default=3);p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
    jobs=list(itertools.product([CFG["tier"]],CFG["kernels"],CFG["horizons"],CFG["caps"],CFG["seeds"],CFG["attacks"],CFG["arms"]))
    jobs=[j for j in jobs if j[4]%2==a.index]
    a.out.mkdir(parents=True,exist_ok=False)
    jtxt=json.dumps(CFG,sort_keys=True)+"\n";(a.out/"pcce_manifest.json").write_text(jtxt)
    raw=a.out/"pcce_replication_rows.jsonl"
    with raw.open("x") as f,ProcessPoolExecutor(max_workers=a.workers) as pool:
        for i,row in enumerate(pool.map(run,jobs,chunksize=1),1):
            f.write(json.dumps(row)+"\n");f.flush()
            (a.out/"progress.txt").write_text(f"{i/len(jobs):.0%}\n")
    meta=dict(n=len(jobs),index=a.index,sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),
        manifest_sha256=hashlib.sha256(jtxt.encode()).hexdigest())
    (a.out/"pcce_replication_receipt.json").write_text(json.dumps(meta,indent=2)+"\n")
if __name__=="__main__": main()
