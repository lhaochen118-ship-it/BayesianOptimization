# FRPE/F12 - lock-out stress test

**Status: PASS** (EXPLORATORY)

FC[0] is locked out (regret/T ~ 0.5) by n in-plateau replacements of the optimal arm, while FRPE-Med[KNOWN-CAP] escapes (regret/T < 0.05 at T = 5e4).

Mean regret / T (10 seeds), K = 2, f = (1, 0.5), sigma = 0.25:

| policy                          |   (0, 1000) |   (0, 10000) |   (0, 50000) |   (3, 1000) |   (3, 10000) |   (3, 50000) |   (8, 1000) |   (8, 10000) |   (8, 50000) |
|:--------------------------------|------------:|-------------:|-------------:|------------:|-------------:|-------------:|------------:|-------------:|-------------:|
| FC[0]                           |      0.0033 |       0.0005 |       0.0001 |      0.4995 |       0.5    |       0.5    |      0.4995 |       0.5    |       0.5    |
| FRPE-Med[C,KNOWN-CAP]           |      0.0182 |       0.0027 |       0.0004 |      0.1642 |       0.0199 |       0.005  |      0.2375 |       0.0409 |       0.0082 |
| FRPE[C,KNOWN-CAP]               |      0.0384 |       0.0045 |       0.001  |      0.124  |       0.0175 |       0.0048 |      0.124  |       0.0456 |       0.0091 |
| GP-UCB                          |      0.004  |       0.0005 |       0.0001 |      0.4995 |       0.5    |       0.5    |      0.4995 |       0.5    |       0.5    |
| HYB[FC0+Med,rho=0.1]            |      0.0134 |       0.0016 |       0.0005 |      0.4995 |       0.0265 |       0.0063 |      0.4995 |       0.0533 |       0.0141 |
| HYB[FC0+Med,rho=0.25,rc=1,ra=5] |      0.0126 |       0.0023 |       0.0004 |      0.0714 |       0.0118 |       0.0035 |      0.4694 |       0.0609 |       0.0117 |
| HYB[FC0+Med,rho=0.25,rc=5]      |      0.0122 |       0.002  |       0.0004 |      0.0866 |       0.0176 |       0.0051 |      0.1536 |       0.032  |       0.0104 |
| HYB[FC0+Med,rho=0.25]           |      0.0122 |       0.002  |       0.0004 |      0.0962 |       0.0229 |       0.0053 |      0.1536 |       0.0501 |       0.0101 |

## Completeness-pass note (derived from raw_results.csv, no re-run)

- `config.json` and `aggregate_results.json` were added afterwards with `python experiments/frpe_lockout.py --meta-only`.
  The values come only from `raw_results.csv`; the script now writes both files on every full run.
- Corruptions actually spent (`corruptions_used`): FC[0] and GP-UCB use **1 of n** in every seed (n = 3 and n = 8).
  One in-plateau replacement is enough to lock them out, because they never pull the best arm again.
  FRPE, FRPE-Med and the ρ = 0.25 hybrids receive all n.
  HYB ρ = 0.1 uses 1 of n at T = 1e3 (the cell where it is still locked out, regret/T 0.4995) and all n at T ≥ 1e4.
