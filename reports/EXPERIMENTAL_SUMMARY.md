# Experimental Summary

All runs:
- float64 with Cholesky (`core/linalg.safe_cholesky`, which logs jitter).
- Paired seeds within each test.
- ORACLE variants are labelled.
- Upstream RCGP is used unmodified, pinned at EZZERG/RCGP@68bd978.

Each test's full artifacts are in `results/<TEST>/`: config.yaml, run_manifest.json, raw_results.csv, aggregate_results.json, test_report.md, status.json, and figures/ where produced. Negative results are kept.

## 1. Status table

| Test | Status | Runs (failed) | Seeds | Key number(s) | Compute |
|---|---|---|---|---|---|
| J0 RCGP reproduction | INCONCLUSIVE (baseline usable) | 100 (0) | 10 | Forrester cumulative regret: A2RCGP 273, RCGP 338, GP 730. Bitwise identical across 2 sessions. Upstream pytest broken at pin (27 failures). | Kaggle CPU ×2 |
| J1 influence identity | **PASS** | 320 (0) | 20 | identity err 5.8e-12, bound violation 4.1e-12 | local |
| J2 geometry vs count | FAIL | 240 (0) | 20 | ρ(𝓘, distortion) = −0.76; ρ(𝓘·geo) = 0.85 | local |
| J2R (fresh seeds) | FAIL | 240 (0) | 20 | ρ(𝓘) = −0.74; ρ(𝓘·geo) = 0.80; high/low-leverage ratio 1.77 [1.62, 2.77] | local |
| J3 observable influence | **PASS** | 540 (0) | 20 | RCGP 𝓘̂·ĝeo ρ 0.81–0.98 vs count ≈0 (6/6 cells); RCGP clean false-positive rate 0.46 | local, RCGP env |
| J4-R pointwise certificate | FAIL | 540 (0) | 20 | coverage / width: pointwise 0.998 / 16.1; trimmed GP 0.957 / 0.60; scalar 𝓘 −/136 | local, RCGP env |
| J5 JARBO pilot | FAIL → JARBO STOP | 330 (0) | 5 | no JARBO variant meets the rule; clean-regret ratio to GP: pw 6.0×, rw 11.1× | Kaggle CPU ×3 |
| F1 Fisher metric | **PASS** | 10,320 (0) | 10 | PSD; matches BoTorch to 1e-11; rank(G) ≤ 2 at 100 % of points | local |
| F2 FITR reproduction | INCONCLUSIVE | 90 (0) | 10 | FITR − TuRBO: all CIs contain 0 (Hartmann6, Ackley20, AnisoQuad20) | Kaggle CPU ×3 |
| F3 geometry under corruption | FAIL (6/18) | 180 (0) | 10 | trace ratio corrupt/clean 1e-4–0.6 | Kaggle, RCGP env |
| F3-R (robust scaling) | FAIL (7/18) → FRG-BO STOP | 180 (0) | 10 | D_G(RCGP) 0.93–1.00 | Kaggle, RCGP env |
| M1 packing + KL + Fano | **PASS** | 1,500 (0) | 5 | KL chain rule = LLR (d ≤ 2); Fano consistent 54/54 | local |
| M2 corruption lower bound | INCONCLUSIVE (H-M2 supported) | 7,000 (0) | 5 | KL monotone 61/72; d=2 GP-UCB KL 1.16 → 0.15; 3.3 informative obs lost per corruption (random: 1.0) | local |
| M3 adaptation gap (pilot) | **PASS** (screening) | 300 (0) | 10 | median G_both 1.08; beats fixed 5/6; C identified, ν not | Kaggle CPU ×3 |
| M3C confirmation | **PASS** | 1,260 (0) | 30 (200–229) | median G 1.03; beats fixed 5/6; hindsight gap ≤ 13 %; fixed costs 1.5–3.2× under adaptive corruption | Kaggle CPU ×6 |
| M4 regret scaling | INCONCLUSIVE (diagnostic) | 10,240 (0) | 20 | a=0 CI contains −β/(2β+d) in 2/8 cells; identification error flat in T | local |

Blocked by gates, never run: **J6** (needs J5 PASS) and **F4** (needs F3/F3-R PASS).

## 2. Key tables

### J5: median cumulative clean regret (abridged; full table in `results/J5/test_report.md`)
| Method | A clean | B Forr. rand | C Bran. rand | D Bran. adapt | E Hart6 adapt | F Ackley10 |
|---|---|---|---|---|---|---|
| gp_ucb | 74.9 | 480.4 | 4001.5 | 3213.2 | 267.5 | 2138.5 |
| rcgp_ucb | 71.6 | 332.4 | **2370.5** | 3417.9 | 291.0 | 2110.6 |
| a2rcgp | 69.8 | 372.0 | 2724.1 | **2083.8** | 255.0 | 2138.6 |
| jarbo_loo | 187.3 | 686.2 | 2799.9 | 1782.3 | 312.0 | 2139.9 |
| jarbo_pw | 448.4 | 1199.5 | 15725.1 | 14850.6 | **243.6** | **2101.1** |
| trimmed_ucb | 101.9 | **45.7** | 7616.5 | 7009.6 | 318.9 | 2148.4 |

Paired bootstrap 95 % CIs vs the best robust baseline:
- jarbo_loo D: −14 % [−29 %, +12 %].
- trimmed_ucb B: −86 % [−93 %, −46 %], but +221 % in C and +236 % in D.

### F2: simple regret at T=200 (median of 10)
| Benchmark | Euclidean | TuRBO | FITR | FITR − TuRBO [CI] |
|---|---|---|---|---|
| Hartmann6 | 0.0008 | 0.0011 | 0.0011 | 0.0000 [−0.0017, 0.0004] |
| Ackley20 | 7.654 | 7.686 | 7.672 | 0.49 [−1.25, 1.29] |
| AnisoQuad20 | 0.0088 | 0.0077 | 0.0081 | −0.0002 [−0.0043, 0.0057] |

### M3 pilot: G_T = R/R_oracle (paired), bootstrap 95 % CI
| true ν, C | G_both [CI] | G_fixed | both-vs-fixed win-rate |
|---|---|---|---|
| 1.5, 0 | 1.12 [0.77, 1.30] | 0.90 | 0.4 |
| 1.5, 1 | 1.05 [0.81, 1.33] | 1.41 | 0.8 |
| 1.5, 3 | 1.15 [0.80, 1.55] | 1.73 | 0.8 |
| 2.5, 0 | 0.99 [0.91, 1.11] | 1.00 | 0.5 |
| 2.5, 1 | 1.02 [0.74, 1.25] | 1.67 | 1.0 |
| 2.5, 3 | 1.18 [1.02, 1.28] | 2.88 | 1.0 |

### M4: log-log slope of mean simple regret in T (a=0)
| d, β | ref | GP-UCB [CI] | random [CI] |
|---|---|---|---|
| 1, 1 | −0.33 | −0.99 [−1.74, −0.28] | −1.73 [−2.06, −1.36] |
| 1, 2 | −0.40 | −0.67 [−1.35, −0.08] | −1.61 [−2.04, −1.19] |
| 2, 1 | −0.25 | −0.64 [−0.83, −0.46] | −0.65 [−0.83, −0.47] |
| 2, 2 | −0.33 | −0.65 [−0.84, −0.46] | −1.11 [−1.26, −0.94] |

## 3. M3 confirmation (W3-B)
| true ν, C | G = both/oracle [CI] | H_cell [CI] | fixed/oracle | win-rate vs fixed |
|---|---|---|---|---|
| 1.5, 0 | 1.05 [1.02, 1.17] | 1.05 [1.02, 1.17] | 1.19 | 0.53 |
| 1.5, 1 | 1.12 [1.00, 1.22] | 1.12 [1.00, 1.22] | 3.20 | 0.90 |
| 1.5, 3 | 0.99 [0.87, 1.23] | 1.00 [0.92, 1.18] | 1.54 | 0.93 |
| 2.5, 0 | 1.01 [0.88, 1.12] | 0.99 [0.92, 1.15] | 1.00 | 0.43 |
| 2.5, 1 | 0.94 [0.81, 1.04] | 1.07 [0.93, 1.18] | 3.07 | 0.97 |
| 2.5, 3 | 1.13 [0.92, 1.37] | 1.13 [0.92, 1.32] | 1.67 | 0.93 |

fixed/oracle is the ratio of medians. Full table: `results/M3C/test_report.md`.

## 4. Figures
- `results/J0/figures/regret_comparison_multiseed.png`
- `results/J0/figures/regret_simple_multiseed.png`
- `results/J1/figures/identity_error_vs_cond.png`
- `results/F2/figures/simple_regret.png`
- `results/M1/figures/kl_vs_logM_and_fano.png`

Other tests report tables only (in each test_report.md and aggregate_results.json).

## 5. Runtime and resources
- **Local container (CPU, 4 processes):** J1, J2, J2R, F1, M1, M2 (minutes each). J3 and J4-R took tens of minutes. M4 (10,240 runs) took about 1.5 h.
- **Kaggle CPU sessions:** 3 accounts, 1–2 sessions each, 4 processes per session. Used for J0, J5, F2, F3, F3-R, M3 and M3C.
  - Watchdog policy (`tools/kaggle_ops.py watch`): a session queued for more than 10 minutes is deleted and re-pushed.
  - Credentials are never stored in the repo. They are read from `BO_KAGGLE_ACCOUNTS`.
- **Per-run wall-clock (J5, median s):** GP 37, RCGP 62, JARBO 63–97, A2RCGP 161.
- **Per-run wall-clock (M3, mean s):** single expert ≈ 67–70, 6-expert aggregation ≈ 117.
- **Environments:**
  - Main: Python 3.12, torch 2.15 cpu, botorch 0.18.1, gpytorch 1.15.2.
  - RCGP: upstream `uv.lock`, with torch 2.8.0, botorch 0.15.1, gpytorch 1.14.

## 6. Reproduction commands
Main venv:
```bash
pip install torch botorch gpytorch pyyaml scipy pandas matplotlib
```

Non-RCGP tests (from repo root):
```bash
python experiments/j1_influence_identity.py
python experiments/j0_analyze.py <sessionA_out> <sessionB_out>   # J0 (run on Kaggle via jobs/kaggle/j0_rcgp_repro.py)
python experiments/j2_geometry_vs_count.py        # J2R: python experiments/j2_geometry_vs_count.py J2R
python experiments/f1_fisher_metric.py && python experiments/f1_analytic_check.py
python experiments/f2_fitr_reproduction.py <shard> <nshards> <out> [nproc]  &&  python experiments/f2_analyze.py <out>
python experiments/m1_fano_packing.py [nproc] && python experiments/m1_analyze.py
python experiments/m2_corruption_lower_bound.py [nproc]
python experiments/m3_adaptive_experts.py <shard> <nshards> <out> [nproc]  &&  python experiments/m3_analyze.py <out>
M3_CONFIRM=1 python experiments/m3_adaptive_experts.py <shard> 6 <out> [nproc]   # M3C
python experiments/m4_scaling.py [nproc] && python experiments/m4_analyze.py
```

RCGP-environment tests. First clone EZZERG/RCGP, check out 68bd978, then run `uv sync` (needs swig). Then:
```bash
RCGP_ROOT=$R PYTHONPATH=src $R/.venv/bin/python experiments/j3_observable_influence.py <shard> <nshards> <out> [nproc] && python experiments/j3_analyze.py <out>
RCGP_ROOT=$R PYTHONPATH=src $R/.venv/bin/python experiments/j4r_pointwise_certificate.py <out> [nproc]
RCGP_ROOT=$R PYTHONPATH=src $R/.venv/bin/python experiments/j5_jarbo_pilot.py <shard> <nshards> <out> && python experiments/j5_analyze.py <out>
RCGP_ROOT=$R PYTHONPATH=src $R/.venv/bin/python experiments/f3_geometry_corruption.py <shard> <nshards> <out> [nproc] && python experiments/f3_analyze.py <out>   # F3R: F3_ROBUST_SCALE=1
```

Kaggle jobs are generated with `tools/kaggle_ops.py make_repo_job / make_rcgp_job`. Each job clones this repo at the pinned commit recorded in that test's run_manifest.json.
