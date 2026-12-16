# FRPE-RCGP: how to reproduce and verify every result

Scope: the FRPE line (spec v3, `handoff_v3/`). Entry point for findings: `reports/FRPE_COMPLETE_HANDOFF.md`.
Every command runs from the repository root.

## 1. Environment

- Python 3.13.18, Linux, CPU only. Package versions are in `requirements.txt`; install with `pip install -r requirements.txt`.
- The FRPE code (`src/bo_research/frpe/`, `core/finite_gp.py`, `corruption/freq_env.py`, `baselines/finite_policies.py`, `budget_free/`) needs only numpy, scipy and pandas.
- Upstream RCGP (EZZERG/RCGP @ 68bd978dfe4de28aed02184efc64ea343cfa9afc) is a read-only reference and is never modified. It is needed only for smoke test S0:
  - `git clone https://github.com/EZZERG/RCGP` and check out that commit;
  - run `uv sync` there;
  - set `RCGP_ROOT=<checkout>` and run S0 with that environment's Python.
- pandas: tested with 3.0.5. Earlier runs logged `Pandas4Warning` for a positional `.min(1)` / `.max(1)` in `frpe_finite_screen.py` and `frpe_lower_bound.py` (and in the Phase-1 script `m3c_analyze.py`). Pandas 4 would reject that call. Both are now `axis=1`; the result is the same, so no re-run was needed.
- Always run with one BLAS thread: `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`. Parallelism is across runs (multiprocessing). The first screen with default BLAS threads oversubscribed 4 cores; that run was killed and no results came from it.

## 2. Verify without re-running (about 2 minutes)

These scripts read only the saved raw rows:

| command | checks |
|---|---|
| `python -m pytest -q tests/test_finite_engine.py` | engine unit tests (10 pass) |
| `python experiments/frpe_aux/verify.py` | the report tables (F1, F2, F10, F11, F13–F15, ...) against the raw rows; seed and run counts |
| `python experiments/frpe_aux/verify_round5.py` | status counts; F3 ratio range; F17 dn/cf confound; F16 per-seed view; F7/F10 coverage; Z_rep; cross-machine mismatches |
| `python experiments/frpe_aux/f16eval.py` | rebuilds `results/FRPE/F16/paired_ratios.csv` (paired bootstrap, 2000 resamples, rng seed 0) |
| `python experiments/frpe_aux/b3eval.py` | rebuilds `results/FRPE/batch3_paired_ratios.csv` (F17 vs F16 seeds 0–9; F18 with F16 seeds 0–29; F19) |
| `python experiments/frpe_aux/median_check.py` | rebuilds `results/FRPE/per_seed_view.csv` (median per-seed ratio, P(policy < FC[0]), FC[0] CV) |
| `python experiments/frpe_aux/audit.py` | code audit: FRPE-Med knapsack worst case vs brute force; Monte-Carlo check of the median bias bound; hybrid round accounting; paired streams |
| `python experiments/frpe_aux/t1_vacuity.py 1e6` | T1 vacuity and T2 caps up to 1e6 (seconds). The full 1e8 row takes over an hour. Saved: `results/FRPE/T1_vacuity_check.txt` |
| `python experiments/frpe_aux/frpe_paper_figures.py` | rebuilds `reports/paper_figures/frpe_fig{1,2,3}_*.png` |

**Note.** `results/FRPE/F20/paired_ratios.csv` was produced inline during the F20 evaluation; no standalone script makes it. It can be recomputed by pairing F20 rows with F16 rbf seeds 0–9 on (T, C, seed), as `b3eval.py` does.

## 3. Re-run every test

| test | command | notes |
|---|---|---|
| S0–S8 | `python experiments/frpe_smoke.py S<k> [nproc]` | S0 needs `RCGP_ROOT` (see §1) |
| F0–F7, F9–F11, F13–F20 | `python experiments/frpe_finite_screen.py F<k> [nproc]` | output: `results/FRPE/F<k>/{config.json, raw_results.csv, aggregate_results.json, test_report.md, status.json}` |
| F8 | `python experiments/frpe_lower_bound.py [nproc]` | T3 lower-bound construction |
| F12 | `python experiments/frpe_lockout.py [nproc]` (`--meta-only` rebuilds config/aggregate from raw) | 8 policies × T ∈ {1e3, 1e4, 5e4} × n ∈ {0, 3, 8} × 10 seeds |
| sharded runs (F16–F19) | `python experiments/frpe_finite_screen.py F16 4 shard=i/7` for i = 0..6, then `python experiments/frpe_finite_screen.py F16 merge` | shards go to `results/FRPE/<T>/shards/`; merge asserts that the row count equals the grid |
| Kaggle | `jobs/kaggle/frpe_d16/F16_s*.py` (F16) and `jobs/kaggle/frpe_b3/B3_s*.py` (F17 + F18 + F19) | each job clones this public repo at a pinned commit and runs one shard; `tools/kaggle_ops.py push|status|fetch` with credentials in the env var `BO_KAGGLE_ACCOUNTS` (never committed) |
| diagnostics | `python experiments/frpe_aux/diag.py T C seed [policy]` | per-epoch width, n_min and active set for a single run (root-cause §1) |
| quick screen | `python experiments/frpe_aux/q15.py <policy> ...` | 3-seed lock-out + K = 32 screen used to pick D15 (`results/FRPE/D15_sanity_3seeds.txt`) |

**Wall time.** F16 took 4,084–6,979 s per Kaggle shard (4 cores). Batch-3 shards took 1,842–2,891 s. Everything else runs in minutes locally.

**Experiment grid (derived from the saved raw rows).** CPU-h is the sum of per-run `wall_s`.

| test | runs | seeds | policies | K | d | kernel | T | C | r | adversary | CPU-h (sum wall_s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F0 | 600 | 0–19 (20) | 5 | 64 | 1 | rbf | 256, 512 | 0, 4, 8 | 0.0, 0.5 | add, clean, plateau_target | 0.02 |
| F1 | 18000 | 0–19 (20) | 10 | 32, 64, 128 | 1 | matern32, rbf | 128, 256, 512 | 0, 1, 2, 4, 8 | 0.5 | plateau_target | 0.27 |
| F2 | 4800 | 0–19 (20) | 10 | 32, 64, 128 | 1 | matern32, rbf | 512 | 2, 8 | 0.1, 0.9 | plateau_target | 0.11 |
| F3 | 4000 | 0–19 (20) | 10 | 32, 64 | 1 | matern32, rbf | 512 | 4 | 1.1, 10.0, 100.0, 10000.0, 100000000.0 | plateau_target | 0.07 |
| F4 | 1200 | 0–19 (20) | 10 | 64 | 1 | matern32, rbf | 512 | 4 | 0.5 | plateau_target, plateau_target_oblivious, plateau_target_value | 0.02 |
| F5 | 1080 | 0–19 (20) | 9 | 64 | 1 | matern32, rbf | 512 | 0, 4 | 0.5, 10000.0 | plateau_target | 0.0 |
| F6 | 1440 | 0–19 (20) | 6 | 64, 128 | 1, 2, 6 | rbf | 300, 1000 | 0, 4 | 0.5 | plateau_target | 0.02 |
| F7 | 1440 | 0–29 (30) | 4 | 64 | 1 | matern32, rbf | 512, 2048 | 0, 1, 2 | 0.5 | plateau_target | 0.01 |
| F8 | 1440 | 0–19 (20) | 3 | – | – | – | 128, 256, 512 | 0, 1, 2, 4 | – | – | – |
| F9 | 160 | 0–9 (10) | 4 | 32, 64, 128, 256 | 1 | rbf | 512 | 2 | 0.5 | plateau_target | 0.01 |
| F10 | 360 | 0–9 (10) | 6 | 32 | 1 | rbf | 1e4, 5e4 | 0, 8, 64 | 0.5 | plateau_target | 2.08 |
| F11 | 240 | 0–9 (10) | 4 | 32 | 1 | rbf | 1e4, 5e4 | 0, 8, 64 | 0.5 | plateau_target | 0.07 |
| F12 | 720 | 0–9 (10) | 8 | – | – | – | 1000, 1e4, 5e4 | 0, 3, 8 (n) | – | – | 0.06 |
| F13 | 90 | 0–9 (10) | 3 | 32 | 1 | rbf | 2e5, 5e5 | 8, 64 | 0.5 | plateau_target | 1.74 |
| F14 | 120 | 0–9 (10) | 2 | 32 | 1 | rbf | 1e4, 5e4 | 0, 8, 64 | 0.5 | plateau_target | 0.05 |
| F15 | 60 | 0–9 (10) | 1 | 32 | 1 | rbf | 1e4, 5e4 | 0, 8, 64 | 0.5 | plateau_target | 0.02 |
| F16 | 1440 | 0–29 (30) | 4 | 32 | 1 | matern32, rbf | 5e4, 2e5, 5e5 | 0, 8, 64 | 0.5 | plateau_target | 41.72 |
| F17 | 400 | 0–9 (10) | 8 | 32 | 1 | rbf | 5e4, 2e5, 5e5 | 0, 8, 64 | 0.5 | plateau_target | 13.46 |
| F18 | 120 | 30–59 (30) | 4 | 32 | 1 | rbf | 2e5 | 8 | 0.5 | plateau_target | 2.74 |
| F19 | 120 | 0–9 (10) | 3 | 64 | 2 | rbf | 5e4, 2e5 | 8, 64 | 0.5 | plateau_target | 1.5 |
| F20 | 80 | 0–9 (10) | 2 | 32 | 1 | rbf | 5e4, 2e5 | 0, 8, 64 | 0.5 | plateau_target | 0.21 |

Notes on the grid:
- F8 and F12 use their own two-arm or independent-arm constructions (no K/d/kernel columns).
- F12's C column is n, the number of in-plateau replacements of the best arm.
- F11 reuses the F10 cells and seeds; the FRPE and RGP-PE rows are in F10.
- F17 and F20 are compared against F16 rbf seeds 0–9 (same streams). F18 is pooled with F16 seeds 0–29 into 60 seeds.

## 4. Determinism and seeds

- Every run is defined by (policy, K, d, kernel, T, C, r, adversary, seed).
- The arm layout uses `default_rng([0, K, d])`.
- Separate named streams from `stream(seed, ·)` drive the objective (11), the noise (22), the adversary (33) and the policy (44). So all policies in a cell see the same objective, noise and adversary: the seeds are **paired**.
- Statistics: ratio of mean regrets, with a paired bootstrap 95% CI (2000 resamples). Since round 4 we also report the median per-seed ratio and P(policy < FC[0]).

## 5. Cross-machine reproducibility (measured)

- Same code, same seed, different machine can give a different trajectory when a near-tie decision flips under floating-point and BLAS differences.
- `experiments/frpe_aux/repro_check.py` re-ran locally 82 F16 runs (rbf, T = 5e4, seeds 0–7) that had been run on Kaggle shards 0–5. Output: `results/FRPE/F16_local_rerun_check.csv`.
  - 79 runs are identical.
  - 3 differ by 0.7–1.3%. All three are clean (C = 0) cells: FRPE-Med seeds 1 and 6, D15 seed 0.
- The same effect explains one F16/F17 mismatch (392.60 on Kaggle vs 397.75 locally).
- No conclusion depends on this: the differences are far inside the bootstrap CIs. But bit-identical reruns are guaranteed only on the same machine type.

## 6. Output schema (`raw_results.csv` of the F-series)

- **Core columns:** policy, K, d, kernel, T, C, r, adversary, seed, regret (cumulative), regret_over_T, last_quarter_regret, corruptions_used, wall_s, failures.
- **FRPE family:** frpe_epochs, frpe_final_active, frpe_covered (clean-event coverage of the last epoch's confidence set), frpe_opt_retained, frpe_last_nmin, frpe_last_width, frpe_C_cap, frpe_Z_rep, gamma_T.
- **Hybrids:**
  - hyb_alarm_t: −1 means the alarm never fired;
  - hyb_n_cert: rounds given to the certifier;
  - hyb_cert_epochs;
  - hyb_final_active;
  - hyb_donate_t: −1 means no donation.
- **Labels:** ORACLE uses the true corruption count. KNOWN-CAP sets FRPE's public cap to the true count. EXPLORATORY rows are not covered by any theorem.

## 7. Single-run diagnostics and theory-side numerical checks

| command | what it reproduces |
|---|---|
| `python experiments/frpe_aux/diag.py T C seed [policy]` | per-epoch traces in `results/FRPE/diagnostics/` (README there lists the 4 exact commands; byte-identical on re-run) |
| `python experiments/frpe_aux/r1_estimator_check.py` | R1 note: averaged estimator = standard estimator; corruption term within the grouped bound (max 0.9996, 0 violations over 3000 instances); the printed Eq. (10) is violated up to 1.45× for λ > 1 |
| `python experiments/frpe_aux/d8_numeric_check.py` | D8: the value-adaptive selection bias breaks P2 (violation fraction 1%, 7.5%, 100% for (n, C) = (100, 5), (1000, 30), (1e4, 1e3)); the repaired per-arm w bound has 0 violations on 2e5 cases (max ratio 1.000) |
