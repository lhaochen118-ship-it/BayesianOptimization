# 03 — FRPE-RCGP Algorithm Specification

## 1. Contract

FRPE-RCGP is epochal. Within an epoch it constructs a batch of distinct actions using only input/kernel geometry and active set. It then repeats those actions, obtains RCGP pseudo-observations, aggregates by precision, and updates the active set once at epoch boundary.

The algorithm must not use current-epoch rewards to decide which new distinct action to add during that same epoch.

## 2. Inputs

```text
X                 finite candidate domain
K                 kernel matrix on X
T                 total query budget
sigma             known clean-noise scale
B_k               known RKHS norm bound (or separate prior assumption)
delta             total failure probability
C_cap             public corruption-count cap used by algorithm
L, c              fixed-centre P-IMQ plateau and shape
eta               rare-switching determinant threshold, eta > 1
psi               minimum-repeat fraction; initial choice ln(eta)/(2 gamma_T)
```
`C_cap` is not the true hidden count. The algorithm never receives `C_true`, corruption masks or clean reward metadata.

## 3. Pseudocode

```text
ALGORITHM FRPE-RCGP

INPUT: X, K, T, sigma, B_k, delta, C_cap, L, c, eta, psi

INITIALIZE:
    ActiveSet A_0 <- X
    h <- 0
    remaining_budget <- T

WHILE remaining_budget permits a complete epoch:

    1. Set design length l_h = 2^(h+1)
       Set S_h <- empty
       Set input-only design covariance V_h <- K
       Set t_ref <- 0

    2. DESIGN PHASE (no reward-dependent switching):
       FOR j = 1,...,l_h:
           x_j <- argmax_{x in A_h} design_sd_{t_ref}(x)
           Add x_j to S_h
           Update input-only design covariance using x_j
             and fixed noise sigma^2
           IF det(I + sigma^(-2) K_design) >
              eta * det(I + sigma^(-2) K_design_at_t_ref):
                  t_ref <- j
                  freeze/recompute design covariance
       END FOR

       xi_h(x) = count{x_j=x}/l_h for x in S_h

    3. REPEAT ALLOCATION:
       n_h(x) <- ceil(l_h * max(xi_h(x), psi))
       n_min,h <- min_x n_h(x)
       Ensure n_min,h >= floor(l_h * psi)
       If epoch does not fit remaining_budget:
           do not partially eliminate; use declared final-epoch rule.

    4. OBSERVATION PHASE:
       Instantiate a fresh fixed-centre FCModel for this epoch.
       Query every x in S_h exactly n_h(x) times in a fixed,
       predeclared order. Do not change order based on rewards.
       For each observed y_i at x:
           (ytilde_i, v_i, flag_i, weight_i) <- PIMQ(y_i,g(x),L,c,sigma)
           Add (x,ytilde_i,v_i) to epoch posterior.
           Log flags/weights for diagnostics only.
           Never expose true corruption metadata to policy.

    5. PRECISION AGGREGATION:
       For each x in S_h:
           a_x <- sum_i 1/v_i
           b_x <- sum_i ytilde_i/v_i
           vbar_x <- 1/a_x
           ybar_x <- b_x/a_x
       Verify individual-observation posterior equals grouped posterior.

    6. ROBUST CONFIDENCE:
       Compute epoch posterior mean mu_h^R and sd_h^R.
       Compute beta_h from the declared RKHS/noise confidence theorem.
       Delta_h <- Z_rep * C_cap / sqrt(n_min,h)
       Use a sharper proved action-specific penalty if available.
       UCB_h(x) <- mu_h^R(x) + (beta_h + Delta_h)*sd_h^R(x)
       LCB_h(x) <- mu_h^R(x) - (beta_h + Delta_h)*sd_h^R(x)

    7. PHASED ELIMINATION:
       A_(h+1) <- {x in A_h :
                   UCB_h(x) >= max_{z in A_h} LCB_h(z)}
       Assert A_(h+1) subset A_h.
       Assert maximizer retained whenever confidence event holds.
       If A_(h+1) is empty, record invariant failure; never reset silently.

    8. UPDATE:
       remaining_budget <- remaining_budget - sum_x n_h(x)
       h <- h + 1
       Store epoch diagnostics and status.

END WHILE

FINAL:
    If remaining budget is too small for a complete epoch,
    use the predeclared final action rule; do not perform an
    unproved partial-epoch elimination.
    Return observed-data-selected recommendation and complete logs.
```

## 4. Critical implementation details

### Design posterior vs robust posterior
- Design posterior: covariance only, fixed homoscedastic noise σ², updated from inputs only. Controls rare switching.
- Robust posterior: epoch-local heteroscedastic RCGP posterior using \((\widetilde y_i,v_i)\). Used only for confidence and elimination after the batch.
- Do not use current-epoch reward-dependent P-IMQ flags to choose new distinct actions.

### Epoch-local data
First proof uses epoch-local robust posteriors, matching RGP-PE structure. Do not silently accumulate old epochs. A cumulative-data variant is a separate ablation and needs a theorem.

### Precision aggregation
Repeated pulls must use:
\[
a_x=\sum_i v_i^{-1},\quad b_x=\sum_i\widetilde y_i v_i^{-1},
\quad \bar v_x=a_x^{-1},\quad \bar y_x=b_x/a_x.
\]
Unweighted averaging is not equivalent when variances differ.

### Budget cap
Algorithm uses C_cap only in confidence allowance. It never estimates C from plateau flags. It must not access hidden C_x.

### Last epoch
Do not truncate an epoch and still eliminate unless proof covers partial epochs. Stop starting epochs when remaining horizon cannot complete required repeat schedule, then use a predeclared final action rule.

## 5. Pseudocode-to-code mapping
Create a table mapping each pseudocode step to function/module, input/output fields, proof obligation and test ID. Do not begin confirmation until reviewed.
