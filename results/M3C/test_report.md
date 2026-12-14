# M3C — Adaptation Gap Confirmation (W3-B, v1.0)

**Status: PASS (pre-registered rule). The aggregation adapts to the corruption budget under an adaptive adversary at a small, partly significant cost. Smoothness is again not identified.**

## Setup (changes from the M3 pilot)
- **Seeds:** 30 fresh paired seeds (200–229), disjoint from the pilot's 0–9.
- **Adversary:** *adaptive_hide*. Information set: it knows f and sees x_t and f(x_t). While its budget lasts, it subtracts 10 from any query whose clean value is ≥ the 0.9-quantile of f. The initial design is not corrupted.
  - Budget: C_true ∈ {0, 1, 3}.
- **Comparators:** all 6 single experts (ν, C) ∈ {1.5, 2.5} × {0, 1, 3}.
  - ORACLE = the single expert with the true (ν, C).
  - fixed = (2.5, 0).
  - Hindsight comparators:
    - *H_cell*: adapt_both vs the single expert with the lowest median regret in the cell.
    - *H_seed*: adapt_both vs the per-seed minimum over the 6 singles. This is optimistic, because a minimum over 6 noisy runs is biased low.
- **Size:** 1,260 runs (7 strategies × 2 ν × 3 C × 30 seeds), 0 failed. Run on Kaggle CPU, 6 sessions.
- **Metric:** cumulative clean regret at T = 100. Ratios are paired by seed; CIs are bootstrap 95 % CIs of the median.

## Results
| true ν, C | ORACLE R | adapt_both R | fixed R | best single (median) | G = both/oracle [CI] | H_cell [CI] | H_seed [CI] | win-rate vs fixed |
|---|---|---|---|---|---|---|---|---|
| 1.5, 0 | 41.8 | 46.8 | 49.9 | (1.5,0) | 1.05 [1.02, 1.17] | 1.05 [1.02, 1.17] | 1.19 [1.09, 1.39] | 0.53 |
| 1.5, 1 | 42.6 | 57.5 | 136.2 | (1.5,1) | 1.12 [1.00, 1.22] | 1.12 [1.00, 1.22] | 1.35 [1.17, 1.46] | 0.90 |
| 1.5, 3 | 110.3 | 110.7 | 169.5 | (2.5,3) | 0.99 [0.87, 1.23] | 1.00 [0.92, 1.18] | 1.24 [1.17, 1.38] | 0.93 |
| 2.5, 0 | 36.4 | 38.6 | 36.4 | (1.5,0) | 1.01 [0.88, 1.12] | 0.99 [0.92, 1.15] | 1.22 [1.09, 1.40] | 0.43 |
| 2.5, 1 | 41.2 | 38.4 | 126.5 | (1.5,1) | 0.94 [0.81, 1.04] | 1.07 [0.93, 1.18] | 1.23 [1.08, 1.31] | 0.97 |
| 2.5, 3 | 97.7 | 109.9 | 163.4 | (2.5,3) | 1.13 [0.92, 1.37] | 1.13 [0.92, 1.32] | 1.30 [1.13, 1.55] | 0.93 |

The adversary used its full budget in every run (mean corruptions used = C_true).

Mean final weights of adapt_both, with experts ordered (1.5,0), (1.5,1), (1.5,3), (2.5,0), (2.5,1), (2.5,3):
- C_true = 0: 0.77 / 0.75 of the weight on C = 0 experts.
- C_true = 1: 0.88 / 0.93 on C = 1 experts.
- C_true = 3: 0.81 / 0.63 on C = 3 experts.
- Smoothness: when ν = 2.5, the ν = 1.5 experts still get as much or more weight. For example, at C = 1 the split is 0.58 (ν = 1.5) vs 0.35 (ν = 2.5).

## Pre-registered rule
- Median G over cells = **1.03** ≤ 1.25 ✓
- adapt_both beats fixed in median R in **5/6** cells ✓. The 6th cell is (2.5, 0), where fixed *is* the oracle.
- **→ PASS.**

## Additional findings (not part of the pass rule)
1. **Significant adaptation costs are small.** G's CI lies above 1 in 2/6 cells: (1.5, 0) at +5 %, and (1.5, 1) at +12 % with lower bound 1.00. The H_cell CI excludes 1 in the same 2/6 cells. The largest median gap is 13 %.
2. **Ignoring the adaptive adversary costs 1.5–3.2×.** That is the ratio of fixed to ORACLE median regret when C ≥ 1: 3.1–3.2× at C = 1 and 1.5–1.7× at C = 3. One to three value-adaptive corruptions are enough.
3. **The ORACLE is the best single expert in only 3/6 cells.** In two ν = 2.5 cells (C = 0 and C = 1) the rougher ν = 1.5 expert is better. At (1.5, 3) the (2.5, 3) expert is better. This replicates the pilot: R_oracle is not a lower envelope.
4. **H_seed is 1.19–1.35, with every CI > 1.** Part of this is the selection bias of a per-seed minimum over 6 runs. It should be read as an upper estimate of the hindsight gap.
5. **Under an adaptive adversary, C = 3 more than doubles even the ORACLE's regret** (≈42 → ≈100–110). In the oblivious pilot it rose only from 39–55 to 47–56.

## Limitations
- Only d = 2 and T = 100, with one η and one clipping level B.
- Matérn ν is used as a smoothness proxy.
- The expert bank includes the true C. A misspecified bank was not tested.
- There is no regret theorem: the aggregation is a heuristic, and its scores are computed on corrupted data.

## Decision
PASS. This confirms the M3 pilot under fresh seeds and an adaptive adversary. MABO continues as a theory project, with budget adaptation as the empirically supported part.
