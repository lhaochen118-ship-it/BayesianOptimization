# PCCE-ICO cross-epoch immutable-witness evidence

Controlled mechanism, 64 shared independent seed clusters (97100 to 97163),
two Gaussian contrast features, fixed T=1024; eight equal or eight dyadic
blocks. Contrast Δ in {0,.075,.18,.30}; σ=.25, B=1; public C in {0,8,32}.
Duplicate no-edit attack labels at C=0 omitted. Compare at terminal time:
precision-weighted cumulative (primary), equal-block cumulative (ablation),
last-block-only at single pre-fixed Gaussian endpoint (stronger comparator),
last-block-only with Bonferroni anytime envelope. Report false certifications
under tie; empirical coverage also for positive Δ. No historical outcomes,
transfer data or blind holdout are used. A two-arm fixture, not PCCE-R full
trajectory evidence. Mechanism endpoints: positive certification rate and
paired improvement/deterioration at identical samples. Freeze polarity, α,
ρ, T, count allocation rule and attacks prior to outcomes. Block counts can
react to previous dirty mean; using that mean to smart-choose old weights is
forbidden. The noise budget is .04, and clipping tape failure budget .01.
All trajectories share the same latent tape by seed across paired methods
and across scenario panels, so the 64 seeds, not the 3,584 rows, are distinct
noise clusters. No threshold changes or launch of Kaggle.

## Proof and implementation scope

Fix a contrast h before streaming, true parameter θ with ||θ||≤B, and
total public horizon T. Every block has fixed schedule Φ_b, old weight vector
w_b and nonnegative target mass m_b, determined before its clean responses,
possibly after all previous dirty responses. Conditional independent Gaussian
noise (or conditionally σ-sub-Gaussian per fixed slot) gives martingale
domination for exp(λ M_b−λ²V_b/2), where M_b is the weighted sum of latent
clean noise over all old slots and V_b=σ²Σ||w_b||². This holds at block
boundaries and requires no independence from replacement choices after clean
noise. Do not delete or refit weights because an old response looks corrupted.
Mix λ~N(0,1/ρ) to get sqrt(ρ/(ρ+V_b)) exp(M_b²/[2(ρ+V_b)]).
Ville yields |M_b|≤sqrt((V_b+ρ) log((V_b+ρ)/(ρδ²))) at every
closed block, except probability δ. V=0 implies M=0 almost surely. The
two-sided boundary is slightly conservative for a single fixed-direction
purpose but valid for the stated proof. Opposite h or many contenders need
explicit multiplicity or a separate split sample; do not use after the fact
at this nominal δ.

Let z be observed clipped tape, M=Σm_b>0. On simultaneous clean clipping
event and mixture event, the signed contrast lower bound is

    [Σ w_bᵀ z_b − B ||M h−Σ Φ_bᵀ w_b|| − uδ(V)
     − top_C(L|w| + w⊙z)] / M .

For any edited slot, w_t(z_t−clean_t)≤w_t z_t+L|w_t|. The count cap is global;
it is valid to maintain the largest C realized nonnegative debit terms
through every completed block, including warmup. Ties in debit do not matter.
A small fast heap tracks the budget. Bias can cancel across blocks: aggregating
the feature residual before taking its norm is essential. A one-sided
single-block Gaussian tail may replace uδ only on a predeclared endpoint,
not on whichever old block appeared most promising or on arbitrary pooled
predictable variance. Last-block anytime comparator allocates δ/8 per epoch.
Each candidate processes the exact same observation replay; this affects
certification only, not the sampling policy. The module's boundary tolerances
are not a numerical proof of floating-point rounding safety.

Controlled precision rule: in each of two arms with n_+ and n_- baseline
reads, weight the contrast of the two sample means by
m_b=(1/n_+ + 1/n_-)^{-1}; equal-block variant uses m_b=1. Both reproduce the
true h times m_b, so bias is zero except tiny rounding. Guard and unknown-cap
claims are outside this module. For terminal ICO integration, choose one
precommitted direction or register a simultaneous proof for every possible
baseline/challenger, preserve old untouched sample weights, and compare against
same-sample last-block and no-switch baselines. Reactivating eliminated arms
or resampling data to strengthen a past margin requires an explicit policy.

## Results, no BO regret claim

Both attack variants use in-range replacement at −.55: late QA corrupts eligible
positive-sign-arm pulls after block 4 and early VA edits the same arm on
nonnegative noise before block 5. Conditional means, full action sequence, tape,
charged edits, cap, and clipping threshold identical across methods in each
row. Across geometries/cap/attack cells, the noise seeds are shared and hence
the confidence interval resamples seed clusters. Clean runs retain the public
cap. Periodic CPU replay only, single-thread BLAS per process.

- 3,584 rows / 56 profiles / 64 independent seed clusters. At final horizon,
  precision pooled **1,136 positive certificates** vs **591** fixed terminal
  last-block, **516** anytime last-block, and **697** equal-block pooled.
  Here “certifiable” means LCB>0 for a fixed predeclared contrast. Primary
  paired outcome **554 / 3,021 / 9** better / tied / worse than fixed last;
  +15.21 pp in certificate frequency, descriptive seed-cluster bootstrap
  interval [14.45,15.93] pp. This includes null cases among the intended cells.
- Strata (precision / fixed last): clean **632/1,536 vs 427/1,536**;
  early VA **249/1,024 vs 82/1,024**; late QA **255/1,024 vs 82/1,024**.
  At C=8, pooled **760/1,536 vs 246/1,536**, including 504 vs 164 across
  1,024 actively corrupted small-cap cases. At C=32 all four rules certify
  **0/1,536**: the clip/overwrite debit makes the certificate too wide in
  this gap and horizon range even on clean runs. Do not claim robust power at
  large C. Across the dyadic layout the comparison was less favorable but
  still positive (precision pooled 564 vs single last 435) than equal windows
  (572 vs 156).
- At Δ=0, precision had 0 false positive endpoints in 896 cases; fixed last
  had 5 and anytime last had 1. Precision has 0 observed over-bounds through
  any block; equal-block pooling had 3 through some block, 0 final, versus
  19 for anytime last (4 final). These are observed counts, not proof of zero
  failure or calibrated comparative coverage: the time-uniform mixture and
  single-block tail are different, both test nominal error. In clean positives
  fixed last occasionally gets a certificate not earned by the mixture.
- An initial scale diagnostic used the same rho for precision mass and unit
  equal-block mass. The equal-block diagnostic was vacuous (0 certs), a
  bandwidth-scale mismatch, though its validity held. We replayed the same
  rows with layout-fixed equal-block rho=σ²Σ_b(4/n_b)/3 to compare meaningful
  powers. Primary rho and all non-equal-method outcomes were verified
  identical in every row. Initial diagnostic retained in the receipt, not
  counted as a second experiment. No α, outcome or grid changed.
- Five unit tests and explicit edit-mask enumeration passed, including
  cancellation of directional feature bias, immutability, one global debit,
  zero evidence and both overwrite signs. This is a positive mechanism for
  predictable pooling, not a BO or transfer PASS. Time-uniform Gaussian
  mixtures and exact signed count penalties are ingredients, not independent
  priority claims. Next apply to actual PCCE-ICO candidate trajectories with
  either a predeclared pair or controlled multiplicity; register enough fresh
  basis diversity to let old observations constrain the terminal contrast.

Reproduce from root: set PYTHONPATH=src, OMP_NUM_THREADS=1,
OPENBLAS_NUM_THREADS=1 and MKL_NUM_THREADS=1. Run
python -B -m unittest discover -s tests/crkpe -p test_cross_epoch_witness.py;
then python -B experiments/crkpe/pcce_cross_epoch_dev.py --out /tmp/fresh_cross.jsonl
and python -B experiments/crkpe/pcce_cross_epoch_summary.py /tmp/fresh_cross.jsonl.

Raw replay rows are available in deterministic gzip form as
`results/CRKPE/PCCE_ICO_CROSS/rows.jsonl.gz`. Decompress to an unused path
before running the summary script. The decompressed SHA256 is
`a8dcd11b2940916f3d7d507c89e9ebd9a6985c2eebc9e63dfb4ee3e64d81132c`.
