# A4 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** MS-FRCGP layer invariants hold: nesting, monotone sets, x* retained by robust layers, deterministic replay.

**Corruption model.** FREQ

**Primary metric.** invariant pass rates

**Pass rule (frozen before the run).** PASS iff for intersect-mode runs nesting+monotonicity hold at every round, replay is bit-identical, and x* is never removed from robust layers in clean runs (and in >= 90% of corrupted runs).

**Runs.** 120 total, 0 failed; seeds: 5.

## Pass-rule components

| component | ok |
|---|---|
| nest_monotone_all_intersect | True |
| replay_identical_all | True |
| xstar_kept_all_clean | True |
| xstar_kept_ge_0.9_corrupted | True |

## Invariants per policy and T_c

| policy | T_c | n | nest_ok | monotone_ok | replay | keep_xstar | cov | frl_abs_c_mean | cum_regret |
|---|---|---|---|---|---|---|---|---|---|
| MS-FRCGP | 0 | 10 | 1 | 1 | 1 | 1 | 1 | 0 | 184 |
| MS-FRCGP | 1 | 10 | 1 | 1 | 1 | 1 | 1 | 20 | 182 |
| MS-FRCGP | 2 | 10 | 1 | 1 | 1 | 1 | 1 | 35 | 181 |
| MS-FRCGP | 4 | 10 | 1 | 1 | 1 | 1 | 1 | 17.5 | 179 |
| MS-FRCGP[literal] | 0 | 10 | 1 | 1 | 1 | 1 | 1 | 0 | 184 |
| MS-FRCGP[literal] | 1 | 10 | 1 | 1 | 1 | 1 | 1 | 20 | 182 |
| MS-FRCGP[literal] | 2 | 10 | 1 | 1 | 1 | 1 | 1 | 35 | 181 |
| MS-FRCGP[literal] | 4 | 10 | 1 | 1 | 1 | 1 | 1 | 17.5 | 179 |
| MS-FRCGP{u} | 0 | 10 | 1 | 1 | 1 | 1 | 1 | 0 | 92.1 |
| MS-FRCGP{u} | 1 | 10 | 1 | 1 | 1 | 1 | 1 | 22.5 | 92.8 |
| MS-FRCGP{u} | 2 | 10 | 1 | 1 | 1 | 1 | 1 | 40 | 92.4 |
| MS-FRCGP{u} | 4 | 10 | 1 | 1 | 1 | 1 | 1 | 15 | 91.1 |

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).
- Smoke seeds only (invariant test).

## Next jobs allowed

- A5-A9
