# FRPE-RCGP — research log and handoff (spec `handoff_v3/`, run 2026-12-15)

Branch: `claude/dazzling-hawking-e8usvk`.

Related reports:
- `reports/FRPE_THEORY.md`: proofs, SELF_AUDITED_ONLY.
- `reports/FRPE_PRIOR_ART.md`
- `reports/FRPE_NEXT_DIRECTIONS.md`

Labels used:
- **ORACLE**: the policy is given the true C.
- **KNOWN-CAP**: FRPE is given C_cap = C_true, which is the theorem's assumption.
- **EXPLORATORY**: not covered by a theorem.

<!-- RESULTS_SECTION -->

## Pseudocode-to-code mapping (spec 03 §5)

| Pseudocode step | Module / function | In → out | Proof obligation | Test |
|---|---|---|---|---|
| Inputs L, c, Z_rep | `frpe/p_imq_constants.py: compute_pimq_constants, best_shape`; `algorithm.plateau` | (B, σ, T, δ) → L, c, A1, A2, Z_rep | P0 | S1 |
| 1–2 Design phase (input-only, det-switch) | `frpe/design_schedule.py: rare_switching_design` | (K, active, l_h, σ², η, ψ) → seq, S, n, n_min, switches, design_logdet | P4 | S7 |
| 3 Repeat allocation n = max(count, ⌈lψ⌉) | `rare_switching_design` (n field) | → n_h(x), n_min | P4 | S7 |
| Final-epoch rule (no partial epoch) | `FRPERCGP._start_epoch / _finalise` | if Σn > remaining → play argmax LCB of last completed epoch | T1 (final term 4(3+ψ)B) | S7, F-tests |
| 4 Observation in predeclared order, fixed-centre P-IMQ | `FRPERCGP.select / observe`; `frpe/epoch_posterior.py: EpochPosterior.add` (pimq_terms) | y → (ỹ, v, flag, w) | P1, P2 | S0, S8 |
| 5 Precision aggregation | `frpe/precision_aggregation.py: precision_aggregate`; `EpochPosterior.posterior` | (ỹ, v) per arm → a_x, b_x, v̄, ȳ | P3 | S3 |
| 6 Robust confidence β_h + Δ_h | `frpe/confidence.py: epoch_logdet, beta_h, delta_h` | logdet, n_min → width | P2, P3 | S4, S5, S6 |
| 7 Phased elimination (assert ⊂, non-empty) | `frpe/elimination.py: eliminate` | (active, μ, sd, width) → new active | T1 | S4, F* coverage |
| 8 Diagnostics | `FRPERCGP._end_epoch, diagnostics`; `frpe/diagnostics.py: epoch_coverage` | per-epoch dict (μ, sd, active_prev, n_min, width) | — | F* |
| Budget-free cap | `frpe/budget_cap.py: t1_terms, c_cap` | (T, γ, Z, B, B_k, σ) → C_cap | T2 | F3 |
| Logger isolation | `corruption/freq_env.py` (env-side logging only) | — | — | S8 |

## Deviations (all disclosed)

1. **One smoke driver.** `experiments/frpe_smoke.py S#` replaces separate per-test files. The outputs are the
   same as the spec's.
2. **FC-RCGP baseline.** FC-RCGP-UCB is our finite-arm re-implementation, not upstream code. S0 validates it
   against upstream EZZERG/RCGP @68bd978: mean difference 3.4e-13, variance difference 4.6e-15. Upstream was not
   modified.
3. **FC uses FRPE's plateau and shape (L, c) with Case-1 M**, so that both use the same P-IMQ.
4. **RGP-PE** runs under its own ADD model with count-C as its budget. It uses that paper's practical defaults:
   β = 4, b = 0.1, ψ = 0.5, η = 2 and a fixed 10 steps per epoch. Its row is not relabelled FREQ.
   `FRPE[C,practical]` (EXPLORATORY) uses width β_p + b·Δ_h, with β_p = 2 and b = 0.1.
5. **Finite grids are d = 1** (K ∈ {32, 64, 128} on [0, 1]). **F6** (second family) uses finite arms in d = 2
   and d = 6, not continuous benchmarks.
6. **Seeds.** Spec 05 asks for 20–30 paired seeds at screening. The heavier cells use fewer; the exact count per
   test is in each `results/FRPE/F#/config.json`.
7. **F10 is extra.** It is a long-horizon mechanism diagnostic beyond the spec grid. It is labelled diagnostic
   and does not count towards the gate.
8. **`freq_env.py` extended** with the in-plateau adversaries `plateau_target`, `plateau_target_oblivious` and
   `plateau_target_value`. This is our code, not upstream. Existing adversaries are unchanged.
9. **BLAS threads.** All runs pin OMP/OPENBLAS/MKL threads to 1. The first attempt oversubscribed and was killed
   and restarted; no results came from it.
