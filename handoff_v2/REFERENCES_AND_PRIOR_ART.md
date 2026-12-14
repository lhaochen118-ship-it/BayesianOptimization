# References and Prior-Art Checklist

**Accessed:** 14 December 2026. This is a verified starting set, not a claim that the literature review is exhaustive. The Agent must search citations, references, and newer versions before writing a novelty statement.

## Essential robust BO and corruption references

1. **Bogunovic, Krause, Scarlett (2020).** *Corruption-Tolerant Gaussian Process Bandit Optimization.* AISTATS 2020, PMLR 108.
   - Includes Fast-Slow GP-UCB and an explicit unknown-corruption-level algorithm (Algorithm 3, Theorem 10).
   - Model: bounded cumulative additive corruption; bounded reward range.
   - https://proceedings.mlr.press/v108/bogunovic20a.html
   - PDF: https://proceedings.mlr.press/v108/bogunovic20a/bogunovic20a.pdf

2. **Bogunovic, Li, Krause, Scarlett (2022).** *A Robust Phased Elimination Algorithm for Corruption-Tolerant Gaussian Process Bandits.* NeurIPS 2022.
   - Robust GP phased elimination; corruption-dependent regret term.
   - https://proceedings.neurips.cc/paper_files/paper/2022/hash/9739fdfbecb84b2cab3ba06f3ee5498b-Abstract-Conference.html

3. **Ezzerg, Bogunovic, Knoblauch (2026).** *Robust Bayesian Optimisation with Unbounded Corruptions.* ICML 2026, PMLR 306.
   - FC-RCGP-UCB and A2-RCGP-UCB; frequency-constrained corruptions with unbounded magnitude.
   - Formal confidence multipliers depend on \(T_c\); paper experiments estimate \(T_c\) using P-IMQ plateau exceedances.
   - https://proceedings.mlr.press/v306/ezzerg26a.html
   - arXiv: https://arxiv.org/abs/2511.15315

## Essential prior-selection references

4. **Sandberg, Haghir Chehreghani (2026).** *Adaptive Prior Selection in Gaussian Process Bandits with Thompson Sampling.* NeurIPS 2026.
   - PE-GP-TS and HP-GP-TS; clean Gaussian feedback.
   - https://arxiv.org/abs/2502.01226

5. **Ghosh, Basu (2016).** *Robust Bayes estimation using the density power divergence.* Annals of the Institute of Statistical Mathematics.
   - R-alpha posterior and DPD-based robust estimation; establishes that DPD itself is not new.
   - https://doi.org/10.1007/s10463-014-0499-0
   - PDF: https://www.ism.ac.jp/editsec/aism/pdf/s10463-014-0499-0.pdf

6. **Knoblauch et al. (2019)** and **Bissiri, Holmes, Walker (2016)** — generalized Bayes / loss-based updating. Read the exact papers and identify which posterior consistency and calibration results are applicable to adaptive BO.

## Essential benchmark reference

7. **Doumont, Christie, Moss, Hennig (2026).** *BO-Arena: An Evolving Benchmark for High-Dimensional Bayesian Optimisation.* NeurIPS 2026, Evaluations & Datasets track.
   - Use the actively maintained package and canonical baselines; do not use the archived paper-ablation repository as the maintained package.
   - Official package: https://github.com/bo-arena/bo-arena
   - Paper: https://arxiv.org/abs/2611.10198

## Repository-local prior-art and result files

- `reports/PRIOR_ART_NOTES.md`
- `reports/MATHEMATICAL_VERIFICATION.md`
- `reports/FINAL_RESEARCH_REPORT.md`
- `reports/EXPERIMENTAL_SUMMARY.md`
- `reports/RESEARCH_LOG_AND_HANDOFF.md`
- `results/M1/test_report.md`
- `results/M2/test_report.md`
- `results/M3/test_report.md`
- `results/M3C/test_report.md`
- `results/M4/test_report.md`

## Mandatory literature-review checklist

Before claiming novelty, search and read:
- all papers citing Fast-Slow GP-UCB and unknown-corruption bandits;
- all papers citing FC-RCGP-UCB/A2-RCGP-UCB;
- robust GP regression and robust conjugate GP papers (including P-IMQ/RCGP);
- robust generalized Bayes and proper scoring rules under sequential/adaptive sampling;
- prior-selection GP-bandit papers, including PE-GP-UCB/TS, HP-GP-TS, EGP-TS, and regret-balancing approaches;
- adaptive policy stability, algorithmic stability, sequential information, and robust bandit feedback literature;
- papers from ICML, NeurIPS, COLT, AISTATS, UAI, JMLR, TMLR, and relevant arXiv updates through the search date.

For each closest paper, write:
`assumption | adversary | known/unknown quantity | algorithm | theorem | what is not covered | exact difference of this project`.

No “first”, “novel”, or “unexplored” claim is allowed without this table.
