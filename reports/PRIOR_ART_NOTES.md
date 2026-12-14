# Prior-art notes (living document)

Status labels: **verified** = page fetched and read; **lead** = located by search only, full text not yet read.

## FRG-BO
- **verified** Kiroriwal, Pfrommer, Beyerer. "Bayesian Optimization with Fisher Information Geometry: Gradient Bounds and Trust-Region Methods" (FITR). arXiv:2609.31107 (v3, 3 Nov 2026), accepted at NeurIPS 2026. https://arxiv.org/abs/2609.31107
  - Metric: G = ∇μ∇μᵀ/Σ + ∇Σ∇Σᵀ/(2Σ²) (Cor. D.2). With Σ=σ² this is **identical** to our G = ∇μ∇μᵀ/σ² + 2∇logσ∇logσᵀ. So the metric itself is prior art.
  - The implemented FITR uses the diagonal of G (MC score estimate), damping ε = mean diag + 1e-12, and a volume-normalised axis-aligned box. TuRBO control logic; success = observed improvement. LogEI.
  - Theory: an acquisition-gradient bound only (Prop. 4.2). No regret or convergence guarantee (stated by the authors). No corruption or robustness analysis. No public code.
  - Remaining room for FRG-BO: (i) robustness of the metric and of TR control under adversarial corruption (FITR success/centre rules use raw observed values); (ii) rank-deficiency (rank G ≤ 2, F1) and the damping-dominated regime.

## JARBO / robust BO
- **verified** Ezzerg, Bogunovic, Knoblauch. "Robust Bayesian Optimisation with Unbounded Corruptions" (RCGP-UCB), ICML 2026, PMLR 306:28528–28565. https://proceedings.mlr.press/v306/ezzerg26a.html — stable/adaptive RCGP-UCB, sublinear regret with O(T^{1/4}) / O(T^{1/7}) corruptions of unbounded magnitude. Code: EZZERG/RCGP.
- **lead** Bogunovic, Krause, Scarlett. "Corruption-Tolerant GP Bandit Optimization", AISTATS 2020. https://proceedings.mlr.press/v108/bogunovic20a.html
- **lead** Bogunovic, Li, Krause, Scarlett. Robust elimination-type GP bandits, NeurIPS 2022.
- **lead** Posterior influence function (KL between posteriors with/without a contaminated point) for robust GPs: Altamirano et al. 2023/2024 (RCGP), Duran-Martin et al. 2024. These need checking: the PIF is close in spirit to 𝓘.
- **lead** Sinaga, Martinelli, Kaski. RCaGP (robust, computation-aware GP for BO), NeurIPS 2025. https://arxiv.org/abs/2505.21133
- **lead** Martinez-Cantin, Tee. Student-t BO with outlier diagnostics. https://arxiv.org/abs/1712.04567

## MABO
- **lead** Locatelli, Carpentier. "Adaptivity to Smoothness in X-armed Bandits", COLT 2018. https://proceedings.mlr.press/v75/locatelli18a.html — no strategy adapts optimally to unknown smoothness for *cumulative* regret (with matching lower bounds).
- **lead** Hadiji. "Polynomial Cost of Adaptation for X-Armed Bandits", NeurIPS 2019. https://arxiv.org/abs/1905.10221 — characterises the adaptation cost; for *simple* regret adaptation is reported possible.
- **lead** Cai, Scarlett. "On Lower Bounds for Standard and Robust GP Bandit Optimization". https://arxiv.org/abs/2008.08757 — corruption-dependent lower bounds for robust GP bandits.
- Consequence: "an adaptation cost exists" (H-M3) is already established for cumulative regret without corruption, and corruption lower bounds exist for known smoothness. Any MABO novelty must lie in the **joint** unknown-smoothness × corruption-budget setting for adaptive BO, and must be stated relative to these results.
