# PCCE-R: does an equal-budget verification phase fix the final recommendation?

**Answer from a fresh synthetic pilot: not yet.** The shared-cap rank verifier never switched away from the incumbent at the start of its 128-evaluation suffix. Its 29.76% smaller average terminal regret against stock PCCE-R is the performance of that earlier incumbent, **not a gain attributable to verification**. The independent seed-cluster CI includes zero. Keep the allocation idea open but do not promote to a large confirmatory run.

## What was frozen and what was actually observed
See [manifest](../results/CRKPE/PCCE_TERMINAL_PILOT/manifest.json), [raw](../results/CRKPE/PCCE_TERMINAL_PILOT/raw.jsonl), [summary](../results/CRKPE/PCCE_TERMINAL_PILOT/summary.json). 12 disjoint synthetic seeds 17620–17631, 16 arms, Matérn-3/2 RKHS of norm 1.5, σ=.25, horizon T=639 or 1,023. Public cap 4 or 16 is unchanged in clean, late query-aware and late value-aware settings. PCCE-R and Clip-K-CW see identical exogenous noise arrays and objective. Clean has zero actual corruption; other scenarios reserve the full cap until the last 128 rounds and target the true top quartile; in-range QA sends −.5; VA shifts positive clean-noise readings down by .75 clipped to ±1.5. These are explicitly late, privileged simulation attacks, not all admissible ones.

All PCCE variants share *exactly* the full-horizon PCCE prefix (511 or 895 pulls); no refit at a secretly shorter horizon. Verify a hash of observed action/reward prefix for each branch. Stock PCCE and CW finish as usual. The active verifier precommits a 128-pull cyclic schedule over k=2 or k=4 finalists: include prefix recommendation first, then best remaining active arms by pooled ridge mean. No clean values select finalists or medians. Given the fresh suffix, M2/M4 return the largest sample median; R2/R4 return it **only** if robust pairwise dominance over the incumbent is established, otherwise return the prefix incumbent. Distinguish 144 paired case cells, four distinct sampling-rule replays per cell (576 trajectory evaluations; individual action traces can coincide across plots/cells), and six recommendation outputs per cell (864 outputs). The four terminal selectors share two sampling trajectories; they are not independent replicates. Prefix-equivalent no-switch terminal baseline requires no extra draws, and is not a fifth trajectory.

**New pilot criterion**, in the saved pre-compute manifest: R2 vs stock needs ≥10% lower mean terminal regret with upper 95% paired cluster CI on the terminal difference <0 and no more than 5% relative increase in mean cumulative per-round regret. **WEAK-NEG / mechanism non-demonstration**, not a directional FAIL for PCCE-R. Clean and two late-attack strata and horizon phase are reported; not benchmark G3.

| Policy | Mean terminal simple regret | Top-1 / 144 | Terminal W/T/L vs stock | Mean cumulative per round | Relative cumulative vs stock |
|---|---:|---:|---:|---:|---:|
| PCCE-R stock | .0020831 | 129 | 0/144/0 | .263610 | 0% |
| Clip-K-CW | .0030372 | 129 | 7/129/8 | .434242 | +64.73% |
| R2: certified switch | .0014632 | 126 | 6/129/9 | .274041 | +3.96% |
| M2: median only | .0046799 | 113 | 4/121/19 | .274041 | +3.96% |
| R4: certified switch | .0014632 | 126 | 6/129/9 | .290166 | +10.07% |
| M4: median only | .0113281 | 95 | 5/98/41 | .290166 | +10.07% |

- R2/R4: both zero switches, zero unsafe switches **vacuously**, zero new proof of terminal efficacy. R2–stock mean terminal difference −.000620; seed-level paired bootstrap 95% descriptive interval [−.003299,+.001736]. Seed clusters, not 144 independent files. There is a different harmful-tail versus frequency weighting: R2 had fewer exact best recommendations even while the average gap was smaller. Stock PCCE's mean cumulative was 39.29% lower than CW here; this is a synthetic experiment with only late attacks, not external validation.
- k=2/4 shortlist contains the objective maximizer on 132/141 of 144 cases respectively. This oracle statistic comes only after scoring; including more finalists does not guarantee being able to distinguish them within the allotted budget.
- M2 terminal change vs stock: clean **−22.46%**, late QA **+182.17%**, late VA **+214.28%**. On T=639 R2 equals stock in all 72 terminal cases; on T=1023 its difference is entirely the earlier cutoff's incumbent. Continuing the stock full block can change the recommendation, even though the late gated verifier never switched.
- 0 policy-engine failures and 0 stock PCCE joint-epoch failures across the 144 cells; 17/17 tests passed in the PCCE-related targeted suite (7 new tests, 10 existing), not all-repo CI. Comparing incidentally lower average loss after an early cutoff without the no-data prefix baseline would be a misleading positive.

## Statistical argument
Fix the shortlist and its cyclic order before the suffix. Conditional on the past, unedited future samples for arm a are iid continuous Gaussian with median f(a). For its m_a scheduled observations, choose the largest one-based rank r_a with P[Binom(m_a,.5)≤r_a−1]≤δ/(2k). A missing valid rank gives an unbounded interval. The clean rank interval [X_(r_a),X_(m_a+1−r_a)] contains that arm's median except for probability ≤δ/k. Union bound over the k arms includes any subsequently nominated challenger. Replacing e samples deterministically brackets the clean interval in [Y_(r_a−e),Y_(m_a+1−r_a+e)], using infinite endpoints beyond array bounds. To assert challenger a beats incumbent b, take min over integers e=0,…,C of lower_a(e)−upper_b(C−e); only strictly positive supports a switch. The actual unknown pair of hit counts satisfies e_a+e_b≤C; monotonicity of the endpoints justifies using total C, without pretending to know previously spent edits. This is a relative switch guarantee conditional on the fixed prefix, **not** an ε-optimality certificate against all arms or an extra δ guarantee for prefix eliminations. The fixed cyclic schedule can sacrifice cumulative performance and does not inherit the stock guard. Outcomes, not edits, select median finalists: simultaneous coverage, not a selected-pair marginal interval, is essential.

## Does the code ever switch?
[Independent two-arm mechanism controls](../results/CRKPE/PCCE_TERMINAL_PILOT/power.json), not BO runs: 128 unique noise seeds crossed with four prescribed gaps, two public caps, three attacks and two fixed per-arm counts; 6,144 matched settings with repeated seeds. At n=64 per arm aggregate over cap and attack: certified switches 0/768 when challenger is worse by .20, 0/768 for +.025, 1/768 for +.10, **314/768** for +.30. At n=256 per arm the corresponding counts are 0/768, 2/768, 206/768, **768/768**. For +.30, n=64, cap=4: clean 121/128, QA 100/128, VA 91/128. This distinguishes a low-power regime from a permanently disabled verifier; it is not a general coverage guarantee. Do not tune the gate using these data and then present the same fixtures as a holdout.

## Reproduce in a *new* output directory
~~~
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PYTHONPATH=src python -B -m unittest discover -s tests/crkpe -p 'test_pcce*.py'
D=/tmp/new-pcce-pilot
python -B experiments/crkpe/pcce_terminal_pilot.py --workers 2 --out "$D"
python -B experiments/crkpe/pcce_terminal_summary.py "$D"
python -B experiments/crkpe/pcce_terminal_power.py "$D/power.json"
~~~

**Next research decision.** Compare any active verifier to a do-nothing prefix-incumbent output and to a passive same-trajectory challenger. To spend active evaluations at all, require a *predictable* gap/power/cost screen calibrated on separate simulation, then have an abstention path; this is a candidate, not a solved allocation rule. Preserve a fresh independent external test and compare terminal, cumulative and anytime performance separately. Include non-dyadic horizon phase as a design axis. Do not rerun this synthetic grid.
