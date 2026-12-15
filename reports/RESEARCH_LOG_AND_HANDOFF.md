# Research Log and Handoff: Robust / Adaptive BO Programme (JARBO · MABO · FRG-BO)

**Purpose.** A new session (human or AI) should be able to evaluate everything done in the first execution session and decide what to do next, without access to that session's chat. This document is the entry point. It records:
- hypotheses and their verdicts;
- the reasoning behind every decision;
- deviations from the spec and design choices;
- positive and negative findings;
- incidents, infrastructure and operational lessons;
- open questions;
- a prioritised plan for what comes next;
- a checklist of weaknesses the reviewer should probe.

**Session date:** 2026-12-14.

**Branch:** `claude/dazzling-hawking-e8usvk` (the default branch is untouched).

**Spec v2 (branches A/B/C, run after this phase):** see `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md`.

**Companion documents (read in this order after this one):**
1. `reports/FINAL_RESEARCH_REPORT.md`: decision matrix and per-test findings.
2. `reports/EXPERIMENTAL_SUMMARY.md`: all tables, CIs, runtimes and reproduction commands.
3. `reports/MATHEMATICAL_VERIFICATION.md`: proofs, derived lemmas, counterexamples and unresolved claims.
4. `reports/PAPER_RECOMMENDATION.md`: what could be published, and readiness.
5. `reports/WORKSHOP_NOTE_NEGATIVE_RESULTS.md`: draft workshop note from the negative results.
6. `reports/PRIOR_ART_NOTES.md`: verified papers vs leads.
7. `results/<TEST>/test_report.md`: the full report for each test.
8. `handoff/`: the original research spec, unchanged. `OPERATING_RULES.md` holds the owner's added rules.

---

## 0. Bottom line (one paragraph)

> **Update from spec v2 (2026-12-15), affects MABO N6 and next step P1.** The spec-v2 tests C3, C4, C5 and C7
> (`reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` §6) effectively ran the P1 experiment: explicit CRN pairing,
> T up to 512/1024, robust and randomised policies added. Results:
> - **N6 does not replicate as a GP-UCB property.** On the M1 bump, GP-UCB's shift per corruption beyond the direct
>   erasure has no reproducible sign at T = 512. Pooled over T = 128/256/512 in d = 2 it is 0.40 [−1.22, 1.94]
>   (query-adaptive) and 3.75 [1.45, 5.96] (value-adaptive). The SD grows with T (7.1 → 20.5 → 42.8): one corruption
>   delays *or advances* discovery.
> - On finite arms GP-UCB's shift is not significant (0.48). **GP-TS** is the policy with a persistent, growing effect:
>   dR +23 → +45, slope 0.32 for T = 128 → 1024.
> - RCGP-UCB reduces the value-adaptive shift (−3.49 vs GP-UCB, C7).
> - N7 (the value-adaptive adversary is more efficient) is **consistent**: the value-adaptive shift is significant,
>   the query-adaptive one is not.
> - Consequence for P1: by P1's own gate ("if κ does not grow with T … (a) is dead"), form (a) is **dead for GP-UCB
>   with a query-adaptive adversary**. What survives is narrower: (a′) GP-TS amplification, and (a″) a value-adaptive
>   adversary against a non-robust posterior.


Three directions were tested under a gated, pre-registered protocol: 16 executed tests/variants, 33,380 runs (F1 counted as metric evaluations) and 0 failed runs.

- **JARBO** (influence-geometry robust BO): **stopped.**
  - The math is right: the exact identity holds to 1e-12.
  - The scalar influence is anti-correlated with damage.
  - Certificates are dominated by simple trimming (27× narrower).
  - The acquisitions lose to RCGP and A2RCGP.
- **FRG-BO** (Fisher-metric trust regions): **stopped.**
  - The metric is already published (FITR, NeurIPS 2026) and has rank ≤ 2.
  - It gives no gain over TuRBO.
  - It collapses under corruption, even on robust posteriors.
- **MABO** (minimax/adaptive BO under corruption with unknown smoothness and budget): **continue, but only as theory.**
  - The lower-bound harness is validated.
  - Corruption removes information, and adaptive policies amplify the loss (about 3.3 informative observations lost per corruption).
  - Expert aggregation identifies the corruption budget but not the smoothness. Its cost versus the oracle is about 3 % (median), and at most 13 % against the best expert in hindsight.
  - No theorem has been proved.

No main-track paper is ready. A negative-results workshop note is drafted.

---

## 1. Context and owner rules

### 1.1 Owner instructions (verbatim intent; the owner writes in Vietnamese)
- Read every operating and optimisation rule in the handoff, and say how many Kaggle accounts are needed.
- **Keep output minimal.** Report only:
  - run progress;
  - research results, positive or negative;
  - requests for help (more accounts, environment setup, accepting competition rules, no GPU, CPU stuck too long, …).
- **A Kaggle session queued for more than 10 minutes must be cancelled and re-pushed.**
- At the end: put *all* results, positive and negative, in the repo so another session can evaluate them and propose next steps. Also write a workshop note from the negative results.
- Reply to the owner in Vietnamese, concisely.

### 1.2 Spec rules (handoff/docs/00, 02, 06, 08) that were enforced
- No fabrication. Negative results are preserved.
- ORACLE variants are labelled. Deployable policies never use hidden clean values or the true corruption partition.
- Upstream RCGP is never modified. It is pinned at EZZERG/RCGP@`68bd978dfe4de28aed02184efc64ea343cfa9afc`.
- float64 and Cholesky with logged jitter. Paired seeds.
- No dense hyperparameter sweeps.
- Gates: a dependent job is not launched if its gate fails.
- Per-test artifacts: config.yaml, run_manifest.json, raw_results.csv, aggregate_results.json, numerical_diagnostics.json, figures/, test_report.md, status.json.
- The four final reports listed above.

### 1.3 Spec correction found on first read
F4 pseudocode updates the trust region using `clean_objective_improves(x_next)`. This uses hidden clean values, which is an oracle leak. It is recorded in `OPERATING_RULES.md` §4. F4 was never run (its gate failed), so this had no effect.

### 1.4 Kaggle accounts
- **Recommendation given:** 3 accounts (minimum 2). The estimate was ~300–500 CPU-hours if every wave ran. Actual use was far lower, because J6 and F4 were gate-blocked.
- **Received:** 3 accounts (credentials pasted in chat).
- **Storage:** credentials were kept only in an ephemeral scratchpad file (`accounts.txt`, mode 600), read through `BO_KAGGLE_ACCOUNTS`. **They are not in the repo.** A new session must obtain credentials from the owner again.
- **Security note:** pasting tokens in chat is not recommended. The safer route is session environment variables.

---

## 2. Chronology (what ran when, and why)

| Order | Step | Where | Outcome → gate decision |
|---|---|---|---|
| 1 | Read spec; wrote OPERATING_RULES.md; built core library (`core/linalg`, `core/gp`) | local | — |
| 2 | **J0** RCGP reproduction | Kaggle ×2 | v1 failed: `uv sync` needs `swig` (box2d-py); fixed by an env-only install. Bitwise reproducible; upstream tests broken → INCONCLUSIVE, baseline usable → J3/J5 allowed |
| 3 | **J1** influence identity | local | PASS → J2 allowed |
| 4 | **F1** Fisher metric | local | PASS (found rank ≤ 2) |
| 5 | **J2** geometry vs count | local | FAIL; scalar 𝓘 anti-correlated → redesign; J4 original blocked |
| 6 | **J2R** fresh-seed confirmation | local | FAIL again (replicated) → pointwise redesign |
| 7 | **M1** packing / KL / Fano | local | PASS → M2, M3 allowed |
| 8 | Prior-art check: FITR, RCGP-UCB, MABO leads | web | FITR metric identical to ours; MABO pieces partly known |
| 9 | **F2** FITR re-implementation | Kaggle ×3 | INCONCLUSIVE (FITR ≈ TuRBO) → only "robustness" left → F3 allowed |
| 10 | **J3** observable influence | local, RCGP env | PASS → J4-R, J5 allowed |
| 11 | **M2** corruption lower-bound construction | local | INCONCLUSIVE strictly; H-M2 supported → M4 allowed |
| 12 | **J4-R** pointwise certificate | local, RCGP env | FAIL (trimming 27× sharper) → certificate stop; J5 still allowed to test the sequential question |
| 13 | **M3** pilot (10 seeds) | Kaggle ×3 | PASS (screening) |
| 14 | **J5** JARBO pilot (11 methods × 6 settings × 5 seeds) | Kaggle ×3, RCGP env | FAIL → **JARBO STOP**, J6 blocked |
| 15 | **F3** geometry under corruption | Kaggle, RCGP env | FAIL → one pre-declared cheap redesign, F3-R |
| 16 | **F3-R** robust scaling | Kaggle | FAIL → **FRG-BO STOP**, F4 blocked |
| 17 | **M4** scaling (10,240 runs) | local | INCONCLUSIVE (diagnostic) → M3 confirmation allowed |
| 18 | **M3C** confirmation (W3-B: 30 fresh seeds, adaptive adversary, hindsight comparator) | Kaggle ×6 sessions | PASS |
| 19 | Final reports and workshop note | — | — |

---

## 3. Hypothesis register

**Spec hypotheses:**

| ID | Hypothesis (spec wording, abridged) | Verdict | Evidence | Confidence |
|---|---|---|---|---|
| H-J1 | Exact Gaussian conditioning identity is numerically verified | **Supported** | J1: error 5.8e-12, 320 cases | High (textbook result) |
| H-J2 | Equal counts → different distortion because of geometry, and 𝓘 explains it | **Split.** Geometry matters: supported (ratio 1.8–2.3×). "𝓘 explains it": **refuted** (ρ ≈ −0.75) | J2, J2R | High for the refutation (replicated) |
| H-J3 | An observable proxy tracks influence better than count | **Supported** (for the pointwise proxy) | J3: ρ 0.81–0.98 vs ≈0 | Medium. Large magnitudes make detection easy |
| H-J4 | Observable certificate: calibrated coverage without unusable width | **Refuted** (coverage yes; width 27× trimming) | J4-R | High within the tested regime |
| H-J5 | Deployable influence-aware policy beats strong robust baselines | **Refuted** | J5 pilot | Medium (5 seeds, λ_I = 1, no tuning by rule) |
| H-M1 | Separated bump family satisfies smoothness and packing | **Supported** | M1 | High |
| H-M2 | Limited adaptive corruption reduces identification information | **Supported in d ≤ 2** (strict monotonicity rule fails in some cells) | M2, M4 | Medium–high |
| H-M3 | Measurable oracle-adaptation gap when β and/or C are unknown | **Weakly supported.** Gap is small: median G 1.03 (M3C), 1.08 (pilot); significant in 2/6 cells (+5 %, +12 %). Note: the spec's PASS rule asks adaptive ≈ oracle, the opposite direction to "a gap exists". Both readings are reported | M3, M3C | Medium |
| H-M4 | Empirical scaling consistent with a derived bound | **Not supported / not testable as designed.** The slope partly restates the construction | M4 | — |
| H-F1 | Metric symmetric PSD | **Supported**, plus rank ≤ 2 | F1 | High |
| H-F2 | FITR reproducible as a fair baseline | **Partially.** Re-implemented without code; paper benchmarks not run | F2 | Low–medium |
| H-F3 | Corruption changes GP geometry more than RCGP geometry | **Refuted** (both collapse; RCGP often worse) | F3, F3-R | Medium–high |
| H-F4 | Robust Fisher TR adds value over RCGP and FITR | **Not tested** (gate blocked) | — | — |

**New hypotheses and claims generated in this session:**

| ID | Claim | Status |
|---|---|---|
| N1 | uᵀS⁻¹u = σ_U² − σ_{U∪C}² ≤ σ_U², which explains the anti-correlation of the scalar 𝓘 | Proved (elementary); empirically consistent |
| N2 | When detection succeeds, trimming dominates any certificate centred at the corrupted posterior | Empirical (J4-R). A heuristic argument: the band must contain Δμ. Not a theorem |
| N3 | Upstream RCGP Forrester config flags ~46 % of clean points | Empirical (J3). Not yet reported upstream |
| N4 | Robust posteriors protect the mean but not ∇μ/σ (Fisher collapse) | Empirical (F3, F3-R) |
| N5 | Replacement corruption contributes zero KL per corrupted round | Proved (elementary) |
| N6 | Adaptive policies amplify corruption: GP-UCB loses ~3.3 informative observations per corruption (random policy: 1.0) | Empirical (M2, d=2). **No bound.** **Spec-v2 C3: not reproducible at T = 512 for a query-adaptive adversary; significant only for a value-adaptive one. The growing effect is GP-TS's (C5).** |
| N7 | A value-adaptive adversary needs < ½ the budget of a query-adaptive one for the same suppression | Empirical (M2) |
| N8 | Clipped log-score aggregation identifies the corruption budget C (63–93 % of weight on the right C) but not smoothness ν | Empirical (M3, M3C) |
| N9 | The true-parameter oracle is not the best expert at finite T (best in only 3/6 cells in M3C; adapt_β beats it in 4/6 cells in the pilot) | Empirical. Implies G < 1 is possible, and that "oracle" should be defined as the best expert |
| N10 | Under an adaptive "hide" adversary, C = 3 more than doubles even the oracle's regret (≈42 → ≈100–110). Ignoring corruption costs 1.5–3.2× | Empirical (M3C) |

---

## 4. Reasoning chain per direction (why each decision was taken)

### 4.1 JARBO
1. J1 confirmed the identity Δμ = uᵀS⁻¹g and the Cauchy–Schwarz bound, so the *oracle* algebra is sound. That is not novel; it is Gaussian conditioning.
2. J2 asked whether 𝓘 explains damage. It is anti-correlated in d = 1, 2.
   - Mechanism: dense-region outliers have a small S, hence a large standardised residual, but a small geometric factor.
   - Consequence: the spec's acquisition (√β + λ𝓘)σ is mis-specified, because it widens most where corruption harms least.
   - J2R on fresh seeds replicated this. Decision: redesign to the pointwise quantity 𝓘·√(uᵀS⁻¹u(x)). The original J4 was blocked.
3. J3 tested whether the pointwise quantity can be observed. It can, if the corrupted support is detected; RCGP flags were nearly perfect at magnitudes 10–100 (F1 ≈ 0.95). This exposed the RCGP clean false-positive issue.
4. J4-R asked whether the certificate is useful. It is valid but very wide. The key insight: if detection works, drop the points instead (trimming is 27× sharper). The certificate only helps if detection fails, and that regime was untested. Decision: the certificate is not a contribution.
5. J5 asked whether influence helps sequential regret. No variant did, and even ORACLE 𝓘 did not help; this is a mechanism failure caused by units and scale. Clean regret was 2.5–11× GP. Decision: **STOP**; J6 blocked.

### 4.2 FRG-BO
1. F1: the metric is correct, but rank(G) ≤ 2 makes high-d trust regions damping-dominated, and G diverges near data.
2. Prior art: FITR uses an *identical* metric and was published at NeurIPS 2026, so the metric is not a contribution.
3. F2: our FITR re-implementation shows no geometric advantage on synthetic benchmarks. The only remaining angle is robustness under corruption, which FITR does not analyse.
4. F3: under corruption, the metric collapses for both GP and RCGP; RCGP is often worse because its variance inflates.
   - One cheap pre-declared fix was tried: F3-R, median/MAD scaling. It improved the mean but not the metric.
   - Decision: **STOP**. F4 blocked.

### 4.3 MABO
1. The prior-art check removed the obvious claims:
   - Smoothness-adaptation cost is known (Locatelli & Carpentier 2018; Hadiji 2019).
   - Corruption lower bounds for known smoothness are known (Cai & Scarlett; Bogunovic et al.).
   - Remaining space: the **joint** unknown (β, C) under **adaptive** corruption, and policy-dependent amplification.
2. M1: the lower-bound harness is valid (smoothness, separation, chain-rule KL and Fano are all checked). d=4 is uninformative at T ≤ 256.
3. M2: corruption suppresses KL, strongly where informative samples are scarce (d=2). Found the adaptive amplification effect (N6) and the adversary-efficiency effect (N7).
4. M3 pilot: aggregation adapts to C at small cost, but not to ν. The oracle is not the best expert.
5. M4: the slope test is partly tautological. It confirms only that the construction stays critical, i.e. identification error is flat in T. It does not test a rate.
6. M3C: confirmed M3 with 30 fresh seeds, an adaptive adversary and a hindsight comparator → PASS.
7. Decision: **continue MABO as theory**. Experiments alone cannot carry a paper here.

---

## 5. Deviations, design choices and their justification

| Item | What was done | Why | Risk for the reviewer |
|---|---|---|---|
| Branch | `claude/dazzling-hawking-e8usvk` instead of `research/bo-theory-experiments-v1` | Session branch policy | None |
| J0 environment | Installed system `swig` for `uv sync` | box2d-py build dependency; upstream code untouched | None |
| J0 pass rule | Upstream tests fail upstream (27 failures, missing `bo_framework.evaluators`) → INCONCLUSIVE, baseline used anyway | The experiment scripts run and are bitwise deterministic | Published paper numbers were **not** compared (PDF not read) |
| J1 "well-conditioned" | The spec had two definitions (noise regime vs cond(K) < 1e8). Both are reported | 7 near-noiseless cases sit at the round-off level | None |
| J2R | Added a fresh-seed confirmation before redesigning | Avoid redesigning on a fluke | — |
| J4 → J4-R | Replaced the scalar certificate with a pointwise one | J2 refuted the scalar form | J4-R's pass rule was set after J2, but before J4-R ran |
| RCGP config | Used upstream Forrester `rcgp_kwargs` everywhere (adapter) | No tuning by rule; "use upstream as is" | This handicaps RCGP-based methods on clean data (46 % false positives) and may make RCGP baselines weaker than a tuned RCGP |
| J5 | λ_I = 1, no sweep; added `jarbo_pw` (redesign) and `trimmed_ucb` (natural competitor) | Spec forbids dense sweeps; trimming was the J4-R winner | A normalised influence (𝓘 in σ units) was not tried |
| J5 β schedule | sqrt_beta = max(1, 1.7·√(2 log(t+2))), shared by all methods | Matches the upstream theory schedule | — |
| F2 | Synthetic benchmarks; exact autodiff diagonal instead of an MC score estimate; TR restart at incumbent | No FITR code; paper benchmarks heavy | F2 is a re-implementation, not a reproduction |
| F3-R | Exactly one cheap pre-declared redesign | Spec allows a limited redesign; no fishing | — |
| F4 | Not run (gate); oracle-leak correction recorded | Gate rule | — |
| M1 | Fixed L per (β, d) so that κ = 1 at T = 64; bump subsets ≤ 6 | Critical-regime design; compute | Fano over ≤ 6 bumps, not the full packing |
| M2/M4 corruption | Replacement corruption (f_0 + ε); query-adaptive and value-adaptive adversaries with declared information sets | Gives KL = 0 per corrupted round (N5) | Additive corruption not tested |
| M3/M3C β proxy | Matérn ν ∈ {1.5, 2.5} as a stand-in for β ∈ {1, 2}; functions are RFF sample paths | Practical way to get controlled smoothness | ν-paths are not Hölder-β classes |
| M3 score convention | reward = log predictive density (larger is better); η = 0.5; clip B = 5; query from an expert sampled ∝ w | Spec requires an explicit convention | One η and one B only |
| M3C | 30 fresh seeds (200–229); `adaptive_hide` adversary (sees x and f(x); subtracts 10 if f(x) ≥ q₀.₉ of f; initial design not corrupted); 6 single experts as comparators | Spec W3-B: 30 seeds, confirmation; added hindsight comparator | Bank contains the true C. H_seed is biased upward (min of 6) |
| M4 | Slope of mean simple regret vs T, with a per-T bootstrap | Pre-registered as diagnostic only | Tautological component (Δ_T set to the critical rate) |
| No dense sweeps | Respected everywhere | Spec | Some negative results could be partly tuning-dependent (see §9) |

---

## 6. Incidents and bugs (all fixed or documented)

- **J0 v1 failure.** Missing `swig`. Fixed with `pip install uv swig` in the Kaggle job.
- **Upstream pytest broken at the pin.** Documented in `results/J0/upstream_pytest.log`; not patched.
- **F1.** A BoTorch noise constraint blocked tiny noise. Fixed with `GaussianLikelihood(noise_constraint=GreaterThan(1e-12))`.
- **J3.** A garbled `__main__` block was rewritten (safe_one/all_jobs) before the final run.
- **M3.** Leftover `if False` junk was removed before the run.
- **F3-R.** An IndentationError was fixed before the run.
- **F2 sharding.** Contiguous sharding put all FITR runs in one shard, so that shard ran long. The wall-clock comparison is therefore only rough. **Lesson:** interleave jobs across shards (`all_jobs()[shard::nshards]`), which later scripts do.
- **F2 watcher.** The background watcher hit a 2-hour tool limit and was restarted for the remaining shard. No data was lost.
- **Report error caught during review.** A draft claimed "ignoring corruption costs 2.7–4.1×" in M3C. The true fixed/oracle ratio range is 1.5–3.2×. Corrected in every report before the final push.

No run failed in any final dataset (0 failed runs across all tests).

---

## 7. Infrastructure and operations (to resume work)

### 7.1 Code
- **`src/bo_research/`**
  - `core/linalg.py`: safe Cholesky with a jitter log, solves, conditional covariance.
  - `core/gp.py`: fixed-hyperparameter GP with exact LOO.
  - `jarbo/gaussian_conditioning.py`: influence decomposition.
  - `jarbo/policy.py`: sequential loop with the 11 J5 methods.
  - `frg_bo/fisher_metric.py`: G, finite-difference checks, distortion.
  - `frg_bo/trust_region.py`: Euclidean, lengthscale and FITR trust regions.
  - `mabo/bump_construction.py`: ψ constants Lip 2.170 and Hessian 21.07.
  - `mabo/adaptive_kl.py`, `mabo/policies.py`: random, GP-UCB and GP-TS policies.
  - `objectives/benchmarks.py`, `corruption/processes.py`.
  - `baselines/rcgp_adapter.py`: upstream RCGP through its own kwargs, unmodified.
  - `experiment_runner/artifacts.py`: TestDir, manifest and status writers.
- **`experiments/`**: one script per test plus `*_analyze.py`. The commands are in EXPERIMENTAL_SUMMARY §6.

### 7.2 Environments
- **Main:** Python 3.12, torch 2.15 cpu, botorch 0.18.1, gpytorch 1.15.2.
- **RCGP env:** clone EZZERG/RCGP at the pin, then `uv sync` (needs swig). It ships torch 2.8.0, botorch 0.15.1, gpytorch 1.14. Run with `RCGP_ROOT=<clone> PYTHONPATH=src <clone>/.venv/bin/python experiments/...`. This env is used for J3, J4-R, J5, F3 and F3-R.

### 7.3 Kaggle
- **Tooling:** `tools/kaggle_ops.py` with commands push, status, fetch, delete, watch, make_repo_job and make_rcgp_job.
  - Accounts are read from the file named by the env var `BO_KAGGLE_ACCOUNTS`, one `username TOKEN` per line.
  - Kaggle CLI 2.2.5 with `KGAT_` tokens, passed through `KAGGLE_API_TOKEN` with a separate `KAGGLE_CONFIG_DIR` per account.
- **Queue rule:** the CLI has no cancel command, so `watch` deletes a kernel queued for more than 600 s and re-pushes it. It never re-pushes a running kernel. No re-push was recorded in the surviving logs.
- **Job templates** (`jobs/kaggle/`) clone this repository **anonymously over HTTPS** at a pinned commit. The repository must therefore stay publicly readable, or the templates need a token.
- **Capacity observed:** 2–3 concurrent CPU sessions per account ran without queueing (4 cores each).
- **Typical durations:**
  - J0 Forrester: ~75 min per session.
  - M3C: 1,260 runs in ~75–80 min on 6 sessions.
  - Per run: single-expert M3 ≈ 70 s; 6-expert ≈ 117 s; J5 GP ≈ 37 s, RCGP ≈ 62 s, A2RCGP ≈ 161 s.
- **Credentials:** not persisted. A new session needs the owner to provide accounts again.

### 7.4 Compute actually used (approximate)
- **Local container (4 CPU):** J1, J2, J2R, F1, M1, M2, J3, J4-R and M4 (M4 ≈ 1.5 h).
- **Kaggle:** J0 (2 × 75 min), F2, J5, F3, F3-R, M3 and M3C.
- **Total:** well below the original 300–500 CPU-hour estimate, because of the gates.

---

## 8. Open questions (unresolved, ordered by value)

1. **Amplification bound (MABO).** Can the trajectory amplification κ(π) (≈ 3.3 for GP-UCB in d = 2) be bounded for UCB-type policies?
   - Does κ grow with T?
   - Is there a policy-independent lower bound that uses adaptivity, or must a minimax bound use κ = 1?
2. **Joint (β, C) adaptation.** Is there a lower-bound term for unknown (β, C) together that is not the sum of the separate costs?
3. **Budget-adaptive aggregation.** Can clipped log-score aggregation be given a regret guarantee that matches the known-C rate up to logs?
   - Why are scores informative about C but not ν? Hypothesis: corruption causes catastrophic log-score losses (large, clipped), while ν differences produce only small score differences at T = 100.
4. **Oracle definition.** Should the adaptation gap be measured against the best expert in hindsight (N9)? A theory statement should probably use the best expert.
5. **JARBO hard-detection regime.** For small magnitudes (A ≈ 1–3 sd) or adaptive corruption, detection degrades. Does the certificate become competitive with trimming there? Untested.
6. **Why trimming fails on Branin (J5).** Undiagnosed. The hypothesis is that RCGP false positives remove informative points.
7. **RCGP clean false positives (46 %).** Is this specific to the Forrester config we reused (plateau 0.75, c = empirical std, standardisation)? Does it affect published RCGP-UCB results on other benchmarks?
8. **FRG-BO variants never tried:** observation-variance metric; metric averaged over points or posterior samples (to lift rank ≤ 2); the paper's real benchmarks. Low priority: the direction is stopped.
9. **J0:** a numeric comparison with the RCGP-UCB paper's published tables was never done.

---

## 9. Weakness checklist for the evaluating session (where conclusions could be wrong)

- **JARBO "stop".**
  - The J5 pilot has 5 seeds, λ_I = 1 and untuned RCGP.
  - A variant with influence normalised to σ units, or pointwise and thresholded, was not tried. The conclusion "the mechanism fails" rests on scale and units, together with the RCGP false positives.
  - Counter-check: the ORACLE-𝓘 variants also lose, which argues for a mechanism failure.
- **J3/J4-R regime.** Large magnitudes make detection easy. The conclusions may not transfer to subtle corruption.
- **FRG-BO "stop".**
  - D_G ≈ 1 reflects metric *collapse*, which the trace ratios confirm; it is not a simple rotation. The test still used one metric normalisation and the latent variance.
  - F2 is a re-implementation on synthetic benchmarks.
- **MABO evidence.**
  - Everything is in d ≤ 2 and T ≤ 256; d = 4 is uninformative.
  - The M3/M3C β proxy uses Matérn ν. The expert bank contains the true C. One η, one B.
  - The M2 amplification was measured for GP-UCB with assumed-class hyperparameters only.
  - M4 is tautological in part.
- **Statistics.** Most per-cell CIs come from bootstrap with 5–30 seeds. The strict per-cell monotonicity rules in M2 fail in some cells because of Monte-Carlo noise.
- **Prior art.** Several items are **leads only** (not read in full): Cai & Scarlett; Bogunovic 2020 and 2022; RCaGP; posterior-influence-function papers; Hadiji; Locatelli & Carpentier.
  - Bandit work on corruption with an unknown budget (e.g. Lykouris et al. 2018; Gupta et al. 2019) and on bandit model selection or regret balancing (e.g. Pacchiano et al. 2020) was **not checked**, and is directly relevant to MABO next steps. These names are from memory and must be verified.

---

## 10. Recommended next steps (prioritised, with gates)

### P1 — MABO theory: amplification and separation (highest value)
- **Status after spec v2:** largely executed by C3/C4/C5/C7 and gated negative for GP-UCB under a query-adaptive
  adversary (see the update box in §0). Re-scope to GP-TS amplification and value-adaptive attacks before any new
  work.
- **Goal.** Turn N6 into a theorem. Two possible forms:
  - (a) a separation: GP-UCB suffers κ(T) amplification under a value-adaptive adversary with C = O(1), while a robust or elimination policy does not;
  - (b) an upper bound on κ for UCB-type policies.
- **Theory step.** Start in d = 1 with the M1 bump family and replacement corruption. Track Σ_t E_j[f_j(x_t)² 1{uncorrupted}] along the GP-UCB trajectory, after the adversary hides the bump peak once.
- **Experiments, cheap and in the existing M2 harness:**
  - add RCGP-UCB and one corruption-robust elimination policy;
  - measure κ for each policy at T ∈ {64, 128, 256, 512};
  - check whether κ grows with T.
- **Gate:** if κ does not separate policies or does not grow with T, (a) is dead.
- **Literature first:** Bogunovic 2020/2022 (elimination), Cai & Scarlett (robust lower bounds), and corruption-robust bandits with an unknown C.

### P2 — MABO theory: budget-adaptive aggregation upper bound
- **Goal.** A regret bound for aggregating experts over C (β known) under adaptive corruption, matching the known-C rate up to logs. Keep smoothness adaptation out of scope: it is known to be hard.
- **Experiments that probe robustness of N8 (no dense sweeps):**
  - (i) a misspecified bank where the true C is not in the bank;
  - (ii) T = 300;
  - (iii) η ∈ {0.1, 0.5, 2};
  - (iv) d = 3 with fewer seeds.
- Compare against the best expert in hindsight (§8 Q4). Reuse `experiments/m3_adaptive_experts.py` with a new config flag, as M3C did.
- **Gate:** if budget identification breaks under misspecification, restrict the claim.

### P3 — Finish the workshop note (low cost)
- Make the 4 figures listed in WORKSHOP_NOTE §10.
- Read the PIF papers and FITR related work in full.
- Optionally run one small-magnitude J3/J4-R cell (A ∈ {1, 3}), which reuses the scripts with a config change.
- Ask the owner before contacting the RCGP authors about the 46 % clean false-positive rate.

### P4 — Optional, only if the owner wants JARBO closed definitively
- Run the hard-detection regime (Open question 5).
- Run a normalised-influence acquisition with ≤ 3 λ values (no dense sweep).
- Do not reopen JARBO unless this beats `trimmed_ucb` and RCGP-UCB with a paired CI.

### Do not do
- Do not resume FRG-BO or F4 without a new idea that addresses rank ≤ 2 *and* collapse under corruption.
- Do not run J6.
- Do not claim the smoothness-adaptation cost as new.
- Do not present M4 slopes as rate evidence.
- Do not claim any method outperforms existing BO in general.

---

## 11. Evaluation questions to answer in the next session
1. Do you accept the JARBO and FRG-BO stop decisions given §9, or is one cheap additional test (P4 or FRG variants) justified?
2. Is P1 (amplification and separation) novel against the bandit-corruption literature? Read the leads in §9 first.
3. Is P2 tractable? What is the closest known model-selection-under-corruption result?
4. Should the workshop note be submitted, and where? It needs figures (§10 of the note).
5. What compute is needed? P1 and P2 experiments fit in the local container plus 1–3 Kaggle accounts (≈ 2–6 h).

---

## 12. File map (quick reference)

| Need | File |
|---|---|
| Decision matrix | reports/FINAL_RESEARCH_REPORT.md §1 |
| All numbers and CIs | reports/EXPERIMENTAL_SUMMARY.md, results/*/aggregate_results.json |
| Proofs and counterexamples | reports/MATHEMATICAL_VERIFICATION.md |
| Paper options | reports/PAPER_RECOMMENDATION.md |
| Negative-results paper draft | reports/WORKSHOP_NOTE_NEGATIVE_RESULTS.md |
| Literature | reports/PRIOR_ART_NOTES.md |
| Per-test details | results/<TEST>/test_report.md, config.yaml (pre-registered rule), status.json |
| Raw data | results/<TEST>/raw_results.csv (J0: individual_runs.csv) |
| Spec | handoff/docs/00–09, handoff/configs/*.yaml |
| Owner rules | OPERATING_RULES.md |
| Kaggle tooling | tools/kaggle_ops.py, jobs/kaggle/*.py |
