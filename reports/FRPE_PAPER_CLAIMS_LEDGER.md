# FRPE-RCGP: claims ledger for a paper

This file is for whoever writes a paper (or judges whether one is warranted) from the FRPE line. Each claim lists:
- its evidence;
- its strength;
- the caveats that must travel with it.

Numbers were recomputed from raw rows in audit round 5 (`reports/FRPE_CODE_AUDIT.md`). How to re-check them: `reports/FRPE_REPRODUCE.md`. Full narrative: `reports/FRPE_COMPLETE_HANDOFF.md`.

Conventions:
- "Ratio" means the ratio of mean cumulative regrets vs FC[0], with a paired bootstrap 95% CI.
- FC[0] is FC-RCGP-UCB with T_c = 0, the strongest practical baseline here.
- Setting unless stated: finite arms K = 32, d = 1, σ = 0.25, ‖f‖_k = 1.5, and the query-adaptive plateau-target adversary with r = 0.5. It pushes top-decile queries to −0.5·L, inside the P-IMQ plateau.

## A. Claims supported by the evidence

| # | Claim | Evidence | Strength | Caveats that must be stated |
|---|---|---|---|---|
| A1 | A certified method beats FC[0] at long horizons under in-plateau corruption: FRPE-Med / FC[0] = 0.27 [0.20, 0.38] (rbf) and 0.38 [0.28, 0.52] (Matérn-3/2) at T = 5e5, C = 64 | F16 (30 paired seeds, frozen H1), F13 (10 seeds, 0.31 [0.23, 0.46]); fig `frpe_fig1` | Strong in this setting: holds by mean, by median per-seed ratio (0.33 / 0.43) and by P(better) (0.9 / 0.8) | KNOWN-CAP (the cap equals the true C). One adversary family. K = 32, d = 1. FRPE-Med loses at T = 5e4 (clean 4.7–10.2×, corrupted 1.1–2.4×). At 2e5 it is mixed (0.33–0.92). Crossover predicted ≈ 2e5; observed at 5e5, borderline at 2e5 |
| A2 | Lock-out immunity. Three in-plateau replacements of the best arm make FC[0] and GP-UCB linear (regret/T = 0.5). Every certified variant escapes: 0.0035–0.0141 at T = 5e4 | F12 (10 seeds, K = 2); fig `frpe_fig3`; matches Theorem B of `RCGP_TC0_ROBUSTNESS_THEORY.md` | Strong (deterministic construction plus proof) | A constructed worst case, not a benchmark. At T = 1e3 with n = 8, the ρ = 0.1 hybrid (0.4995) and D15 (0.47) are still locked |
| A3 | Root cause of plain FRPE's failure: its robustness constant is in plateau units. Z_rep ≈ √2(L+B)/σ ≈ 25, so the width at C = 64 is 192–330 and nothing is eliminated. A per-arm median with exact order-statistic bias (FRPE-Med) cuts regret 1.3–3.2× (corrupted) and 1.2–1.4× (clean), with coverage 1.0 | F10, F11 (10 seeds); Z_rep 25.0 / 25.4 recorded in rows; `FRPE_ROOT_CAUSE_AND_FIX.md` §1–4 | Strong (mechanism plus measurement) | FRPE-Med is still 2.0–4.5× FC[0] at T ≤ 5e4 (8.8–9.6× in clean cells) |
| A4 | Certification has an unavoidable price. Under count-C FREQ corruption, any algorithm has R_T ≥ (C/8)·sup_ε ε·M(ε), i.e. Ω(K·C·B) for independent arms. Adapting to an unknown C is impossible when the adversary sees x_t | D5 / D2 (`FRPE_D2_D5_THEORY.md`); T3 plus F8 (two-point Ω(C·Δ), KL accounting checked numerically) | Proofs SELF_AUDITED_ONLY (D5 had an independent agent pass, which also caught a wrong Cai–Scarlett transfer claim of ours) | SE (γ-dependent) lower bound open (D13). This explains the clean premium; it does not prove FRPE-Med optimal |
| A5 | A hybrid (FC[0] restricted to the active set certified by FRPE-Med, certifier share min(ρ, rc/√t)) has mean regret 0.19–0.80× FC[0] in all 10 corrupted F16 cells (rc = 5; CI < 1 in 7 of 10). Clean premium 2.4–3.8×. At d = 2, K = 64 it is 0.18–0.44 with CI < 1, also by median (0.29–0.54) | F16 (30 seeds), F19 (10 seeds, EXPLORATORY) | Moderate | **By mean.** Seed by seed it wins only in Matérn C = 8, at 5e5 C = 64, and at d = 2. In rbf C = 8 the median per-seed ratio is ≈ 3 (P(better) 0.30–0.40; F18, 60 seeds: mean 0.41, median 2.99). At C = 64, T ≤ 2e5 the median is 0.92–1.07. So it is tail-risk insurance, not a typical-case gain. No regret theorem for the hybrid (D15c open); validity of its certified set is argued, not proved |
| A6 | The T1 bound has the right Cγ·log T shape but vacuous constants. (R0 + R_clean)/T > 2B for every T ≤ 1e8 (3.17 at 1e8). The budget-free cap C_cap is 0 for T ≤ 1e4, then 2 / 6 / 15 / 42 at 1e5 / 1e6 / 1e7 / 1e8 | `FRPE_THEORY.md` T1/T2; `results/FRPE/T1_vacuity_check.txt` (`t1_vacuity.py`) | Exact computation | Present as a negative result about constants, not a practical guarantee |
| A7 | An error in RGP-PE (Eq. 10/50: λ should be √λ; the printed bound is violated for λ > 1), and a tightening of its Cγ^{3/2} term to Cγ·log T when it eliminates with the grouped width | `R1_RGPPE_TIGHTENING_NOTE.md` (independent agent: CONFIRMED-WITH-CAVEATS) | Moderate | Contacting the authors needs the owner's consent |
| A8 | The value-adaptive adversary breaks P2 as stated (counterexample). The repaired T1 holds with Z_VA ≤ 2 Z_rep. FRPE-Med is value-adaptive-proof by construction (a rank argument) | `FRPE_D6_D8_THEORY.md` (D8) | Proof SELF_AUDITED_ONLY | Empirically FRPE is insensitive to adversary type (F4: 215.4 vs 215.6) |
| A9 | Continuous-domain extension of the FRPE confidence analysis: proved for SE and Matérn ν > 1, partial for ν ≤ 1 | D6 in `FRPE_D6_D8_THEORY.md` | Proof SELF_AUDITED_ONLY | No continuous-domain experiment has been run (Wave 3 gated; only the finite d = 2 screen F19) |

## B. Claims that must NOT be made (contradicted or unsupported)

| Claim | Why not |
|---|---|
| "FRPE (P-IMQ, theory constants) beats RCGP-UCB" | False at every tested T ≤ 5e4: F1 (FRPE 157.6 / 185.0 vs FC[0] 27.6 / 72.8), F10 (5.1–8.5× corrupted, 11.8–12.2× clean). Only FRPE-Med at 5e5 wins |
| "FRPE is not worse than FC[0] under huge outliers" | F3: FRPE is 1.3–8.7× FC[0] at r = 1.1…1e8. FC[0] neutralises far outliers well. F3 is PARTIAL, not PASS |
| "The hybrid matches FC[0] in clean data" | Clean premium 1.65–2.3× (D15) to 2.4–3.8× (rc = 5). No variant reached clean ≤ 2 together with corrupted CI ≤ 1 (F17). D5 says some premium is unavoidable |
| "The hybrid improves typical runs at small C" | Per-seed median ≈ 2–3× worse in rbf C = 8 (F16, F18) |
| "D15's alarm / D18 donation / D21 full-horizon certifier help" | Alarm: 0% at C ≤ 8, 0–30% at C = 64. Donation fired in 2/10 clean seeds (and hurt); the dn rows are confounded with cf = 1. cf = 1 gives 1.03–1.14× (no gain; F20) |
| "Practical-width FRPE nearly ties FC[0]" as a certified result | Its clean coverage is 0.15, so it is not a confidence set (F10) |
| "Budget-free robustness at feasible horizons" | C_cap = 0 for T ≤ 1e4 (T2, F7). F7's PASS is trivial |
| Any claim about Waves 3/4 or M1–M5 | Not run (gated) |
| Bit-identical reproducibility across machines | 3 of 82 Kaggle runs re-run locally differ by 0.7–1.3% (`FRPE_REPRODUCE.md` §5) |

## C. Open items that would most strengthen a paper (see `FRPE_NEXT_DIRECTIONS.md`)

1. **D24.** Does the hybrid gain come from certification or just from forced exploration? This is decisive for the story.
2. **D26/D27.** Frozen rules on mean, median and CVaR_90; variants that keep the tail insurance with a smaller typical-case cost.
3. **D15c.** A regret theorem for the hybrid.
4. **More breadth:**
   - other adversaries (ADD, oblivious) for FRPE-Med and the hybrid at long T;
   - K ∈ {64, 128};
   - unknown or over-estimated caps (KNOWN-CAP is currently assumed);
   - the continuous domain.
5. **External proof check** of the FRPE-Med confidence derivation (`median_variant.py` docstring) and of T1, D2, D5, D6 and D8. All are SELF_AUDITED_ONLY.

## D. Suggested paper outline (if the owner decides to write one)

1. **Problem.** In-plateau (count-bounded, query-adaptive) corruption defeats RCGP-UCB through lock-out (A2). That motivates certification.
2. **Lower bound / price of certification** (A4). Lock-out theorem (prior report, Theorem B).
3. **Method.** FRPE-Med (A3) and the certified hybrid (A5), with the confidence statement.
4. **Theory.** T1 shape and its vacuous constants (A6); value-adaptive repair (A8); continuous extension (A9).
5. **Experiments.**
   - lock-out (fig `frpe_fig3`);
   - crossover vs T (fig `frpe_fig1`);
   - the per-seed / tail-risk view (fig `frpe_fig2`);
   - negative results from section B, stated plainly.
6. **Limitations.** KNOWN-CAP; finite arms; one main adversary; the clean premium; per-seed caveat; SELF_AUDITED proofs.

Figures (made by `experiments/frpe_aux/frpe_paper_figures.py` from saved rows):
- `reports/paper_figures/frpe_fig1_ratio_vs_T_C64.png`: ratio vs T at C = 64, both kernels, with 95% CI bands.
- `reports/paper_figures/frpe_fig2_per_seed_ratios.png`: per-seed ratios at rbf 2e5 C = 8 (60 seeds) vs 5e5 C = 64.
- `reports/paper_figures/frpe_fig3_lockout.png`: F12 regret/T vs T, n = 3.

The earlier-phase workshop paper (`reports/WORKSHOP_PAPER_MERGED.md`) covers JARBO / MABO / FRG-BO and spec v2. It does not include FRPE and is kept unchanged.
