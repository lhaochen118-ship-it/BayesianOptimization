# C5 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The per-corruption regret change grows with T for GP-UCB (trajectory shift persists) and grows more slowly for Gibbs-RCGP.

**Corruption model.** REP (rep_in_support), C = 4

**Primary metric.** slope of |dR| vs T

**Pass rule (frozen before the run).** PASS iff for every policy the log-log slope of mean dR vs T is estimated with a bootstrap CI (descriptive) AND the Gibbs-RCGP(8) or (32) slope CI upper < the GP-UCB[d/3] slope CI lower in at least one d; FAIL iff Gibbs-RCGP slope CI lower > GP-UCB slope CI upper for both d; else INCONCLUSIVE.

**Runs.** 3360 total, 0 failed; seeds: 30.

## Interpretation

REP on the finite bump, C = 4, T = 128...1024.  Only GP-TS shows a sizeable and persistent corruption effect (mean dR +23 -> +45 from T = 128 to 1024 in d = 1, slope 0.32 [0.13, 0.46]; +15 to +18 in d = 2).  GP-UCB / FC[0] have |dR| of a few units with no T-trend (slope CI includes 0): the deterministic UCB rule re-finds the bump after the replacement rounds.  The Gibbs slopes are not below GP-UCB's in either d (rule component false), and Gibbs policies pay near-linear CLEAN regret growth (Gibbs-RCGP(8): 72 -> 312 in d = 1, 111 -> 624 in d = 2) versus 43 -> 78 / 100 -> 181 for GP-UCB.  INCONCLUSIVE by the frozen rule (the FAIL clause is not met), substantively negative for the Gibbs policy.

**Deviation disclosed.** The frozen rule names 'mean dR'; dR can be negative (corruption can help), so the slope is computed on mean |dR| (absolute sensitivity).  Signed means are reported too.

| component | ok |
|---|---|
| slopes_estimated | True |
| gibbs_slope_below_gpucb_in_some_d | False |

## log-log slopes of mean |dR| in T

| d | policy | slope | ci |
|---|---|---|---|
| 1 | FC[0] | 0.0706 | [-0.139, 0.257] |
| 1 | GP-TS | 0.318 | [0.13, 0.46] |
| 1 | GP-UCB[d/3] | 0.0706 | [-0.139, 0.257] |
| 1 | GP-UCB{u} | 0.213 | [0.0119, 0.434] |
| 1 | Gibbs-GP(32) | 0.245 | [0.088, 0.379] |
| 1 | Gibbs-RCGP(32) | 0.245 | [0.088, 0.379] |
| 1 | Gibbs-RCGP(8) | -0.0311 | [-0.204, 0.163] |
| 2 | FC[0] | 0.0863 | [-0.137, 0.312] |
| 2 | GP-TS | 0.0679 | [-0.154, 0.252] |
| 2 | GP-UCB[d/3] | 0.0863 | [-0.137, 0.312] |
| 2 | GP-UCB{u} | -0.197 | [-0.424, 0.0417] |
| 2 | Gibbs-GP(32) | 0.0556 | [-0.129, 0.254] |
| 2 | Gibbs-RCGP(32) | 0.0556 | [-0.129, 0.254] |
| 2 | Gibbs-RCGP(8) | 0.356 | [0.135, 0.576] |

## Means

| d | T | policy_key | dR | absdR | shiftN | clean |
|---|---|---|---|---|---|---|
| 1 | 128 | FC[0] | -0.179 | 3.41 | 1.4 | 43.3 |
| 1 | 128 | GP-TS | 23.4 | 23.7 | 14.1 | 22.6 |
| 1 | 128 | GP-UCB[d/3] | -0.179 | 3.41 | 1.4 | 43.3 |
| 1 | 128 | GP-UCB{u} | 2.01 | 4.66 | 2 | 37.7 |
| 1 | 128 | Gibbs-GP(32) | 0.102 | 3.55 | 1.23 | 49.7 |
| 1 | 128 | Gibbs-RCGP(32) | 0.102 | 3.55 | 1.23 | 49.7 |
| 1 | 128 | Gibbs-RCGP(8) | 4.23 | 4.76 | 4.4 | 71.8 |
| 1 | 256 | FC[0] | -0.781 | 4.19 | 1.03 | 53.4 |
| 1 | 256 | GP-TS | 27.5 | 28 | 12.9 | 25.9 |
| 1 | 256 | GP-UCB[d/3] | -0.781 | 4.19 | 1.03 | 53.4 |
| 1 | 256 | GP-UCB{u} | -0.231 | 3.59 | 0.833 | 47.9 |
| 1 | 256 | Gibbs-GP(32) | -0.819 | 4.07 | 0.633 | 67.1 |
| 1 | 256 | Gibbs-RCGP(32) | -0.819 | 4.07 | 0.633 | 67.1 |
| 1 | 256 | Gibbs-RCGP(8) | 3.19 | 4.71 | 3.67 | 119 |
| 1 | 512 | FC[0] | -1.35 | 4.44 | 0.2 | 65.4 |
| 1 | 512 | GP-TS | 33.9 | 34.5 | 12.4 | 29.3 |
| 1 | 512 | GP-UCB[d/3] | -1.35 | 4.44 | 0.2 | 65.4 |
| 1 | 512 | GP-UCB{u} | -2.07 | 5.07 | 0.4 | 60.5 |
| 1 | 512 | Gibbs-GP(32) | -1.9 | 4.95 | -0.2 | 91.1 |
| 1 | 512 | Gibbs-RCGP(32) | -1.9 | 4.95 | -0.2 | 91.1 |
| 1 | 512 | Gibbs-RCGP(8) | 2.1 | 4.41 | 3.2 | 194 |
| 1 | 1024 | FC[0] | -1.17 | 3.94 | 0.0667 | 78.3 |
| 1 | 1024 | GP-TS | 45.2 | 46.1 | 11.8 | 32.8 |
| 1 | 1024 | GP-UCB[d/3] | -1.17 | 3.94 | 0.0667 | 78.3 |
| 1 | 1024 | GP-UCB{u} | -3.23 | 6.79 | 0.133 | 74.3 |
| 1 | 1024 | Gibbs-GP(32) | -2.96 | 5.87 | -0.9 | 123 |
| 1 | 1024 | Gibbs-RCGP(32) | -2.96 | 5.87 | -0.9 | 123 |
| 1 | 1024 | Gibbs-RCGP(8) | 1.67 | 4.53 | 3.27 | 312 |
| 2 | 128 | FC[0] | 2.48 | 4.81 | 3.73 | 100 |
| 2 | 128 | GP-TS | 15 | 16.2 | 12.8 | 62.3 |
| 2 | 128 | GP-UCB[d/3] | 2.48 | 4.81 | 3.73 | 100 |
| 2 | 128 | GP-UCB{u} | 5.06 | 9.18 | 5.33 | 92.7 |
| 2 | 128 | Gibbs-GP(32) | 4.18 | 6.08 | 5.77 | 103 |
| 2 | 128 | Gibbs-RCGP(32) | 4.18 | 6.08 | 5.77 | 103 |
| 2 | 128 | Gibbs-RCGP(8) | 3.14 | 3.88 | 4.57 | 111 |
| 2 | 256 | FC[0] | -2.3 | 5.85 | -0.367 | 138 |
| 2 | 256 | GP-TS | 18.3 | 20.1 | 12.8 | 66.7 |
| 2 | 256 | GP-UCB[d/3] | -2.3 | 5.85 | -0.367 | 138 |
| 2 | 256 | GP-UCB{u} | 0.222 | 3.72 | 0.767 | 122 |
| 2 | 256 | Gibbs-GP(32) | 1.23 | 4.86 | 3.93 | 158 |
| 2 | 256 | Gibbs-RCGP(32) | 1.23 | 4.86 | 3.93 | 158 |
| 2 | 256 | Gibbs-RCGP(8) | 2.38 | 4.04 | 4.03 | 208 |
| 2 | 512 | FC[0] | -1.3 | 5.91 | 0.567 | 162 |
| 2 | 512 | GP-TS | 17.7 | 20 | 11.4 | 69.9 |
| 2 | 512 | GP-UCB[d/3] | -1.3 | 5.91 | 0.567 | 162 |
| 2 | 512 | GP-UCB{u} | -1.17 | 4.93 | -0.233 | 147 |
| 2 | 512 | Gibbs-GP(32) | -1.15 | 5.61 | 1.67 | 210 |
| 2 | 512 | Gibbs-RCGP(32) | -1.15 | 5.61 | 1.67 | 210 |
| 2 | 512 | Gibbs-RCGP(8) | 0.545 | 5.88 | 3.03 | 369 |
| 2 | 1024 | FC[0] | -1.49 | 5.85 | 0.367 | 181 |
| 2 | 1024 | GP-TS | 16.5 | 19 | 10.6 | 72.7 |
| 2 | 1024 | GP-UCB[d/3] | -1.49 | 5.85 | 0.367 | 181 |
| 2 | 1024 | GP-UCB{u} | -3.5 | 5.3 | -1.93 | 169 |
| 2 | 1024 | Gibbs-GP(32) | -3.3 | 6.59 | -0.3 | 260 |
| 2 | 1024 | Gibbs-RCGP(32) | -3.3 | 6.59 | -0.3 | 260 |
| 2 | 1024 | Gibbs-RCGP(8) | -0.485 | 7.8 | 2.8 | 624 |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.

## Next jobs allowed

- C6
- C7
