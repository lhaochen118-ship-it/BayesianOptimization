# Per-epoch diagnostics (single runs, K = 32 rbf d = 1, r = 0.5 plateau-target, seed 0)

These are the source of the single-seed numbers in `reports/FRPE_ROOT_CAUSE_AND_FIX.md` §1–§2, for example Δ = 1598.1, active set 32 → 32 and regret 8746. Each file was regenerated in audit round 5 and is byte-identical to the original output.

| file | command |
|---|---|
| `diag_FRPE_T1e4_C64_seed0.txt` | `python experiments/frpe_aux/diag.py 10000 64 0` |
| `diag_FRPE_T1e4_C0_seed0.txt` | `python experiments/frpe_aux/diag.py 10000 0 0` |
| `diag_FRPEMed_T5e4_C8_seed0.txt` | `python experiments/frpe_aux/diag.py 50000 8 0 "FRPE-Med[psi x1]"` |
| `diag_FRPEMed_T5e4_C64_seed0.txt` | `python experiments/frpe_aux/diag.py 50000 64 0 "FRPE-Med[psi x1]"` |

**Header line:**
- gamma_T, ψ, Z_rep, policy, plateau L.

**One row per epoch:**
- epoch index;
- epoch length;
- |S| (distinct design points);
- n_min;
- β_h;
- Δ_h (corruption allowance; FRPE-Med: the order-statistic bias bound);
- thr (FRPE-Med repeat floor);
- active set before → after elimination;
- max posterior sd;
- regret in the epoch.

The last line is the total regret.
