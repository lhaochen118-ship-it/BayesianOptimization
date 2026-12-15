# 08 — Prior Art and References

**Literature snapshot:** 15 December 2026. This is a focused starting list, not an exhaustive citation search. Agent must read full papers, appendices, references and follow-up work before novelty claims.

## Directly relevant GP-bandit work

1. **Ezzerg, Bogunovic, Knoblauch (2026), Robust Bayesian Optimisation with Unbounded Corruptions, ICML 2026, PMLR 306.**
   - Frequency-constrained corruption; magnitude may be unbounded.
   - FC-RCGP-UCB and A2-RCGP-UCB.
   - https://proceedings.mlr.press/v306/ezzerg26a.html
   - https://arxiv.org/abs/2511.15315

2. **Bogunovic, Li, Krause, Scarlett (2022), A Robust Phased Elimination Algorithm for Corruption-Tolerant Gaussian Process Bandits, NeurIPS 2022.**
   - Rare switching, repeated actions, phased elimination.
   - Regret \(O^*(\sqrt{T\gamma_T}+C\gamma_T^{3/2})\) under bounded cumulative additive corruption.
   - https://proceedings.neurips.cc/paper_files/paper/2022/hash/9739fdfbecb84b2cab3ba06f3ee5498b-Abstract.html
   - https://arxiv.org/abs/2202.01850

3. **Bogunovic, Krause, Scarlett (2020), Corruption-Tolerant Gaussian Process Bandit Optimization, AISTATS 2020.**
   - Fast-Slow GP-UCB; unknown bounded cumulative additive corruption.
   - https://proceedings.mlr.press/v108/bogunovic20a.html

4. **Cai, Scarlett (2021), On Lower Bounds for Standard and Robust Gaussian Process Bandit Optimization, ICML 2021.**
   - Algorithm-independent lower bounds for GP bandits and robust settings.
   - https://proceedings.mlr.press/v139/cai21f.html
   - https://arxiv.org/abs/2008.08757

## Cross-setting work

5. **Xu, Wang, Singh (2026), Corruption Robust Thompson Sampling for Gaussian Bandits, AISTATS 2026, PMLR 300.**
   - Stochastic MAB/contextual linear bandits; robust TS under total-magnitude poisoning.
   - Unknown-budget version uses conservative parameter choice; authors note it is not adaptive to actual C.
   - https://proceedings.mlr.press/v300/xu26b.html
   - https://openreview.net/forum?id=UWTP7rymyF

6. **Sinaga, Martinelli, Kaski (2025), Robust and Computation-Aware Gaussian Processes, NeurIPS 2025.**
   - RCaGP combines robust generalized Bayesian updating with approximation-induced uncertainty.
   - Include if claiming scalable/approximate GP robustness.
   - https://proceedings.neurips.cc/paper_files/paper/2025/hash/0122ad3e4a752438562297553bbf9049-Abstract-Conference.html

7. **Saday, Yıldırım, Tekin (2025), Robust Satisficing Gaussian Process Bandits Under Adversarial Attacks, NeurIPS 2025.**
   - Different robust-satisficing objective/adversary; include in boundary table.
   - https://proceedings.neurips.cc/paper_files/paper/2025/hash/4830a9b95a2f63fc4b3fe09abc18f045-Abstract-Conference.html

8. **Ziomek, Adachi, Osborne (2024), Bayesian Optimisation with Unknown Hyperparameters: Regret Bounds Logarithmically Closer to Optimal, NeurIPS 2024.**
   - Length-scale balancing; relevant only if future smoothness adaptation is considered.
   - https://proceedings.neurips.cc/paper_files/paper/2024/hash/9cf904c86cc5f9ac95646c07d2cfa241-Abstract-Conference.html

9. **Sandberg, Haghir Chehreghani (2026), Adaptive Prior Selection in Gaussian Process Bandits with Thompson Sampling, NeurIPS 2026.**
   - PE-GP-TS and HP-GP-TS; prior-selection boundary.
   - https://arxiv.org/abs/2502.01226

## Mandatory prior-art questions
For every closest paper, fill:
`objective | function class | kernel | corruption model | adversary information | budget known? | magnitude bounded? | algorithm | regret rate | repeated queries? | phase structure? | exact gap`.

Specific checks:
- Does any RCGP work already combine P-IMQ with rare switching?
- Does RGP-PE proof allow heteroscedastic, response-dependent pseudo-variances?
- Is Replication-Dilution a direct corollary of robust mean estimation or a new kernelized leverage statement?
- Existing robust GP regression for weighted repeated samples under adversarial contamination?
- Does a lower bound cover FREQ count unbounded corruption with same adversary timing?
- Can C gamma_T be derived from RGP-PE proof, or does sum remain C gamma_T^(3/2)?

No novelty or “first” claim without answers.
