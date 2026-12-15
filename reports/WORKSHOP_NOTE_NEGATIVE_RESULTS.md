# What Does Not Buy Robustness in Bayesian Optimisation: Influence Certificates and Fisher Trust Regions Under Adversarial Corruption

> **Superseded** by the merged paper `reports/WORKSHOP_PAPER_MERGED.md` (2026-12-15). Kept as a source note.


*Workshop note (negative results). Draft v1, 2026-12-14. Every number is traceable to `results/<TEST>/` in this repository.*

---

## Abstract

We pre-registered and tested two natural ideas for making Bayesian optimisation (BO) robust to adversarially corrupted observations.

**Idea 1: JARBO.** Use the exact Gaussian-conditioning influence of the corrupted points to widen UCB bands or certify them.

**Idea 2: FRG-BO.** Use the Fisher pullback metric of a robust GP posterior to shape trust regions.

Both fail, and the failures are informative:

1. **The scalar influence is anti-correlated with damage.** The magnitude 𝓘 = √(gᵀS⁻¹g) is *anti*-correlated with the posterior distortion it is meant to measure (Spearman ρ ≈ −0.75, and −0.97 in d=1). This replicated on fresh seeds. The reason is an elementary leverage bound, uᵀS⁻¹u ≤ σ_U²(x). Only the pointwise product 𝓘·√(uᵀS⁻¹u) tracks damage.
2. **The pointwise certificate is dominated by trimming.** It is valid (coverage 0.998) but 27× wider than dropping the flagged points and refitting.
3. **Influence-aware acquisitions lose.** They lose to RCGP-UCB and A2RCGP and cost 2.5–11× regret on clean data. Even ORACLE influence does not rescue them.
4. **The Fisher geometry collapses under corruption.** The metric already appears in recent work (FITR) and has rank ≤ 2. Its trace collapses by 1–4 orders of magnitude under corruption, for standard and robust GPs alike, including with robust outcome scaling.

We release the harness, the pre-registration rules and all raw results.

---

## 1. Introduction

Robust BO under adversarial corruption has strong recent baselines.
- Corruption-tolerant GP bandits: Bogunovic et al. 2020, 2022.
- Robust-conjugate GPs and RCGP-UCB: Altamirano et al.; Ezzerg, Bogunovic & Knoblauch, ICML 2026.

Two "geometric" refinements look attractive on paper.

**(i) Influence.** For a GP with clean set U and corrupted set C, the posterior shift is exactly

  Δμ(x) = u(x)ᵀS⁻¹g,

so |Δμ(x)| ≤ 𝓘·√(u(x)ᵀS⁻¹u(x)) by Cauchy–Schwarz. Estimating 𝓘 from data could give certified, corruption-aware UCB bands.

**(ii) Information geometry.** The Fisher metric of the predictive Gaussian,

  G = ∇μ∇μᵀ/σ² + 2∇logσ∇logσᵀ,

could shape trust regions. Computing it on a *robust* posterior could keep the geometry intact under corruption.

We tested both ideas in a gated protocol.
- Each test had a pass rule frozen before it ran.
- Any variant that sees the true corruption partition is labelled ORACLE.
- All comparisons use paired seeds.
- Failed gates block dependent experiments.

This note reports what failed and why.

## 2. Setup (common)

- **Numerics:** float64 and Cholesky with logged jitter.
- **Baselines:** upstream RCGP code (EZZERG/RCGP@68bd978), unmodified. Its Forrester experiment reproduces bitwise across two sessions. Cumulative regret there: A2RCGP 273, RCGP 338, GP 730.
- **Corruption:**
  - random sparse;
  - leverage-targeted;
  - adaptive "hide-the-optimum": the adversary sees x and x*;
  - magnitudes 10–100 × sd(f).
- Full configurations are in `results/*/config.yaml`.

## 3. Finding 1: scalar influence measures the wrong thing (J1, J2, J2R)

The identity and the bound hold to 5.8e-12 (320 cases), and the bound is attained. Yet the scalar 𝓘 is anti-correlated with RMS posterior distortion:

| | J2 (seeds 0–19) | J2R (fresh seeds 100–119) |
|---|---|---|
| ρ(𝓘, distortion), pooled | −0.76 | −0.74 |
| ρ within d = 1 / 2 / 6 | −0.97 / −0.88 / +0.86 | −0.96 / −0.83 / +0.85 |
| ρ(𝓘·geo, distortion), pooled | 0.85 | 0.80 |
| distortion ratio, high/low-leverage sets [CI] | 2.30 [1.44, 3.12] | 1.77 [1.62, 2.77] |

**Why.** Under the U-posterior, u(x)ᵀS⁻¹u(x) = σ_U²(x) − σ_{U∪C}²(x) ≤ σ_U²(x).

Consider a corrupted point in a dense region. Its clean neighbours predict it well, so S is small and the standardised residual 𝓘 is large. But for the same reason its geometric factor is small, and it barely moves μ. Isolated points behave the opposite way. In d=6 every point is isolated, and the sign flips.

So a UCB multiplier (√β + λ𝓘)σ inflates exploration most where the corruption is *least* harmful. Geometry (leverage) does matter: the same count of corrupted points causes 1.8–2.3× different damage. But it enters pointwise, not through a scalar.

## 4. Finding 2: observable influence works for diagnosis, not for certification (J3, J4-R)

**Diagnosis works (J3).** The observable pointwise proxy 𝓘̂·ĝeo is built from RCGP-flagged points.
- It tracks oracle distortion with ρ 0.81–0.98 in 6/6 cells. Count proxies give ≈0.
- With magnitude held fixed it still wins in 10/12 cells.
- It rarely underestimates 𝓘 (3–15 %). It is therefore *not* a one-sided bound.

**Side observation.** The upstream RCGP Forrester configuration flags **46 % of points on clean data**. Every clean run has at least one flag.

**Certification does not pay (J4-R; fresh seeds, 480 corrupted runs):**

| Band | Coverage | Median width |
|---|---|---|
| GP-UCB | 0.47 | 1.57 |
| RCGP posterior | 0.88 | 7.13 |
| count-inflated (√β+Ĉ)σ | 0.66 | 3.79 |
| scalar-influence band (original design) | 0.995 | 136.4 |
| pointwise influence certificate | 0.998 | 16.1 |
| ORACLE pointwise certificate | 0.997 | 14.3 |
| **trimmed GP (drop flagged points, refit)** | **0.957** | **0.60** |

The certificate is nearly as tight as its own ORACLE. The problem is structural, not an estimation error.

A band centred on the corrupted posterior must contain the full shift Δμ. If detection is good enough to estimate 𝓘, it is also good enough to *remove* the corrupted points, and removal is 27× sharper.

The certificate could only add value where detection is unreliable (small magnitudes, adaptive corruption). **This regime remains untested.**

## 5. Finding 3: influence-aware acquisition loses to robust baselines (J5)

The pilot had 6 settings, 11 methods, 5 paired seeds and T=100, with a shared acquisition optimiser and β schedule. Median cumulative clean regret:

| Method | Forr. clean | Forr. random | Branin random | Branin adaptive | Hart6 adaptive | Ackley10 random |
|---|---|---|---|---|---|---|
| GP-UCB | 74.9 | 480.4 | 4001.5 | 3213.2 | 267.5 | 2138.5 |
| RCGP-UCB | 71.6 | 332.4 | **2370.5** | 3417.9 | 291.0 | 2110.6 |
| A2RCGP | 69.8 | 372.0 | 2724.1 | **2083.8** | 255.0 | 2138.6 |
| JARBO-LOO | 187.3 | 686.2 | 2799.9 | 1782.3 | 312.0 | 2139.9 |
| JARBO-pointwise | 448.4 | 1199.5 | 15725.1 | 14850.6 | **243.6** | **2101.1** |
| JARBO-reweight | 831.4 | 1183.3 | 14271.5 | 13977.7 | 283.4 | 2145.0 |
| trimmed UCB | 101.9 | **45.7** | 7616.5 | 7009.6 | 318.9 | 2148.4 |
| *ORACLE* JARBO (clean 𝓘) | 52.2 | 603.5 | 5454.6 | 5292.6 | 314.0 | 2146.9 |

**Pre-registered rule:** ≥10 % improvement in ≥2 settings (CI excluding 0) with clean regret within 10 % of GP. **No JARBO variant meets it.**

Clean-data regret relative to GP:

| Method | Ratio |
|---|---|
| LOO | 2.5× |
| count | 3.4× |
| pointwise | 6.0× |
| reweight | 11.1× |

Two causes, each sufficient:
- 𝓘̂ is in standardised-residual units (10–10³), so σ·(√β+λ𝓘̂) turns UCB into pure exploration. This happens even with ORACLE 𝓘.
- RCGP false positives on clean data make 𝓘̂ > 0 spuriously.

Trimming is excellent on Forrester (−86 % [−93 %, −46 %]) but loses by more than 200 % on Branin. We did not diagnose the cause; plausibly informative points are removed.

## 6. Finding 4: the Fisher geometry is prior art, low-rank and unstable (F1, F2, F3, F3-R)

**F1.** G is a sum of two rank-one terms, so rank(G) ≤ 2 in every dimension (observed at 100 % of 10,320 points). Near the data, G ~ 1/σ² and diverges as noise → 0.

Consequence: for d > 2, any metric ball {Δᵀ(G+λI)Δ ≤ r²} is a *damping* ball in at least d−2 directions.

**F2.** FITR (Kiroriwal, Pfrommer & Beyerer, arXiv:2609.31107, NeurIPS 2026) uses exactly this metric in a TuRBO-style trust region. There is no public code, so we re-implemented it. It is indistinguishable from TuRBO and from Euclidean trust regions:

| Benchmark | FITR − TuRBO, simple regret at T=200 [95 % CI] |
|---|---|
| Hartmann6 | 0.0000 [−0.0017, 0.0004] |
| Ackley20 | 0.49 [−1.25, 1.29] |
| AnisoQuad20 | −0.0002 [−0.0043, 0.0057] |

**F3 / F3-R.** We corrupted 2–8 points (10–100 × sd) and compared G before and after.

| Quantity | GP | RCGP | RCGP + median/MAD scaling |
|---|---|---|---|
| relative Frobenius distortion D_G | 0.995–1.14 | 0.95–1.00 | 0.93–1.00 |
| trace ratio corrupt/clean | 0.0015–0.99 | 0.0002–0.59 | 0.0001–0.66 |
| posterior-mean relative RMSE | 1.1–24.3 | 0.25–10.5 | lower still (e.g. 6.34 → 3.76) |

**Robust posteriors protect the mean, not the geometry.** Predictive variance inflates under corruption, so ∇μ/σ flattens and G collapses towards the damping term.

Robust outcome scaling helps the mean further but does not save the metric. Cells passing the pre-registered rule: 6/18 (F3) and 7/18 (F3-R), against a threshold of 9.

## 7. Lessons

1. **Pointwise over scalar.** Corruption damage is a pointwise, leverage-weighted quantity. Any global multiplier of σ derived from a residual norm is mis-specified (§3).
2. **Detect, then remove, before certifying.** When detection works, trimming beats certification. A certificate is only worth building for the hard-detection regime.
3. **Check clean-data behaviour of robust components.** A 46 % false-positive rate on clean data silently turns robustness machinery into a regret tax.
4. **A robust mean does not give a robust second-order geometry.** Methods that use ∇σ or 1/σ² inherit the variance inflation of robust posteriors.
5. **Low-rank metrics are mostly damping in high dimension.** Without aggregation over points or posterior samples, a pullback Fisher trust region is effectively Euclidean there.

## 8. Limitations

- Large corruption magnitudes make detection easy. Small-magnitude corruption is untested.
- Only the upstream RCGP configuration was used. Its λ, c and plateau were not tuned, by rule.
- The J5 pilot uses 5 seeds and T=100; J6 (ablations) was blocked by its gate.
- FITR results are for a re-implementation on synthetic benchmarks. The paper's real benchmarks were not run.
- The F3 analysis uses the latent-variance metric only. The observation-variance variant and sample-averaged metrics are untested.
- All quantities assume fixed or MLL-refit hyperparameters. No guarantees are claimed beyond the J1 identity.

## 9. Reproducibility

- Scripts: `experiments/`
- Library: `src/bo_research/`
- Per-test artifacts: `results/<TEST>/`
- Commands: `reports/EXPERIMENTAL_SUMMARY.md` §6
- Pre-registered pass rules: each `results/<TEST>/config.yaml`

## 10. To finish before submission

- [ ] Figures:
  - scatter of 𝓘 and 𝓘·geo against distortion, coloured by d (J2/J2R);
  - coverage–width plot for the bands (J4-R);
  - J5 regret bars;
  - trace-ratio boxplots for F3/F3-R.
- [ ] Notify the RCGP authors about the clean-data false-positive rate under the shipped Forrester configuration. Confirm whether that configuration is meant for general use.
- [ ] Read the full text of the posterior-influence-function papers (Altamirano et al.; Duran-Martin et al.) and cite them precisely.
- [ ] Optional: one small-magnitude run of J3/J4-R (A ∈ {1, 3} × sd) to check whether the "trimming dominates" conclusion survives when detection degrades.
