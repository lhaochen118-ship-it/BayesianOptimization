# PCCE-R T2 supplement: shared-C Gaussian verification

## Reproduction
Run with single-thread BLAS and Python NumPy/SciPy:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python pcce_ks_shared_budget_trial.py --out pcce_ks_shared_budget_trial.csv --workers 3
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python pcce_ks_coupling_phase.py
```

80,950 deterministic checks pass, including tied observations, exact KS endpoint inclusivity, budget-split enumeration, and directed sign arithmetic after value-aware overwrites. The experiment used 1,440 independent clean tape pairs (three horizons, three gaps, two signs, 80 repeats). Cap and edit replay give 18,720 tape-condition comparisons or 74,880 method results (936 aggregate rows), **not** independent across replay conditions. Caps include 0, 8, 64, and rounded 0.8 and 1.15 of the separated-model phase boundary. Methods share tapes and attacked values. Model: two arms, Gaussian variance one, common unknown location, pre-fixed numbers of observations. No PCCE-R policy trajectory, holdout, or real benchmark was run in this supplement.

## Results

- In the asymptotic-below-boundary 0.8 regime at 1,536 pairs per task, separated KS vs separated exact-binomial sign gives 328/480 vs 211/480 correct under a value-aware maximal coupling toward the zero-gap midpoint (paired 122 better, 5 worse, 353 tie); and 400/480 vs 0/480 correct under value-aware targeted sign flips (409/0/71). Greater paired wins than difference in correct counts can come from fewer wrong decisions. Both strict >0 tests were entirely abstaining in these two attacked sets (480/480 ties each).
- At public cap 64 across horizons/gaps/directions, strict KS vs strict sign under sign flips gives 488/1,440 vs 324/1,440 correct, both with zero wrong (164/0/1,276). Midpoint gives 463/1,440 vs 409/1,440, both zero wrong (60/6/1,374). Under midpoint over the entire cap grid, strict KS is worse in pair counts, 67 better vs 93 worse and 5,600 ties. In particular, strict KS is not universal.
- Supplemental strict tie null: 4,500 independent latent tape pairs, replayed per condition 9,000 times; KS 3/9,000 false switches, sign 216/9,000. This is descriptive, not a proof of control. KS's more conservative null behavior partly explains lower power in some cells.
- Supplemental two-world proof fixture: 27,000 independent Gaussian coupled tape pairs, replayed 135,000 times across caps. Exactly at most 2C coupling mismatches iff the attacked full tapes agree in every realization under an alternating merge. All 45 exact Binomial agreement probabilities fell within adjusted intervals. This verifies the tight simulation identity for the construction, not optimality of the attack at every finite horizon. At n=1,536 and positive/negative gap ±0.5, the exact minimax error lower from that one coupled attack rises from 13.52% at ratio 0.98 to 25.38% at 1.00 and 37.08% at 1.02.

Separated KS assumes the true gap is known to be either ≤−Δ or ≥Δ. The strict >0 mode is the deployable one if no such separation promise exists; it cannot inherit the separated power above. The maximal-coupling-to-midpoint and targeted-sign-flip tests are admissible value-aware attacks, not exact worst attacks against the KS algorithm. The targeted sign flip is exact at minimizing the directional count, and simultaneous rejection is treated as abstention. Research verdict: **SETUP-DEPENDENT**. Prioritize strict KS as a comparator and report no reliable advantage in hard near-boundary unseparated cases.
