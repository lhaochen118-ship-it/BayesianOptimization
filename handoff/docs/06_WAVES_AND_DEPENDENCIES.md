# 06 — Execution Waves, Dependencies and Gates

## Overview

There are 15 core test groups:
- JARBO: J0–J6 (7).
- MABO: M1–M4 (4).
- FRG-BO: F1–F4 (4).

The staged execution plan contains 17 scheduled jobs because some tests have separate pilot and confirmation jobs.

## Wave 0 — Independent foundation checks

| Job | Test | Resource | Purpose |
|---|---|---|---|
| W0-A | J0 | CPU | Reproduce official RCGP |
| W0-B | J1 | CPU | Verify influence identity |
| W0-C | M1 | CPU | Bump/Fano construction diagnostics |
| W0-D | F1 | CPU | Fisher metric verification |
| W0-E | F2 | CPU | FITR audit/reproduction |

These can run concurrently if CPU and memory allow.

### Wave 0 gates
- J0 failure: repair baseline/environment before JARBO performance work.
- J1 failure: stop influence-based derivation and inspect algebra/assumptions.
- M1 failure: repair smoothness/packing construction before M2.
- F1 failure: stop FRG metric implementation.
- F2 reveals no distinct research question: mark FRG as reproduction-only or stop.

## Wave 1 — Core hypothesis tests

| Job | Test | Dependency |
|---|---|---|
| W1-A | J2 | J1 |
| W1-B | J3 | J0, J1 |
| W1-C | M2 | M1 |
| W1-D | M3 | M1 |
| W1-E | F3 | F1, F2 |

### Wave 1 gates
- JARBO: does influence explain posterior distortion, and can observed data estimate it without systematic underestimation?
- MABO: does corruption reduce information in the bump construction, and is there an oracle adaptation gap?
- FRG: does corruption distort Fisher geometry, and does robust modeling preserve it?

Do not launch expensive jobs if the hypothesis fails.

## Wave 2 — Algorithm construction and pilot screening

| Job | Test | Dependency |
|---|---|---|
| W2-A | J4 | J3 |
| W2-B | J5 pilot | J0, J1, J3 |
| W2-C | M4 | M1, M2 |
| W2-D | F4 pilot | F2, F3 |

### Wave 2 gates
- J4: acceptable empirical coverage and interval sharpness.
- J5: meaningful regret improvement over strong robust baselines.
- M4: empirical scaling consistent with independently derived bounds.
- F4: advantage beyond FITR reproduction.

## Wave 3 — Confirmation and ablation

| Job | Test | Dependency |
|---|---|---|
| W3-A | J6 | J4, J5 |
| W3-B | M3 confirmation | M4 |
| W3-C | F4 confirmation | F4 pilot |

Use 30 seeds for confirmation. Only successful candidates receive larger benchmark allocations.

## Dependency diagram

```mermaid
flowchart TD
  J0[J0: RCGP reproduction] --> J3[J3: Observable influence]
  J1[J1: Exact influence identity] --> J2[J2: Geometry vs count]
  J1 --> J3
  J2 --> J4[J4: Certificate coverage]
  J3 --> J4
  J3 --> J5[J5: JARBO pilot]
  J0 --> J5
  J4 --> J6[J6: Ablation and confirmation]
  J5 --> J6

  M1[M1: Bump/Fano construction] --> M2[M2: Corruption lower-bound diagnostic]
  M1 --> M3[M3: Oracle adaptation gap]
  M2 --> M4[M4: Minimax scaling]
  M4 --> M3C[M3: Confirmation]

  F1[F1: Fisher metric verification] --> F3[F3: Geometry under corruption]
  F2[F2: FITR reproduction] --> F3
  F3 --> F4[F4: Robust Fisher BO pilot]
  F4 --> F4C[F4: Confirmation]
```

## Parallelism rules

- Jobs within a wave may run concurrently only when dependencies are satisfied.
- Avoid launching multiple memory-heavy GP jobs on the same device.
- Record CPU thread counts and GPU assignment.
- Use separate output directories per job and seed.
- A failed gate blocks only its descendants, not independent branches.
