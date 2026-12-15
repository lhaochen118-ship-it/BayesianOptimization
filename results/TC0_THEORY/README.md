# TC0_THEORY — numerical checks for `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`

Request: "prove that RCGP-UCB with T_c = 0 is robust". Result: false in the worst case (Theorem B). Proved instead:
Lemma 1, Theorem A and Proposition C.

Produced by `python experiments/rcgp_tc0_theory_check.py 4` (about 3–4 min on 4 CPUs). All seeds are fixed. A
re-run on 2026-12-15 reproduced every file byte for byte.

| File | Content |
|---|---|
| `lockout_runs.csv` | 900 runs: K = 2, σ = 0.25, f = (1, 0.5), T ∈ {1000, 10⁴}, n ∈ {0, 1, 3} in-plateau corruptions (y = −L on the first n pulls of the optimal arm), 5 policies × 30 seeds |
| `lockout_summary.csv` | Mean and sd of regret, pulls of the optimal arm |
| `lockout_condition.csv` | Analytic lock-out condition (★) for T = 10²…10¹², n = 1…5, with and without B |
| `coverage_runs.csv`, `coverage_summary.csv` | Lemma 1 coverage: RBF, 64 arms, T = 300, C ∈ {1, 4, 16}, in-plateau / e = c / e = 10⁶, 30 seeds. 0 violations in 81,000 steps |
| `constants.json` | RCGPTheory constants (K = 2 and K = 64, T = 1000) and Z |
| `extras.json` | First failing horizon of (★); slack of the T_c := 0 width; Theorem A width at K = 64 |

Policies:

- `FC-RCGP-UCB[Tc=0]` — theory width, T_c := 0.
- `{upstream}` — the upstream β schedule.
- `GP-UCB` — Srinivas width.
- `FC-RCGP-UCB[Tc=n,ORACLE]` — Ψ width with the true n.
- `PF-RCGP-UCB[C=n]` — Theorem A width. Uses the oracle count n and the true ‖f‖_k.

These runs are not part of the 96,594 test runs of the two specs.
