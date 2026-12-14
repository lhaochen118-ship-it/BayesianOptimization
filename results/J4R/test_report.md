# J4-R — Pointwise Influence Certificate: Coverage and Sharpness (v1.0, redesign after J2)

**Status: FAIL (pre-registered sharpness rule). Key negative result: the influence certificate is valid but about 27× wider than simply dropping the RCGP-flagged points.**

## Hypothesis
An observable pointwise certificate B(x)=2σ_Û(x)+𝓘̂·ĝeo(x), centred at the full-data posterior mean, achieves about 95 % coverage of f without unusably wide intervals.

## Derivation (Derived in this project, conditional)
- f−μ_full = (f−μ_U) − Δμ.
- With |Δμ| ≤ 𝓘·geo (J1) and the GP calibration |f−μ_U| ≤ √β σ_U, this gives |f−μ_full| ≤ √β σ_U + 𝓘·geo.
- The calibration step is an assumption, so nothing beyond this is claimed.

## Setup
- Data: as J3, on fresh seeds 200–219: d∈{1,2,6}; C∈{0,2,4}; A∈{10,100}; random and leverage-targeted corruption; 1,000 evaluation points. 540 runs, 0 failed.
- Seven bands, all with √β=2. The full list is in the script header:
  - `gp_ucb`: standard GP band.
  - `rcgp`: RCGP posterior band.
  - `count_infl`: count-based inflation (√β+Ĉ)σ.
  - `scalar_jarbo`: the original JARBO form.
  - `pointwise`: the redesign.
  - `trimmed`: GP on non-flagged points.
  - `oracle_pw`: ORACLE.

## Results (corrupted runs, n=480)
| Band | Mean coverage (95 % CI) | P(run coverage < 0.95) | Median mean-width |
|---|---|---|---|
| gp_ucb | 0.473 | 0.99 | 1.57 |
| rcgp (upstream posterior) | 0.878 [0.866, 0.889] | 0.60 | 7.13 |
| count_infl | 0.662 | 0.88 | 3.79 |
| scalar_jarbo (original) | 0.995 | 0.03 | **136.4** |
| **pointwise (redesign)** | **0.998 [0.997, 0.998]** | **0.002** | **16.1** |
| **trimmed** | **0.957 [0.952, 0.962]** | 0.34 | **0.60** |
| oracle_pw (ORACLE) | 0.997 | 0.008 | 14.3 |

Clean runs: the pointwise band inflates to widths of 2.6–6.6, against 0.27–1.75 for GP. This is driven by RCGP false positives (J3).

## Pre-registered rule
| Condition | Result |
|---|---|
| Coverage ≥ 0.93 in every cell | ✓ |
| Width ≤ 1.5× oracle | ✓ (1.13× overall, 1.45× in d=1) |
| Width ≤ count_infl | **✗** (16.1 vs 3.8; count_infl undercovers badly) |

Result: **FAIL**.

## Interpretation
1. The scalar original JARBO band is about 8× wider than the pointwise one. This confirms J2: scalar 𝓘 should not multiply σ.
2. The pointwise certificate is nearly as tight as its own oracle, so the estimation error is small. The *oracle itself* is wide, though: a band centred on the corrupted posterior must contain the full corruption-induced shift Δμ.
3. **Trimming dominates.** Dropping the RCGP-flagged points and using a plain GP band gives coverage 0.957 at about 1/27 of the width. Whenever the corrupted support can be detected well enough to estimate 𝓘, it can be removed instead, and that is sharper. The certificate would only add value when detection is unreliable (small magnitudes, adaptive corruption), and that regime was not covered by J3/J4-R.
4. These intervals cover partly *because* they are wide. That is a listed stop condition (docs/08 §5: "coverage achieved only with unusably wide intervals").

## Limitations
- Large magnitudes, where detection is easy.
- Fixed design.
- Coverage is empirical, not a theorem.
- The trimmed band has no guarantee either (P(cov<0.95)=0.34).

## Decision
- JARBO certificate as the central contribution: **STOP / REDESIGN**.
- The remaining JARBO question is whether influence-aware widening helps *sequential regret* in practice. J5 pilot tests this, including `trimmed_ucb` as the natural competitor.
- J6 is not allowed unless J5 shows a deployable advantage over trimmed and robust baselines.
