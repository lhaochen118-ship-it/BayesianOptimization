# Upstream RCGP cross-check

Our exact finite-arm FC-RCGP posterior (src/bo_research/core/finite_gp.py) vs upstream RobustConjugateGP
(EZZERG/RCGP@68bd978, unmodified), 5 seeds, K=32, n=40, 4 gross outliers per seed, fixed hyperparameters.
Upstream adds a 1e-6 jitter to the predictive covariance, subtracted before comparing.

Result (upstream_rcgp_crosscheck.json): max |mean diff| = 3.8e-9, max |var diff| = 3.0e-14 over all seeds.

Command: RCGP_ROOT=<checkout> <rcgp-venv>/bin/python experiments/checks/upstream_rcgp_crosscheck.py
