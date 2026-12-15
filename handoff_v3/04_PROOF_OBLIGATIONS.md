# 04 — Theorem Register, Proof Skeleton and Stop Conditions

## Dependency graph

```text
P0: exact P-IMQ algebra and constants A1/A2
 |
 v
P1: Replication-Dilution Lemma
 |
 v
P2: clean-noise martingale bound with random corrupted weights
 |
 v
P3: epoch-wise robust RCGP confidence
 |
 v
P4: rare-switching / information-gain control
 |
 v
T1: FRPE-RCGP known-cap regret theorem
 |
 +------------------+
 |                  |
 v                  v
T2: budget-free     T3: FREQ lower bound /
cap corollary       sharpness
 |
 v
T4: optional multi-cap / MABO adaptation
```

If P1 or P3 fails, stop the algorithmic claim. Do not skip to large experiments.

## P0 — P-IMQ influence envelopes
Prove:
\[
A_1=\sup_{e\ge0}\frac{L+B+e+\sigma^2/c}
{\sigma\sqrt{1+e^2/c^2}}<\infty,\quad
A_2=\sup_{e\ge0}\frac{L+B+e+\sigma^2/c}
{\sigma^2(1+e^2/c^2)}<\infty.
\]
Required: exact derivative/critical-point analysis or a valid deterministic numerical upper certificate; asymptotics at e=0 and e→∞; verify no omitted P-IMQ term; compare with repo's existing Z; show \(Z_{\rm rep}\) finite.

PASS: rigorous finite envelope and code agrees to tolerance. FAIL: either supremum unbounded or formula mismatch. INCONCLUSIVE: numerical maximizer not certified.

## P1 — Replication-Dilution Lemma
Prove the boxed inequality in `02_THEORETICAL_MODEL.md` for all n_x and C_x. Include both cases and boundary cases.

PASS: complete proof with exact constants; property tests find zero violations. FAIL: counterexample or proof only covers minority corruption. INCONCLUSIVE: only equal variances or in-plateau case handled.

## P2 — clean-noise concentration with response-dependent corrupted weights
The aggregate variance depends on all v_i, and corrupted v_i can depend on realized observation. A standard weighted self-normalized theorem cannot be invoked without justification.

Required route:
1. Define clean-round martingale using only uncorrupted observations.
2. On clean event, v_i=σ² and ytilde_i=y_i.
3. Use corrupted pseudo-precision terms as nonnegative additions to design precision.
4. Establish PSD monotonicity to upper-bound clean-noise contribution using a predictable clean-only design matrix.
5. Derive time-uniform confidence over all epochs and finite arms.

PASS: full filtration/self-normalized proof. FAIL: proof assumes corrupted v_i predictable. INCONCLUSIVE: only fixed-time coverage when algorithm needs simultaneous epoch coverage.

## P3 — epoch-wise robust confidence theorem
Target:
\[
|\mu_h^R(x)-f(x)|\le
\left[\beta_h+
Z_{\rm rep}\sqrt{\sum_{a\in S_h}C_{h,a}^2/n_{h,a}}\right]\sigma_h^R(x).
\]
Prove RKHS bias, clean-noise term, corruption vector term, union bound over arms/epochs, heteroscedastic aggregation, and log determinant upper bound by \(\gamma_T\).

PASS: simultaneous over all h,x with probability ≥1−δ. FAIL: hidden corruption labels enter algorithm or theorem. INCONCLUSIVE: fixed design only, not adaptive-across-epochs.

## P4 — rare-switching and information gain
Reproduce RGP-PE rare-switching argument but adapt to epoch-local heteroscedastic RCGP posterior. Prove:
- distinct actions per epoch controlled by determinant threshold;
- each selected action gets at least n_min repetitions;
- total epoch length and final-epoch handling are valid;
- sum of posterior variances over clean queries is controlled by kernel information gain;
- response-dependent corrupted variances do not invalidate the bound.

PASS: exact inequalities/constants traced through RGP-PE proof. FAIL: n_min or determinant argument fails. INCONCLUSIVE: only asymptotic order without finite-horizon terms.

## T1 — FRPE-RCGP regret theorem (known cap)

Primary target:
\[
R_T\le\widetilde O(\sqrt{T\gamma_T}
+Z_{\rm rep}C_{\rm cap}\gamma_T).
\]
Fallback:
\[
R_T\le\widetilde O(\sqrt{T\gamma_T}
+Z_{\rm rep}C_{\rm cap}\gamma_T^{3/2}).
\]

Agent must re-derive phase summation. Do not infer the \(\gamma_T\) exponent by comparing one confidence term to RGP-PE's term.

Proof: active-set optimum retention; phase-wise regret decomposition; clean uncertainty sum; sum corruption penalties using \(\sum_h C_h\le C\); repeated-count effects; final partial epoch; constants/log factors.

PASS: fallback fully proved, and primary theorem if sharper sum closes. FAIL: no nontrivial regret bound. INCONCLUSIVE: one specific phase-summation lemma unresolved.

## T2 — budget-free cap corollary

For a proved rate \(\widetilde O(\sqrt{T\gamma_T}+Z_{\rm rep}C G(\gamma_T))\), choose:
\[
C_{\rm cap}(T)=
\left\lfloor\frac{\sqrt{T\gamma_T}}
{Z_{\rm rep}G(\gamma_T)}\right\rfloor.
\]
Algorithm receives no true C and has clean-order regret for C≤C_cap. This is a predetermined robustness radius, not adaptation to arbitrary C.

PASS: cap computable from public constants and theorem uniform for all C≤C_cap. FAIL: cap depends on hidden C/objective. INCONCLUSIVE: fixed-horizon only when unknown-horizon is required.

## T3 — lower bound / sharpness

Use repo's separated bump construction and Cai–Scarlett lower-bound methodology. Prove an algorithm-independent lower bound specifically for FREQ count C with in-plateau corruption.

Do not substitute \(C_{\rm add}=CL\) into an ADD lower bound unless the constructed adversary actually uses at most C nonzero rounds.

Target: identify unavoidable C/kernel dependence; determine whether \(\gamma_T\) or \(\gamma_T^{3/2}\) can improve; characterize unknown-C adaptation price.

PASS: lower bound with exact FREQ model. FAIL: construction violates count budget or uses another model. INCONCLUSIVE: only ADD/REP lower bound.

## T4 — optional multi-cap adaptation

Only after T1 PASS:
- instantiate FRPE experts with caps \(C_\ell=2^\ell\);
- derive a master or nested elimination rule;
- prove regret against best valid cap expert;
- show clean overhead is not old \(\widetilde O(T^{3/4})\).

Do not reuse old MS-FRCGP schedule without a fresh proof. Do not default to DPD predictive scores.

PASS: theorem with explicit adaptation penalty. FAIL: polynomial clean overhead or master requires clean feedback. INCONCLUSIVE: M3C-style empirical evidence only.

## Independent proof audit
Before theorem PASS:
- reviewer 1 checks filtration and adversary timing;
- reviewer 2 checks matrix inequalities and precision aggregation;
- reviewer 3 independently derives phase sum;
- theorem assumptions are asserted in config/runtime.
If no independent review, mark `SELF_AUDITED_ONLY`.
