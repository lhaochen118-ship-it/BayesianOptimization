import json,sys,collections,statistics,random
from pathlib import Path
from hashlib import sha256
p=Path(sys.argv[1]); a=p.read_bytes(); rows=[json.loads(l) for l in a.splitlines()]
key=lambda r:(r["layout"],r["gap"],r["cap"],r["attack"])
groups=collections.defaultdict(list)
for r in rows:groups[key(r)].append(r)
assert len(rows)==3584 and len(groups)==56 and all(len(set(r["seed"] for r in v))==64 for v in groups.values())
def summarize(g):
    vals=[[t>0 for t in r["terminal"]] for r in g]
    return dict(n=len(g),end_cert_n=list(map(sum,zip(*vals))),
    pooled_vs_single_last=[sum(u[0] and not u[2] for u in vals),sum(u[0]==u[2] for u in vals),sum(u[2] and not u[0] for u in vals)],
    ever_positive_n=list(map(sum,zip(*[r["ever_any"] for r in g]))),
    ever_unsafe_n=list(map(sum,zip(*[r["unsafe_any"] for r in g]))),
    end_unsafe_n=[sum(r["terminal"][j]>r["gap"]+1e-10 for r in g) for j in range(4)],
    mean_edits_used=statistics.mean(r["edits"] for r in g))

def cluster_ci(g):
    clusters=collections.defaultdict(list)
    for r in g:
        clusters[r["seed"]].append(int(r["terminal"][0]>0)-int(r["terminal"][2]>0))
    z=[statistics.mean(clusters[k]) for k in sorted(clusters)]
    rng=random.Random(662049)
    b=sorted(statistics.mean(rng.choices(z,k=len(z))) for _ in range(4000))
    return [100*statistics.mean(z),100*b[100],100*b[3899]]

s=dict(clustered_delta_pp_ci=cluster_ci(rows),raw_sha256=sha256(a).hexdigest(),methods=["pooled-precision","pooled-equal","single-last","anytime-last"],
overall=summarize(rows),by_margin={v:summarize([r for r in rows if r['gap']==v]) for v in sorted({r["gap"] for r in rows})},
by_attack={v:dict(**summarize([r for r in rows if r["attack"]==v]),clustered_delta_pp_ci=cluster_ci([r for r in rows if r["attack"]==v])) for v in sorted({r["attack"] for r in rows})},
by_realized_edits={v:summarize([r for r in rows if bool(r["edits"])==(v=="edited")]) for v in ("edited","zero-edits")},
by_cap={v:summarize([r for r in rows if r["cap"]==v]) for v in sorted({r["cap"] for r in rows})},
by_layout={v:summarize([r for r in rows if r['layout']==v]) for v in sorted({r["layout"] for r in rows})},
cells=[dict(zip(("layout","gap","cap","attack"),k),**summarize(v)) for k,v in sorted(groups.items())])
p.with_name("summary.json").write_text(json.dumps(s,indent=2)+"\n")
print(s["overall"]);print(s["by_layout"]);print(s["by_margin"])
for cell in s["cells"]:
    if cell['cap']==8 and cell['gap']==.18:
        print(cell)
