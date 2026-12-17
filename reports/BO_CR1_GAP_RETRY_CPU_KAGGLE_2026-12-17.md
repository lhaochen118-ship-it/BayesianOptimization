# GAP-DESIGN retry: V2 envelope and V3 ambiguity

17 Dec 2026. Start commit dfd7a81ed959591397d535e6d60d8586736a665f. Follow [frozen retry protocol](./BO_CR1_GAP_RETRY_PROTOCOL.md). Old CR1 results and the requirement of a 15% realized all-pair signed-width reduction were not edited. No blind G3.

## Labs and decision

Two new policies retained identical signed KRR certification and public cap as stock MVR. V2 searches integer allocations by worst exact pre-y all-pair signed box envelope. V3 applies simultaneous sensitivity tilts emphasizing ambiguous gaps from prior completed epochs. Both are pre-reward, guarded, and can fall back to MVR. The V3 ambiguity score is not a replacement for the realized certification metric.

| Measure | V2-envelope | V3-gap |
|:--|--:|--:|
| Matched, equal-profile median realized signed-width gain | **+0.03075%** | **0.0000%** |
| Best median gain in any of the 32 profiles | 1.438% | 0.0000% |
| Matched policy regret wins vs MVR (192 cases each) | 72 | 57 |
| Median across profile regret ratios (candidate/MVR) | 1.00162 | 1.05144 |
| Highest profile regret ratio | 1.03441 | 1.50635 |
| Number of profiles with ratio ≥2 | 0 | 0 |
| Fresh S11 | PASS | PASS |
| Frozen width gate (15%) | Not met | Not met |

**Verdict: WEAK-NEG, not research FAIL.** The result is a mechanism null for the two tried algorithms on these profiles, not a blanket impossibility. V2's typical regret was near the reference; V3 was somewhat worse. Ratios above are descriptive ratios of profile median regret, not a hypothesis test or final efficacy result. Both variants' top-two-only diagnostics in the near-tie groups were near zero or slightly worse (no independent win hidden by the global max). Profile and run definitions are in the attached manifest.

- Retry: **192 new paired cases, 576 policy runs, 3,840 matched shadow blocks**. Same objective, Gram matrix, latent tape and public cap per task. The MVR shadow shares each candidate's actual beginning-of-block state and remaining simulator budget. Charged attack locations may differ when selected actions differ. All four disjoint shards verified source hashes, manifest, receipt contents and no duplicates/missing tasks. Zero policy failures.
- Coverage: **12,288 policy runs** (4,096 for each of MVR, V2 and V3), zero observed joint failures or policy failures. This is a finite stress exercise with eight K4 profiles and 512 runs per policy/profile, exact one-sided per-cell 95% failure upper 0.5834%, not universal coverage.
- Integration: **50/50 tests**, 96 fresh smoke runs and 384 shadow blocks. Audits include feature Gram/norm, signed-radius and integer multiplicity arithmetic, pre-observation schedule freezing, no silent changes to the all-pair ceiling, fallback replay, topology/tape matching, and check/remote parity excluding runtime. No loss-of-validity detected in the tested cases.
- Compute: two complementary cloud CPU shards (55.9s and 57.1s script wall-time) and two private Kaggle CPU shards (88.8s and 91.1s script wall-time), 3 workers per shard and BLAS single-thread. Cloud coverage used 2 workers, about 63.1s. All overlapped where useful. This is not a controlled hardware speed comparison or measured queue saving; no GPU for the current float64 NumPy path. No CR1 legacy benchmark rerun.

## Is the idea fundamentally unusable? No.

The fresh main matrix includes original-generator Matérn-3/2, Matérn-5/2, and two topologies with the same planted 0.025 gap, same reward vector and different top-two covariance. Compare purely geometric setups in [near-tie fixture note](./BO_CR1_R_NEAR_TIE_FIXTURE.md). Nothing rescales the planted rewards by the observed shape. Decoy distances also vary with topology; this is not a one-coordinate causal effect.

- Positive control: weaken the near-tie bottleneck (increase planted gap 0.025→0.075, K=8, T=4,095, cap=8, clean/half-cap, independent 3 seeds). It changed certification: from **0/12** final singleton sets per method to **4/12** per method. None of the two designs improved that count over MVR. This 72-run supplement does not alter the main metric.
- [Exhaustive four-geometry diagnosis](./BO_CR1_R_DESIGN_DIAGNOSTICS.md) on all 165 K4/n8 count schedules per geometry: with KRR fixed, a shared-nuisance fixture has a 22.3% optimal-design gain, yet that apparent gain vanishes when the MVR witness is optimized. In an asymmetric fixture, schedule optimization still reduces the best **enumerated feasible** signed envelope by **29.6% after optimizing witnesses**. There was one additional certifiable elimination in its declared worst-overwrite tape check. Orthogonal/rank-one fixtures showed no schedule gain. The witness solver is feasible with recomputation, not asserted globally optimal. These are static existence/negativity controls, not large-design policy evidence.
- The exact lower-decision objective differs from half-width. For a fixed clean clipped tape and public/actual C, minimizing the signed LCB against allowed overwrites is an exact two-Hamming-ball composition, yielding a one-sided top-2C term. It can reverse the design ranking. Use it as a **retrospective** stress or optimize via past-only predicted means. Never expose latent future outcomes to the deployed sampler.

## Follow-through
Keep the current V2/V3 and frozen audit as weak-negative baselines rather than repeating the same grid. Next work: optimize witnesses separately on MVR first; only propose count allocations with a measured margin benefit beyond that estimator change; prototype a previous-data one-sided LCB-margin objective with the same conservative all-pair fallback. Refuse to mistake a narrower interval, or orthogonal toy infeasibility, for a regret conclusion. Prioritize asymmetric/nuisance geometry over more seeds in the old near-tie setting. Use a fresh confirmatory manifest only after a registered mechanism gate. Large raw traces, checked Kaggle receipts and source hashes are included in the companion archive; the repo contains code, summaries and manifests.
