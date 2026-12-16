# Prior-art reading notes: details from the sub-agent paper reads (FRPE line)

Date: 2026-12-16 (completeness pass 4).

**Why this file exists.** `FRPE_PRIOR_ART.md` (matrix), `R1_RGPPE_TIGHTENING_NOTE.md` and `PRIOR_ART_NOTES.md`
already hold the conclusions. This file adds the remaining details from the sub-agent reports that were not yet in
the repo: practical defaults, extra rates, side observations and the citation list.

**Reliability.** Each item says how it was read:
- **[V]** read verbatim;
- **[S]** read only through a model-extracted summary of the page, so check it against the source before citing;
- **[O]** our own check, not the paper's claim.

---

## 1. Cai & Scarlett 2021, "On Lower Bounds for Standard and Robust Gaussian Process Bandit Optimization" (arXiv 2008.08757v2)

**Reading coverage.**
- arXiv HTML read at offsets 0, 39958 and 79916.
- The PMLR PDF returned binary only.
- Appendix B, Theorem 9 and the last ~66k characters were not read verbatim.

**Corruption model [V].**
- Budget: Σ_t max_x |c_t(x)| ≤ C. Each round is charged its sup-norm, not the value at the played point.
- Magnitude: |c_t| ≤ B0.
- The adversary knows the player's distribution Φ_t. If the player is deterministic, it therefore knows x_t.

**Theorem 3 [V].**
- Holds for deterministic algorithms in the noiseless setting.
- Requires Θ(1) ≤ C ≤ T^{1−Ω(1)}.
- Rates: SE Ω(C (log T)^{d/2}); Matérn Ω(C^{ν/(d+ν)} T^{d/(d+ν)}).
- Table 1 adds the standard-setting lower bound to both.
- Proof idea: the adversary pushes all values to 0 until the budget runs out, with T·ε = Θ(C·M).

**Additive form ruled out [V].**
- §3.2 says Theorem 3 rules out the "Õ(R⁽⁰⁾ + C)" improvement for deterministic algorithms in the RKHS setting.
- Existing upper bounds have the form O(C·R⁽⁰⁾).
- Concrete case [O]: d = 1, ν = 1, C = T^{0.9}. The lower bound is T^{0.95}, while R^std + C ≈ T^{0.9}.

**Internal inconsistency in the paper [V].**
- The §3.2 text says the Bogunovic et al. SE term is Õ(C√(T(log T)^{2d})).
- Table 1 writes (log T)^d.

**Consistency of an O(√(Tγ_T) + Cγ_T) form [O].**
- Matérn: the lower bound never exceeds √(Tγ) + Cγ.
- The two touch at C ≈ T^{(1−g)/2}, where g = d/(2ν+d). For d = 1, ν = 1, at C = T^{1/3} both sides equal T^{2/3}.
- SE: Cγ ≈ C(log T)^{d+1}, which is consistent with C(log T)^{d/2}.
- This check is the basis of `FRPE_PRIOR_ART.md` Q6.
- Theorem 3 is for the additive (ADD) model. It does **not** transfer to count-FREQ (corrected in D5).

**Theorem 9 [S].** The Fast-Slow upper bound is O((B + C + √ln(1/δ))√(γT) + γ√T), for an algorithm that knows C.

## 2. Bogunovic, Li, Krause, Scarlett 2022, RGP-PE (arXiv 2202.01850v2)

**Reading coverage.**
- HTML read at offsets 0 and 39958.
- Lemmas 10–15 and the proof of Theorem 3 (characters ≈ 79,916–152,411) only as [S].
- The PDF returned binary only.

**Algorithm [V].**
- Epoch lengths: l_h = 2^{h+1}.
- Rare switching: switch when det(I + λ⁻¹K) grows by a factor η.
- Repeats: u_h(x) = ⌈l_h max{ξ_h(x), ψ}⌉, with theory choice ψ = ln η/(2γ_T).
- Elimination width: β_h + C√u_h/(l_h ψ λ).
- The paper explicitly assumes C is known; unknown C is not done.

**Practical defaults used in its experiments (§4.1, §4.4) [V].**
- The width is replaced by β_h + b·C/√u_h with **b = 0.1**.
- ψ = 0.5, η = 2, σ = 0.02, λ = 1, T = 50000.
- β_h = 4 for f1 and 6 for Robot3D.
- The analysis reportedly uses η = e [S].

**Explicit bound, Eq. (102) [S].** R_T ≤ u_0 B + 24 H̄ (β_H̄ √(η(2λ+1)Tγ_T) + C √(12η(2λ+1)γ_T³)/(λ ln η)).

**Origin of γ^{3/2} [S + O].**
- One factor γ comes from 1/ψ.
- One factor √γ comes from the maximum posterior standard deviation √(γ_l/l).
- The Cauchy–Schwarz step in Lemma 2 gives the √u.
- |S_h| enters only through u_h ≤ l(2 + ψ|S_h|), which is O(1) under the chosen ψ.
- R1 builds on this.

**Other properties [V].**
- No heteroscedastic or robust likelihood: the noise is homoscedastic and the only weighting is a uniform per-point average.
- Makarova et al. 2021 and Martinez-Cantin et al. 2018 are cited only in the introduction.

## 3. Ezzerg, Bogunovic, Knoblauch, "Robust Bayesian Optimisation with Unbounded Corruptions" (RCGP-UCB)

**Venue [V, PMLR landing page].**
- ICML 2026, PMLR vol. 306, pp. 28528–28565; arXiv 2511.15315.
- OpenReview zlnoC4YPQ1.
- Code: github.com/EZZERG/RCGP.
- **This resolves one of the merged paper's three "[exact title to verify]" references** (see §6).

**Reading coverage.** Characters 0–40k and 140k–end [V]; the middle [S].

**Model and algorithm [V].**
- Corruption: c_t ∈ ℝ∪{∞}, chosen after seeing x_t. T_c counts the rounds with c_t ≠ 0, and T_c is an input to the algorithm.
- Acquisition: μ^R + √β_t Ψ(T_c) σ^R, where β_t = (√β'_t + C_{w,T}√T_c)².
- Ψ(x) = √(1 + (xκ/σ²)(1 + xκ/σ²)) (Lemma D.11). It grows roughly linearly in x.

**Rates [V/S].**
- Theorem 4.2 (FC): Õ(Ψ(T_c)(1+√T_c)√(β'T(γ+T_c))). Tolerates α < 1/4.
- Theorem 4.3 (A2): Õ((1 + T_cΨ²)√(β'T(γ+T_c))). Tolerates α < 1/7.
- With T_c = 0 both match GP-UCB (Theorem 4.1).
- With a known σ_uc and no Ψ penalty ("oracle"), RBF would tolerate α < 1/2 (FC) and α < 1/3 (A2).
- The paper calls its proven rates conservative.

**Experiments [S].**
- T_c is estimated online as the number of observations outside the P-IMQ plateau.
- Experiments use T_c = O(T^{1/3}) and reportedly still work.
- The paper reportedly notes that **T_c = 0 also worked well in practice**. Our `RCGP_TC0_ROBUSTNESS_THEORY.md` studies when that is true, and its lock-out result shows when it is not.
- Adversaries are greedy; the Forrester one is clairvoyant about x*.

**Mechanisms [V/O].**
- None of repeats, phased elimination, rare switching or precision aggregation appears in the parts read.
- In-plateau corruptions are not discussed. That they are treated as clean is our inference [O]; this is FRPE's target gap.

**Cited works [S, bibliography not read].**
- Bogunovic et al. 2018, 2020, 2022.
- Kirschner & Krause 2021; Gupta et al. 2019; Lykouris et al. 2018.
- Altamirano et al. 2024 and Laplante et al. 2025 (RCGP).
- Martinez-Cantin et al. 2018; Li & Luo 2026 (tempered posteriors for BO).
- Frazier et al. 2025; Shen et al. 2025; Bogunovic & Krause 2021 (misspecified GP bandits).
- **Not read by us:** Li & Luo 2026, Laplante et al. 2025, Frazier et al. 2025, Shen et al. 2025. These are candidates for a full related-work section.

## 4. Kiroriwal, Pfrommer, Beyerer, "Bayesian Optimization with Fisher Information Geometry: Gradient Bounds and Trust-Region Methods" (FITR; arXiv 2609.31107v3, NeurIPS 2026)

Phase-1 relevance: FRG-BO was STOPPED because this metric was already published (`FINAL_RESEARCH_REPORT.md`).
The method details are in `PRIOR_ART_NOTES.md`. Items not recorded elsewhere:

**Paper's own Table 2 [V].**
- Setup: final best observed value, FITR-REI vs TuRBO-REI, lower is better, 11 trials.

| Problem (dim) | TuRBO-REI | FITR-REI | paper's "improvement" |
|---|---|---|---|
| Hopper (33) | −1312.41 ± 231.02 | −1536.81 ± 242.86 | +17.10% |
| HPA102-1 (32) | 219.01 ± 0.82 | 218.99 ± 0.60 | +0.01% |
| LassoDNA (180) | 0.29195 ± 0.00093 | 0.29263 ± 0.00066 | −0.24% |
| Lunarlander (12) | −283.66 ± 9.69 | −293.36 ± 23.62 | +3.42% |
| MOPTA08 (124) | 216.40 ± 0.46 | 215.70 ± 0.27 | +0.32% |
| RobotPushing (14) | −5.43 ± 0.40 | −6.45 ± 0.54 | +18.79% |
| Rover (60) | −2.63 ± 0.55 | −3.58 ± 0.19 | +36.18% |
| SVM (388) | 0.05336 ± 0.00306 | 0.05780 ± 0.00613 | −8.32% |
| Swimming (16) | −358.25 ± 1.80 | −340.55 ± 17.87 | −4.94% |

- FITR is worse on 3 of 9 problems (LassoDNA, SVM, Swimming), and gains are small on HPA102-1 and MOPTA08.
- This fits our F2 result (FITR ≈ TuRBO ≈ Euclidean TR, all CIs contain 0).

**Other details.**
- A FullFITR whitening ablation "did not outperform diagonal FITR" [V].
- Theory: Proposition 4.2 bounds the acquisition gradient by C_α·tr G [V].
  - The paper itself says it "does not imply a regret guarantee or a global convergence statement".
  - Lemma D.3 [V]: C_α ≤ (3/2)L²Σ.
  - §D.5 [V]: λ ∝ D^{1/2} gives trace Θ(D^{−1}).
- IBNN experiment: kernel "depth 33", 5 trials [V].
- No code link is on arXiv. Code is reportedly promised "once cleared" [S].

## 5. Citation screen of RGP-PE (Semantic Scholar citations API for arXiv 2202.01850, 2026-12-15)

**What the R1 audit did with these.**
- Read the abstracts of 2605.10299, 2410.07533, 2506.01625 and 2301.12061 verbatim.
- Judged the rest by title.
- None gives a C·γ_T corruption term for GP or kernel bandits.
- The nearest results it found by other search are linear-only (He et al. 2022, Õ(dC)) and eluder-dimension based (Ye et al. 2023).
- Google Scholar was not queried. **The screen is not exhaustive.**

The 14 citing papers, titles verbatim:

| Year | Title | ID |
|---|---|---|
| 2026 | Beyond Reward Suppression: Near-Optimal Offline Attacks on Warm-Start Bandits with Bounded Rewards | arXiv 2610.10000 |
| 2026 | Near-Optimal Online Learning with Non-Stochastic and Unbounded Erroneous Feedback | doi 10.1109/INFOCOM59046.2026.11571315 |
| 2026 | Nearly Optimal Algorithms for Adversarial Kernelized Bandits | arXiv 2605.10299 |
| 2025 | Robust Bayesian Optimisation with Unbounded Corruptions | arXiv 2511.15315 |
| 2025 | Robust Satisficing Gaussian Process Bandits Under Adversarial Attacks | arXiv 2506.01625 |
| 2025 | Gaussian Process Upper Confidence Bound Achieves Nearly-Optimal Regret in Noise-Free Gaussian Process Bandits | arXiv 2502.19006 |
| 2024 | Sample-efficient Bayesian Optimisation Using Known Invariances | arXiv 2410.16972 |
| 2024 | Corruption-Robust Linear Bandits: Minimax Optimality and Gap-Dependent Misspecification | arXiv 2410.07533 |
| 2024 | Stochastic Bandits Robust to Adversarial Attacks | arXiv 2408.08859 |
| 2024 | Learning from Imperfect Human Feedback: a Tale from Corruption-Robust Dueling | arXiv 2405.11204 |
| 2024 | Online Optimization Under Randomly Corrupted Attacks | doi 10.1109/TSP.2024.3392361 |
| 2023 | SmartLLM: A New Oracle System for Smart Contracts Calling Large Language Models | doi 10.1109/trustcom60117.2023.00372 |
| 2023 | (Private) Kernelized Bandits with Distributed Biased Feedback | arXiv 2301.12061 |
| 2022 | Graph Neural Network Bandits | arXiv 2207.06456 |

**To read before any novelty claim (title-only so far).** These two concern unbounded or erroneous feedback, which is close to FREQ with unbounded magnitude:
- "Near-Optimal Online Learning with Non-Stochastic and Unbounded Erroneous Feedback" (INFOCOM 2026);
- "Online Optimization Under Randomly Corrupted Attacks" (TSP 2024).

## 6. Status of the merged paper's "[exact title to verify]" references

`WORKSHOP_PAPER_MERGED.md` is not edited (spec rule). The corrections to apply when it is revised:

| Line | Placeholder | Verified title |
|---|---|---|
| 532 | Ezzerg, Bogunovic, Knoblauch [RCGP-UCB] | "Robust Bayesian Optimisation with Unbounded Corruptions", ICML 2026, PMLR 306:28528–28565, arXiv 2511.15315 |
| 535 | Kiroriwal, Pfrommer, Beyerer [FITR] | "Bayesian Optimization with Fisher Information Geometry: Gradient Bounds and Trust-Region Methods", NeurIPS 2026, arXiv 2609.31107 |
| 538 | Sandberg, Haghir Chehreghani [PE-GP-TS / HP-GP-TS] | **still unverified** (not fetched) |
