# Operating Rules (addendum to handoff/docs/00_AGENT_MISSION.md)

These rules were added by the project owner and take precedence over the handoff on the points they cover.

## 1. Logging / reporting to the owner
Keep console and chat output minimal. Report to the owner only when:
- Reporting run progress (milestones, wave/gate completion).
- A research result is available (positive or negative).
- Help is needed: more Kaggle accounts, environment setup, accepting competition/dataset rules,
  no GPU available, CPU session stuck too long, phone verification, quota exhausted, etc.

Detailed logs go to files under `results/` and `reports/`, never to the chat.

## 2. Kaggle queue rule
If a Kaggle session waits in the queue (not yet running) for more than 10 minutes,
cancel that session and push it again.

## 3. Branch
Work is developed on `claude/dazzling-hawking-e8usvk` (session branch) instead of the
`research/bo-theory-experiments-v1` branch suggested in the handoff README. The default
branch is not modified.

## 4. Spec corrections noted on first read
- F4 pseudocode updates the trust region with `clean_objective_improves(x_next)`; this uses
  hidden clean values and violates rule 6 of the mission. The deployable F4 policy must use
  only observed (robust-model) information; the clean-value rule may exist only as an ORACLE variant.

## 5. Rules added 2026-12-15 (FRPE-RCGP spec v3 run)
These rules apply to this run and to all later runs.
- **Minimal screen output.** Do not print run content to the chat or console. Show only a progress percentage while
  work runs.
- **When to report.** Report once most of the work is done:
  - how many test cases came out positive, negative or inconclusive;
  - the key results.
- **New directions** that come up during the work are written to the repository (`reports/FRPE_NEXT_DIRECTIONS.md`),
  so that the next run can execute them all at once.
- **Do not stop to ask the owner for opinions.** Make the decision, record it, and continue.
- **No warnings about Kaggle or HuggingFace tokens.** The owner has accepted the risk. Still never commit or print a
  token value.
- **Ask the owner only** when:
  - there is an environment problem that cannot be solved here; or
  - more Kaggle accounts would speed the run up.
- **Earlier optimisation rules still apply:**
  - exact float64 with Cholesky;
  - paired seeds;
  - parallel CPU;
  - Kaggle for long jobs, with re-push after 10 minutes queued;
  - no fabrication;
  - negative results kept;
  - ORACLE variants labelled;
  - upstream RCGP never modified;
  - every deviation disclosed.
- **Single-thread BLAS in multiprocessing.** Always run with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
  MKL_NUM_THREADS=1` whenever a Pool of workers is used. Oversubscription (load ≈ 13 on 4 cores) slowed the
  first FRPE screen several times over.
- **Commit partial results during long runs.** When a test finishes, commit and push its results before the next
  long block, so nothing is lost if the container is reclaimed.
- **Re-confirmed by the owner on 2026-12-16** (same wording as above):
  - minimal screen output, progress % only;
  - report positive / negative counts when most of the work is done;
  - write new directions to the repo;
  - no stopping to ask, and no Kaggle or HuggingFace token warnings;
  - ask only about environment problems or more Kaggle accounts.

  Clarification: **do not end a batch with a question such as "run the next directions?"**. Start the next ready
  batch from `reports/FRPE_NEXT_DIRECTIONS.md` directly, and report when most of it is done.
