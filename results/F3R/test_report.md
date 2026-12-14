# F3-R — Redesign Test: Robust Outcome Scaling Before RCGP (v1.0)

**Status: FAIL (7/18 cells, threshold 9). The Fisher-geometry collapse persists, so FRG-BO is STOPPED.**

## What changed vs F3
RCGP now receives y scaled by median / (1.4826·MAD), computed from the observed data only, with `standardize=False`. Upstream code is untouched. Everything else is identical, including seeds and corruption. 180 runs, 0 failed.

## Results
- D_G(RCGP) is still ≈0.93–1.00 in every cell.
- The RCGP trace ratio tr(G_corrupt)/tr(G_clean) is 0.0001–0.66. On Branin it is 0.0002–0.005, worse than GP (0.01–0.03).
- Passing cells: 7/18, each with differences ≤0.07 in D_G.
- Side effect: robust scaling *does* further improve the RCGP posterior mean under corruption. Relative RMSE fell, e.g. Branin C=4, A=100: 6.34 → 3.76; Hartmann6 C=4, A=100: 1.51 → 1.47.

## Interpretation
The collapse is not caused by outlier-inflated standardisation alone. The robust posterior variance and/or the down-weighting structure itself flattens ∇μ/σ under corruption. A Fisher-metric trust region on a robust GP therefore has no stable geometry to exploit in these settings. Together with:
- F1: rank(G) ≤ 2, so damping dominates d−2 directions;
- F2: the FITR metric is identical to ours and shows no detectable geometric advantage on synthetic problems;

FRG-BO has no supported differentiating result.

## Decision
**FRG-BO: STOP.** F4 pilot and F4 confirmation are not launched (their gate failed). This is a negative result and is preserved.
