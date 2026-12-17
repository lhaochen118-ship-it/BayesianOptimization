# CR-KPE · CPU smoke and exploratory pilots
2026-12-17. Starting SHA 6ee27af2d227b6f8995593d91a837c92e3f340c0. No external compute or old benchmark reruns in this batch.

## Outcome
- **Software:** 19/19 new integration/unit tests passed. S10–12 and isolated S14 passed; S11 observed 0/2,048 joint-coverage failures over four 512-run Gaussian profiles (one-sided exact 95% failure upper 0.5834% per profile, not a worst-case guarantee). S10 Gaussian-scale-zero lock-out fixture retained the optimum after exactly 3 edits. S14 paired parity through 8,000 rounds; ratio 1.99 vs 3.2 threshold; ~12.5 MB tracked evaluator allocation at 50k.
- **Pilot:** 1,344 runs, 24 cells × 8 paired instances × 7 methods, K=24, T=2,047/8,191, Matérn-3/2 and 5/2. Clean, query-aware overwrite, and value-aware overwrite. Cap fixed at 8 or 64 across clean and matching attacked scenarios. 0 execution failures. Same-input noise tapes, not same realized edits. CPU cloud, 7 workers, BLAS single-thread, 38.6 s wall.
- **Variants:** 384 runs, 12 cells × 8 new paired instances × 4 methods, K=32, T=8,191. Same profiles for clarity, new seeds 1200–1207. 0 execution failures, 38.3 s wall on same compute. Both small stages ran locally faster than the likely launch/queue overhead; no Kaggle or GPU job was submitted.
- MC verification and pilots are not holdout. There are only eight independent instance/seed clusters in each pilot aggregate. Domain is finite, false certificates are sampled stress metrics, asymptotic theorems are not experimentally proved.

Mean regret normalized by 2BT (smaller is better):

| Method | Pilot K=24 | Variant K=32 |
|---|---:|---:|
| CR-KPE scalar | 0.21994 | — |
| CR-KPE fixed lambda, contrast | 0.18815 | — |
| CR-KPE scheduled lambda, contrast | 0.18614 | — |
| **CR-KPE scheduled lambda, signed** | **0.16853** | **0.13286** |
| Signed + certified archive/closure | — | **0.13235** |
| Signed + sqrt(scheduled lambda) | — | **0.13889** |
| FRPE-Med, same cap | 0.15010 | — |
| Clip-K-CW-OFUL, same cap | **0.11873** | **0.08672** |
| FC[0], heuristic, cap not used | 0.06287 | — |

**Positive:** signed vs scalar: 23.4% lower mean regret, 126 wins/66 ties/0 losses in 192 paired evaluations; lower mean in 18/24 cells (6 ties at displayed precision); active sets shrank 147/192 vs scalar 78/192.  
**Negative:** signed vs same-cap Clip-K-CW: no paired wins in 192, worse in 24/24 cells, mean ratio 1.4194, none of the cells with ratio ≥2. In expanded follow-up, archive and soft lambda also lost every paired comparison to Clip-K-CW, 0/96 per method (12/12 cell means worse). Archive is about 0.38% better than signed on mean (3 wins, 93 ties); soft lambda about 4.54% worse on mean despite wins on 36 seeds/cells pairs. No method reported a numerical or contract failure in these runs.

**Research verdict: WEAK-NEG relative to same-cap comparator, PARTIAL for the signed-width mechanism.** The frozen confirmatory G3 rule is not evaluated, not retroactively weakened. The observed ratios are not severe enough under OPERATING_RULES.md for FAIL, after widening K, trying two variants and checking code. No claim that practical regret beats existing methods. Archive changes trajectories, so tighter certificates do not imply finite regret dominance. The sqrt-lambda variant cannot inherit the minimax exponent without its own proof.
 
## Reproducibility and deviations
From repo root, equal environment versions, set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` and use:
```bash
PYTHONPATH=src:experiments python -m pytest -p no:cacheprovider -q tests/crkpe
python experiments/crkpe/run_smoke_gates.py --workers 2 --out /tmp/crkpe_smoke.json
python experiments/crkpe/profile_count_protocol.py
python experiments/crkpe/run_pilot.py --tier pilot --workers 7 --out /tmp/crkpe_pilot
python experiments/crkpe/run_pilot.py --tier variants --workers 7 --out /tmp/crkpe_variants
python experiments/crkpe/pilot_pairs.py /tmp/crkpe_pilot/raw.csv /tmp/pairs.json
```
Raw data, configs, profiling and paired cluster (seed-level) resampling are under `results/CRKPE/Wave0_CPU`. Attack timing and law match the labels, not legacy F12/F16 definitions. Do not use means from these seeds to pick a policy and evaluate it as holdout. Pilot ran before current fix keeping the commanded ADD c exact for auditing; no pilot uses ADD, and overwrite results are invariant to that change. Corrected a one-based runner interface, a package import and a test mock import before final accepted results; failed plumbing attempts did not enter any result rows.

## Next decision
Do not buy more compute for the same weak grid. Two targeted options remain: optimize the design for unresolved gap certificates with baseline max-variance fallback, or pool epochs using predictable full-ghost confidence plus **one global count budget**, rather than repeatedly paying cap per certification. Register those tests before execution. Keep the matched exact-model theorem and numerical/finite limitations separate.
