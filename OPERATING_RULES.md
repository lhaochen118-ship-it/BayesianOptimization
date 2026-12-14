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
