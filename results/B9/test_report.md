# B9 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Per-step cost grows linearly in M.

**Corruption model.** FREQ

**Primary metric.** ms/step

**Pass rule (frozen before the run).** PASS iff no failure and ms/step ratio M=8 vs M=2 <= 4.5 for HP-type methods

**Runs.** 270 total, 0 failed; seeds: 10.

| policy | M | T | ms_per_step |
|---|---|---|---|
| HP-GP-TS[log,eta=1] | 2 | 128 | 0.298 |
| HP-GP-TS[log,eta=1] | 2 | 256 | 0.357 |
| HP-GP-TS[log,eta=1] | 2 | 512 | 0.317 |
| HP-GP-TS[log,eta=1] | 4 | 128 | 0.359 |
| HP-GP-TS[log,eta=1] | 4 | 256 | 0.393 |
| HP-GP-TS[log,eta=1] | 4 | 512 | 0.461 |
| HP-GP-TS[log,eta=1] | 8 | 128 | 0.477 |
| HP-GP-TS[log,eta=1] | 8 | 256 | 0.466 |
| HP-GP-TS[log,eta=1] | 8 | 512 | 0.447 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 2 | 128 | 0.352 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 2 | 256 | 0.408 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 2 | 512 | 0.382 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 4 | 128 | 0.52 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 4 | 256 | 0.677 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 4 | 512 | 0.664 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 8 | 128 | 0.765 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 8 | 256 | 0.716 |
| HP-RCGP-TS[DPD(a=0.1),eta=1] | 8 | 512 | 0.633 |
| PE-GP-TS | 2 | 128 | 0.249 |
| PE-GP-TS | 2 | 256 | 0.282 |
| PE-GP-TS | 2 | 512 | 0.271 |
| PE-GP-TS | 4 | 128 | 0.454 |
| PE-GP-TS | 4 | 256 | 0.492 |
| PE-GP-TS | 4 | 512 | 0.535 |
| PE-GP-TS | 8 | 128 | 0.814 |
| PE-GP-TS | 8 | 256 | 0.782 |
| PE-GP-TS | 8 | 512 | 0.64 |

M8/M2 ratios: {"HP-GP-TS[log,eta=1]|T=128": 1.6004799112602244, "HP-GP-TS[log,eta=1]|T=256": 1.3056494260183293, "HP-GP-TS[log,eta=1]|T=512": 1.4095933185416842, "HP-RCGP-TS[DPD(a=0.1),eta=1]|T=128": 2.171415727506826, "HP-RCGP-TS[DPD(a=0.1),eta=1]|T=256": 1.7548313440533119, "HP-RCGP-TS[DPD(a=0.1),eta=1]|T=512": 1.6569028887720771}

## Limitations

- Container CPU, single process per run.

## Next jobs allowed

- -
