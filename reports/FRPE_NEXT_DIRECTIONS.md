# FRPE-RCGP — next directions (ready to run in batch in the next session)

Date: 2026-12-15.

Owner rule: the next session runs these in batch, without stopping to ask. Ask the owner only about environment
problems or extra Kaggle accounts.

Ordering:
- Items marked **[RUN]** have an exact command or a ready grid.
- Items marked **[THEORY]** are paper work.
- Every item lists its pass/fail rule up front (spec 05 philosophy).

## D1 [THEORY] Independent audit of R1 (RGP-PE Cγ^{3/2} → Cγ·log T)

- **Why.**
  - If R1 is correct, it improves every corrupted-sample upper bound in Cai–Scarlett's Table 1.
  - We checked that it does not contradict their lower bound (FRPE_THEORY §Literature).
  - It is the highest-value and lowest-cost item.
- **Task.**
  - Re-derive RGP-PE Lemma 2 from the supplement.
  - Replace the per-point Cauchy–Schwarz C√u_h/(λu_min) with the grouped bound
    ‖Φ̃ᵀ(I+Φ̃Φ̃ᵀ)⁻¹ d‖ ≤ ‖d‖₂.
  - Redo the epoch sum, with damaged epochs handled as in T1.
  - Also search 2023–2026 citations of RGP-PE (Semantic Scholar "cited by") for an existing Cγ result.
- **PASS.** A full proof, read line by line by a second agent with no shared context.
- **FAIL.** A concrete counterexample, or a step that needs ψ- or n-dependence that breaks it.
- **Output.** `reports/R1_RGPPE_TIGHTENING_NOTE.md`.

## D2 [THEORY] Remove the H = ⌈log₂T⌉ factor (epoch-adaptive cap)

- T1 charges C_cap in every epoch.
- Idea: charge the observed corrupted mass. Under FREQ it is hidden, but the cumulative out-of-plateau count is
  observable and lower-bounds it.
- Alternative: a doubling trick on C_cap with the elimination certificate.
- **PASS.** R_T = Õ(β√(γT) + Z·C·γ) without H.

## D3 [THEORY + RUN] Practical-constants variant with a theorem

- Negative result: the theory width β_h + Δ_h ≈ 25–30 at T = 512, so nothing is eliminated (FRPE ≈ uniform play).
- **Directions.**
  1. Data-dependent widths: an empirical-Bernstein version of P2 using the observed pseudo-variances.
  2. Smaller Z_rep: the sharp bound min(A1√C, σA2·C/√(n−C)) in `replication_dilution.sharp_bound` is far smaller
     once n ≫ C. Prove the epoch confidence with the sharp form.
  3. A tighter δ split: union over arms × epochs instead of log(2H/δ) with RKHS-wide β.
- **RUN.** `python experiments/frpe_finite_screen.py F1 4` with the policy `FRPE[C,practical]` (already in the
  code) versus FC[0]. Report this as EXPLORATORY: no theorem covers it yet.
- **PASS.** Clean ratio ≤ 1.15 and in-plateau gain versus FC[0] in ≥ 2 families.

## D4 [RUN] Long-horizon mechanism check

F10 has been **run: FAIL** (FRPE / FC[0] = 5–8.5 at T ≤ 5e4). Lower priority now. Only rerun after D3 shrinks
Z_rep, because Z ≈ 24 makes the width 190–330 at C = 64.

- Grid: T ∈ {1e4, 5e4}, K = 32, C ∈ {0, 8, 64}, r = 0.5 in-plateau, 10 seeds.
- Command:

  ```bash
  python experiments/frpe_finite_screen.py F10 4
  ```

- Next step, on Kaggle: T ∈ {1e5, 1e6} with K = 32, which is where T2's cap becomes non-zero (cap = 2 at 1e5, 6 at
  1e6).
- Kaggle: the 3 accounts are in the scratchpad accounts file. Use them in parallel with 1 grid shard per account.
- **PASS.** FRPE[C,KNOWN-CAP] beats FC[0] (paired 95% CI) at C = 64 and clean ratio ≤ 1.15 at some T.

## D5 [THEORY] γ-dependent FREQ lower bound for in-plateau count corruption

- T3 gives only Ω(C·B).
- Construction to try: M-bump packing (Cai–Scarlett §4.6), with the adversary silencing at most C pulls in total
  while any bump is queried. With bounded per-round magnitude it needs C ≥ M pulls to hide all bumps.
- Target: Ω(C · something(γ)) or a proof that Ω(C·B) is tight up to logs for FREQ.
- Harness: `experiments/frpe_lower_bound.py` (extend to an M-bump packing).

## D6 [THEORY] Continuous domain

- Use a covering argument: an ε-net of size N(ε), discretisation error B·Lip·ε, and γ for the net.
- Then Wave 3 (Forrester, Branin, Hartmann6, M1 bumps, T ∈ {300, 1000}) is runnable as generalisation evidence.
- Gated behind the finite-arm empirical gate, which **was not met** this session.

## D7 [RUN] Multi-cap adaptation (T4) / MABO

- Only after D3 or D4 passes.
- Run FRPE copies with caps {0, 1, 2, 4, …, C_max} and a corralling or model-selection master (spec 07).

## D8 [THEORY] Value-adaptive adversary

- The current proofs need a query-adaptive adversary that does not see ε_t (P2's predictable clean indicator).
- Check whether the indicator can be made predictable when c_t depends on ε_t. The adversary class
  `FreqPlateauTargetValue` already exists for tests.

## D9 [RUN] Ablation sweep on long horizons

- Once D4 shows a gain, rerun F5 (ablations: no P-IMQ, equal average, no repeat, no rare switch) at T = 5e4.
- Goal: attribute the gain.

## D10 [THEORY] Shrink Z_rep (the empirical bottleneck)

- In F10 the corruption allowance Z·C/√n dominates the width; Z_rep ≈ 24 comes from √2·A1 with A1 ≈ (L+B)/σ.
- Ideas:
  1. Use the sharp per-arm bound σA2·C/√(n−C) once n ≫ C. Its constant is σA2 ≈ (L+B)/(2σ), smaller by about 2√2.
  2. A smaller plateau L via a per-epoch centre from the previous epoch's μ. This is the A2-style centre; the
     proof must handle centre error.
  3. A median-of-means or trimmed aggregation per arm: each corruption then costs O(σ), not O(L), once n ≥ 4C.
     **This looks most promising.** It needs a new P1 and makes the corruption cost σ·C/n instead of L·C/√n.
- PASS (theory): the allowance constant is ≤ 3σ-units. PASS (empirical): F10 FRPE ≤ FC[0] at C = 64.

## Batch plan for the next session

1. D1 + D2 + D5 + D10 theory, in parallel sub-agents.
2. D4 on 3 Kaggle accounts, in parallel shards.
3. D3 locally.
4. D9, conditional on D4.
5. D6 / D7, only if gates pass.
