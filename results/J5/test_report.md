# J5 — Sequential JARBO Pilot (v1.0-pilot, 5 seeds, T=100)

**Status: FAIL. No deployable JARBO variant improves on the strong robust baselines in any setting, and influence-based widening costs 2.5–11× regret on clean data. JARBO → STOP.**

## Setup
- **Settings:** J5-A Forrester clean; J5-B Forrester random; J5-C Branin random; J5-D Branin adaptive; J5-E Hartmann6 adaptive; J5-F Ackley10 random.
- **Noise and corruption:** noise 0.1·sd(f); C=⌊T^{1/3}⌋=4; magnitude 10·sd(f). The adaptive adversary (declared) sees x and x* and subtracts A within radius 0.2√d of x*.
- **Shared across all 11 methods:** Sobol init, acquisition optimiser (512 raw + 64 local candidates, top-10 Adam refinement), upstream theory β-schedule, λ_I=1.
- **Methods:**
  - Baselines: `gp_ucb`, plus upstream-config `rcgp_ucb`, `rcgp_adaptive` and `a2rcgp`.
  - JARBO variants per spec: `jarbo_loo`, `jarbo_rw`, `jarbo_count`.
  - ORACLE variants: `jarbo_oracle_clean`, `jarbo_oracle_rcgp`.
  - Redesigns: `jarbo_pw` (pointwise) and the competitor `trimmed_ucb`.
- 5 paired seeds, 330 runs, 0 failed runs, 0 failed steps.

## Results: median cumulative clean regret
| Method | A clean | B Forr. rand | C Bran. rand | D Bran. adapt | E Hart6 adapt | F Ackley10 rand |
|---|---|---|---|---|---|---|
| gp_ucb | 74.9 | 480.4 | 4001.5 | 3213.2 | 267.5 | 2138.5 |
| rcgp_ucb | 71.6 | 332.4 | **2370.5** | 3417.9 | 291.0 | 2110.6 |
| rcgp_adaptive | 82.6 | 392.3 | 4034.8 | 4236.5 | 314.0 | 2147.4 |
| a2rcgp | 69.8 | 372.0 | 2724.1 | **2083.8** | 255.0 | 2138.6 |
| jarbo_loo | 187.3 | 686.2 | 2799.9 | 1782.3 | 312.0 | 2139.9 |
| jarbo_rw | 831.4 | 1183.3 | 14271.5 | 13977.7 | 283.4 | 2145.0 |
| jarbo_count | 255.2 | 572.2 | 7304.1 | 7165.6 | 320.0 | 2148.0 |
| jarbo_pw (redesign) | 448.4 | 1199.5 | 15725.1 | 14850.6 | **243.6** | **2101.1** |
| trimmed_ucb | 101.9 | **45.7** | 7616.5 | 7009.6 | 318.9 | 2148.4 |
| *ORACLE* jarbo_oracle_clean | 52.2 | 603.5 | 5454.6 | 5292.6 | 314.0 | 2146.9 |
| *ORACLE* jarbo_oracle_rcgp | 71.6 | 853.9 | 8821.0 | 9705.4 | 306.4 | 2147.7 |

Relative change vs the best robust baseline in each setting, paired bootstrap 95 % CI:
- **jarbo_loo:** D −14 % [−29 %, +12 %]; worse or no different elsewhere.
- **jarbo_pw:** E −4 % [−10 %, +13 %] and F 0 %; +261 % to +613 % in B, C, D.
- **trimmed_ucb:** B **−86 % [−93 %, −46 %]**; +221 % and +236 % in C and D.
- **Clean-setting regret / gp_ucb:** rcgp 0.96, a2rcgp 0.93, loo 2.50, count 3.41, pw 5.99, rw 11.1.
- **Median wall-clock per run (s):** gp 37, rcgp 62, JARBO variants 63–97, a2rcgp 161.

## Pre-registered rule
A deployable JARBO variant must give ≥10 % improvement in ≥2 settings with a CI excluding 0, and clean regret within 10 % of gp_ucb. This is met by **no JARBO variant**. `trimmed_ucb` wins only J5-B, and it is not a JARBO variant.

## Interpretation
1. Multiplying σ by (√β+λ𝓘̂) turns the policy into near-pure exploration, because 𝓘̂ is in standardised-residual units, about 10–10³. This happens even with the ORACLE 𝓘. The flaw is in the mechanism, not in the estimation. It is the sequential counterpart of J2 and J4-R.
2. On clean data, the RCGP upstream configuration's false positives (J3: 46 %) make 𝓘̂>0 spuriously. This causes 2.5–11× regret, which violates the "reasonable clean performance" requirement.
3. The pointwise redesign is no better: its influence term dominates acquisition near flagged points.
4. Trimming flagged points is excellent when detection is easy (Forrester, B), but harmful on Branin. Plausibly the many false positives remove informative points; this was not separately diagnosed.
5. The strong robust baselines (RCGP-UCB, A2RCGP) remain best or tied in 5/6 settings.

## Limitations
- Pilot: 5 seeds; λ_I fixed at 1 (no sweep, by rule); T=100.
- Upstream RCGP configuration only; one corruption magnitude.

## Decision
**J5 FAIL → J6 (ablation/confirmation) blocked. JARBO direction: STOP.** The mathematical identity (J1) is Established, and the observable pointwise proxy (J3) works for diagnosis. But neither the certificate (J4-R) nor the acquisition (J5) adds value over existing robust BO.
