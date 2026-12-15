# 05 — Experiment Execution Plan and PASS/FAIL Gates

## Philosophy
Experiments must falsify the theorem and diagnose the mechanism. No large parameter sweep. Freeze confirmatory configs and pass rules before runs.

Seeds: smoke 5; screening 20–30 paired; confirmation 50 paired; use 100 only if 50-seed interval remains inconclusive and one targeted follow-up is justified.

Paired comparisons share objective, initial design, clean noise and adversary seed where meaningful. Policy RNG remains separate.

## Wave 0 — no large compute
Read full RCGP-UCB ICML 2026; RGP-PE NeurIPS 2022 and supplement; Fast-Slow GP-UCB AISTATS 2020; Cai & Scarlett ICML 2021; Robust Thompson Sampling AISTATS 2026; RCaGP NeurIPS 2025; current BO benchmark documentation.

Deliver prior-art matrix, exact model comparison, P-IMQ sign/factor cross-check, P0–P4 proof skeleton and counterexample search.

PASS: novelty boundary credible and P1–P3 proof route survives. FAIL: lemma false or theorem direct corollary. INCONCLUSIVE: one precise proof/literature issue remains.

## Wave 1 — mathematical smoke tests

| ID | Test | Setup | PASS |
|---|---|---|---|
| S0 | P-IMQ upstream equivalence | fixed centre, inside/outside plateau | mean/variance match pinned upstream |
| S1 | A1/A2 envelope | e=0,c,10c,1e3c,1e6c plus certified sup | constants dominate all values; limits correct |
| S2 | Replication-Dilution | n=1..128; Cx=0..n; heterogeneous e_i; randomized patterns | zero violations over >=10,000 cases, including all-corrupted |
| S3 | Precision aggregation | individual vs grouped pseudo-observations | posterior mean/covariance error <=1e-9 |
| S4 | Clean confidence coverage | finite arms, clean noise, adaptive-across-epoch design | coverage consistent with declared delta |
| S5 | In-plateau dilution | amplitude/L={0.1,0.5,0.9}; repeats 1..64 | normalized bias follows Cx/sqrt(nx) envelope |
| S6 | Far-outlier robustness | amplitude/L={2,10,1e2,1e4,1e8} | no silent numerical failures; influence within envelope |
| S7 | Rare-switching invariants | eta={1.5,2}; psi=ln(eta)/(2 gamma) | n_min, determinant-switch, active-set invariants hold |
| S8 | Logger leakage/replay | scramble clean/mask/c logger fields | bit-identical policy trajectory |

S2 must include all n observations corrupted. Minority-only tests are insufficient.

## Wave 2 — finite-arm screening

Sparse grid:
- K={32,64,128}; T={128,256,512}; C={0,1,2,4,8}.
- corruption amplitudes a/L={0.1,0.5,0.9,1.1,10,1e4}.
- kernels RBF and Matérn-3/2.
- primary adversary query-adaptive, not fresh-noise-adaptive; value-adaptive is separate.

Baselines:
1. GP-UCB; 2. GP-TS; 3. FC-RCGP-UCB C=0; 4. FC-RCGP-UCB oracle C (label ORACLE); 5. A2-RCGP-UCB oracle C (secondary); 6. RGP-PE under its original bounded-ADD model (do not relabel as FREQ); 7. exact upstream frequency-aware RCGP; 8. FRPE-RCGP known cap C; 9. FRPE-RCGP budget-free cap.

Screening PASS:
- theorem assumptions match environment;
- no logger leakage;
- all numerical failures logged;
- confidence coverage does not contradict theorem;
- FRPE improves over FC[0] in in-plateau regime;
- clean regret no more than 15% worse than best clean baseline on primary cells;
- signal repeats across at least two objective/kernel families.

Improvement only on huge outliers does not validate replication-dilution.

## Wave 3 — continuous low-dimensional screening
Only after finite-arm pass:
- Forrester, Branin, Hartmann6 and repo M1 bump family;
- dimensions 1,2,6 where benchmark defined;
- T={300,1000}; T=5000 only after T=1000 passes;
- 20–30 paired seeds.
The first theorem remains finite-domain unless a continuous covering argument is proved. Continuous experiments are generalization evidence, not proof of continuous theorem.

## Wave 4 — confirmation
Freeze objectives, adversary, metrics/configs; use 50 paired seeds; report mean, median, win rate, paired bootstrap 95% CI and per-objective results; Holm correction; include clean, in-plateau, just-outside-plateau and huge-outlier regimes.

Main empirical gate:
1. clean paired ratio upper CI <=1.15 vs best clean baseline;
2. improvement in at least two corrupted settings, including one in-plateau setting;
3. gain not isolated to one objective;
4. no oracle parameter or mismatched baseline.

## Wave 5 — budget-free mode
Choose C_cap only after T1 proof. Test C_true=0, just below cap, at cap, just above cap (diagnostic only), and multiple horizons.

PASS: covered cells satisfy confidence coverage and cap uses public constants only.

## Wave 6 — lower bound and optional MABO
Use existing bump construction/adaptive KL harness. Verify count and KL accounting first. C={0,1,2,4}, T={128,256,512}. Distinguish REP from FREQ. MABO multi-cap runs are separate from FRPE confirmation.

## Stop rules
Stop if S2 fails; clean-noise martingale proof cannot be completed; theorem needs hidden masks; phase sum is vacuous; clean regret is linear; or FRPE is dominated by FC[0] and RGP-PE in every intended regime. An inconclusive test permits one targeted follow-up, not an unbounded sweep.
