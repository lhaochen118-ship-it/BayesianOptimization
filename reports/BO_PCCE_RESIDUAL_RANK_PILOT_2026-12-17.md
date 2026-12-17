# PCCE-R residual rank on shared trajectories
2026-12-17. CPU discovery only, no holdout.

**Recommendation: WEAK-NEG for residual ranking as a terminal mechanism.** Pooled ranks narrowed direct rank intervals, but signed KRR remained much tighter on average. History-derived offsets were practically no better than the same geometry-only groups. A separate, simpler direct Gaussian KS confidence family made the strongest complementary width improvement when intersected with KRR, yet also never improved the actual recommendation. Preserve it as a certificate, not an efficacy claim.

## Fixed comparison
72 new developments on 6 seed clusters, K=16, T=2,047, σ=.25, two Matérn-3/2 geometries (generic and planted .075 top-two gap), public C=4 or 16, clean/late in-range QA/late noise-aware value replacements. Both attacks start after t=803 and target the true top quartile; they do not enter the policy. Withholding true valuations applies to all group construction and certification. The stock PCCE-R observer, elimination and recommendation are unchanged when any variant is scored. This is **72 action trajectories**, each with the exact same action ordering and observations reused by all four certificate variants, not 5 independent policy runs. The final block of 1,024 pulls is planned by PCCE-R in full at t=1,024 and audited against actual actions. Prefix certificates cannot use this block. No binomial tail is calculated at a data-dependent random within-block stopping time. No certificate is extrapolated to a still-pending or incomplete epoch.

For a target i and source action a, past valid contrast bounds [L_ai,U_ai] give the pseudo-observations Y−U_ai and Y−L_ai, which bracket the ghost f(i)+ε sample deterministically on unedited positions. The theoretical fallback interval is ±B||φ_a−φ_i||; intersect with preceding signed bounds, or use geometry fallback if the past interval is inconsistent. Subtracting an arbitrary center and subtracting/adding its errors reduces exactly to these two endpoint shifts. Same-arm centering alone gives no information gain. Geometry-only pooled ranks use the same source groups, and direct rank uses only exact repeats of i and j. For each target pair, each arm's samples are assigned wholly to the closer target in feature geometry, if within .35 in RKHS reward-scale radius. The two targets always keep their own repeated queries. Other arm samples can be dropped. Groups for the two targets are disjoint; source assignment and offsets are fixed before any current-block outcomes. Group overlaps across different pairs are fine by the union bound, which never assumes independence between contrasts.

## Valid certificate under bounded count
On the valid prefix event, for a fixed pair and group with m observations, conceptual ghost values f(i)+ε_t are iid continuous Gaussian conditional on the past. Choose central ranks r,m+1−r via a predeclared binomial lower tail ≤α/2. Sort both shifted tapes separately and, for e altered positions, lower/upper rank cuts are r−e and m+1−r+e. Out-of-range indices are unbounded. The inequalities follow by removing e potentially invalid comparisons; they hold for noise-aware adaptive overwrites of selected points as well as query-aware replacement. Minimize difference of lower and upper endpoints over e and C−e, and similarly maximize for the upper contrast. The true edit counts across these disjoint groups cannot sum to more than C; padding to equality is conservative by rank monotonicity. This is outer certification, not an exact likelihood region or adaptation to the unknown cap.

Known-σ direct KS uses simultaneous DKW event conditional on the prefix. At sorted direct observed value y_(j), left/right empirical inequalities imply (j−1)/m+η as an upper bound and j/m−η as a lower bound on the model CDF at that value, interpreted as two separate inequalities. Here η=√[log(2/α)/(2m)]+e/m, because e edits perturb the entire empirical CDF by at most e/m. Invert valid probabilities with Gaussian quantiles, then use the same disjoint-group shared-C enumeration. No realized edit count is used.

Within each candidate certificate family, charge .05/(2P) to each of the 2P final-block groups where P is the frozen number of active pairs. Stock PCCE-R uses δ=.05 for its whole history/final-block simultaneous event; the intersection is individually valid at .10 by union. Do not intersect all four alternatives at a simultaneous .10 without reallocating their δ budgets. Error probabilities are not divided by the number of retrospectively observed tests. Ordinal and Gaussian KS baselines have the same allocated error.

## Results
7,332 unordered final-block contrasts per method. Ratios below are sum of compared interval widths divided by sum of **the same** geometrically clipped signed KRR widths. Raw intervals and intersections remain separate.

| Terminal certificate family | Standalone width / stock | With stock intersection | Narrower standalone pairs | New strict signs vs stock | Incumbent switches |
|---|---:|---:|---:|---:|---:|
| Direct rank | 1.89882 | .97848 | 758 | 158 | 0 |
| Same-group geometry pooling | 1.41012 | .95704 | 1,402 | 285 | 0 |
| Residual prior pooling | 1.40988 | .95696 | 1,406 | 285 | 0 |
| Direct Gaussian KS | 1.62278 | .88072 | 1,947 | 524 | 0 |

More samples were used under pooling for 6,106 pair comparisons, but almost none of the gain between direct/pooled ranks comes from actual previous signed offsets. The near-tie residual intersection width improvement was only 2.34%; direct KS 7.18%. A new sign between non-incumbent arms is not terminal progress; a switch required a lower bound strictly beating the stock incumbent on a pair not already decided by stock. No candidate switched (hence no observed harmful switches only vacuously). Zero observed joint certificate failures or empty intersections across 72 paired cells per family; these correlated contrasts are not independent coverage trials. Raw flags record whether a stock or candidate bound missed any true contrast. No data estimate conference acceptance.

The predeclared development gate requires ≥10% width shrinkage in a predeclared positive-cap correlated/attack cell, one nontrivial newly certified recommendation, and no validity errors. There was no terminal switch in any family; this gate **does not pass**. Observed differences identify loose prehistory and ineffective pair targets as development limits, not global impossibility.

## Mechanism and audit
4/4 unit tests; two seed-disjoint smoke trajectories and all 72 main cases recorded. Deterministic positive control on the same 136 observations, public C=2 and transferred nonzero offsets known within ±.01 in the fixture: direct rank gives [−2.12132,2.12132], geometry pooling [−.27307,.72907], prior-residual pooling [.30,.50] for a true .40 difference. This demonstrates conditional existence with informative side information, not that actual PCCE history learns comparable offsets. Infinite values are handled by outward rounding on undefined extended-real differences; the finite pilot did not exercise that branch, which is tested separately. No old benchmarks rerun. Two CPU workers with single-thread BLAS, main wall 9.010 s, no accelerator.

Next: stage learned offsets only from stronger independent earlier measurements or the separately audited predictable cross-epoch confidence work. Rebuild around useful top-challenger signs and include the simple KS intersection, rather than choosing a smaller average width across all pairs. Evaluating both later means using new seeds and same information/horizon; don't claim terminal gain from the existing no-switch experiment.

~~~
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHONPATH=src python -B -m unittest discover -s tests/crkpe -p test_pcce_residual_rank.py
python -B experiments/crkpe/run_pcce_residual_rank.py /tmp/fresh-residual-rank --workers 2
~~~
[Manifest](../results/CRKPE/RESID_RANK_PILOT/manifest.json) · [Raw paired evidence](../results/CRKPE/RESID_RANK_PILOT/raw.jsonl) · [Summary](../results/CRKPE/RESID_RANK_PILOT/summary.json).
