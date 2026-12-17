# Hard-count edited-type graph oracle: finite composite positive control

2026-12-17. Mechanism control, not BO or a real-data holdout. Each of two sources produces a fixed number of independent Bernoulli reads. A model is a member of one of two finite composite labels, with known catalog and possibly unknown common offset/nonmonotone nuisance. The runner enumerates grouped clean count types z=(i,j), their binomial-product probabilities and every dirty type v within L1 radius C. The radius is exact for binary reads: each unit of type movement can be realized by flipping one observation. Full-block attack awareness is granted in the optimization; private terminal randomization is fresh and not visible to the attacker.

## Oracle and comparators

Let x(v,k) be probability of certifying label k on dirty type v. Permit abstention by requiring x(v,0)+x(v,1)≤1. Introduce u(world,z) constrained below every x(v,true) in the C-ball and e(world,z) constrained above every x(v,false). Maximize minimum across worlds of Σ P_world(z)u(world,z), with each Σ P_world(z)e(world,z)≤δ. The resulting LP gives an optimal **randomized type-based rule** for this finite fixture; safe deterministic rules are a special case. A stronger order-sensitive oracle, a Gaussian continuum, or an online allocation theorem is not established. Each robust likelihood comparator inverts exact finite count probabilities calibrated to its null and accepts a model if at least one clean type in its shared-C neighborhood is compatible. Comparator 1 uses the opposing-label likelihood mixture; comparator 2 tests each opposing model with a Bonferroni bank. The better comparator is chosen retrospectively only to make the benchmark stricter, not deployed. A raw-type likelihood baseline is also present.

The runner checks probability normalization, re-evaluates all robust powers/errors from the chosen x and uses a sparse dual-feasible inequality to upper-bound the optimum independently of rounding claims. Tolerances are numerical (up to 1e-7), not arbitrary sample confidence bands. Worst-case errors come from full edited-type enumeration, not Monte Carlo.

## Results
120 finite cells (four geometries × five fixed count pairs × C=0,1,2 × δ=.05,.10). The oracle improved worst-world guaranteed correct certification in **117**, tied in **3**, lost in **0**, mean +7.384 pp vs the better matched likelihood comparator. This dominance is the expected direction for a feasible comparator inside the optimized space, not an out-of-sample win. Maximum gain 28.658 pp in XOR; gains also occur in simple binary fixture (+5.356 pp mean), so the comparison does not isolate a composite-only effect. Max solver dual/feasible gap 7.98e-8; calibrated risk not above declared δ within tolerance. The randomized solution uses fractional probabilities in 117/120. Naively rounding to a deterministic test violates the same risk cap in 38/120 (up to 1.7694× cap). Do not deploy this rounding. Deterministic MILP on a 16-cell smaller subset beat the better likelihood comparator in 12, tied in 4, and improved worst-world certification by 4.942 pp on average; randomized LP is 3.372 pp above deterministic on that subset. Maximum calibrated error .049996; the MIP bound independently agrees to 5.37e-10. Next, test leave-one-nuisance-out sensitivity or measure whether adding admissible randomized likelihood baselines closes the oracle gap. Do not expand to high-dimensional type graphs before that.

## Reproduce
From the repository root (write to a fresh output directory, not the recorded data):
    
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B experiments/crkpe/ico_type_graph.py --out /tmp/ico_type_graph.json

To rerun the deterministic subset: `python -B experiments/crkpe/ico_type_graph_deterministic.py --out /tmp/ico_type_graph_milp.json` with the same BLAS limits.

The companion JSON stores exact finite probability evaluations and signed primal/dual comparison. No holdout used.
