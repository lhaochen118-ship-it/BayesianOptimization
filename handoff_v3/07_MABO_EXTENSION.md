# 07 — Optional Stage-2 Extension: MABO Budget Adaptation

## Current evidence

`results/M3C/test_report.md`:
- 30 fresh paired seeds; d=2, T=100.
- Adaptive value-aware adversary.
- True C in {0,1,3} included in six-expert bank.
- Median adapt_both/oracle ratio 1.03.
- adapt_both beats fixed baseline in 5/6 cells.
- Expert weights tracked C better than smoothness.

Limitations: true C included in bank; one horizon/dimension; one learning rate and clipping level; no regret theorem; true-parameter oracle is not always best single expert in hindsight.

## Research question

After FRPE-RCGP known-cap theorem passes, can we aggregate a dyadic bank:
\[
C_\ell=2^\ell,\quad \ell=0,\ldots,\lceil\log_2T\rceil
\]
and approach the best cap expert without the old MS-FRCGP clean penalty?

## What must change

Old MS-FRCGP failed because confidence width inherited \(\Psi(C)\), making layer cost grow roughly as \(C^{3/2}\) and causing a \(\widetilde O(T^{3/4})\) clean penalty.

FRPE-RCGP may have linear C dependence through replication-dilution confidence. This could make a multi-cap wrapper more tractable, but it is only a hypothesis.

## Candidate approach
- Maintain one FRPE expert per public cap C_l.
- Each expert sees the same observed query/reward history, never hidden clean values.
- Use nested active sets and a carefully derived master schedule.
- Compare best cap under shared history separately from standalone hindsight-best expert.
- Do not default to DPD predictive scores; previous B branch showed persistent indirect drift after corruption.

## Theorem target
Derive:
\[
R_T^{\rm multi}\le
\min_{\ell:C_\ell\ge C}R_T^{(\ell)}
+\operatorname{AdaptCost}(T,\ell).
\]
Exact adaptation cost must be derived; logarithmic overhead is a target, not an assumption.

Proof must handle partial feedback, different expert recommendations, shared-history vs standalone comparator, corruption of master feedback, and validity of base confidence under master-selected queries.

## Tests
- M3C misspecified cap bank (true C between powers of two).
- T=300 and T=1000.
- d=2 then d=3.
- Sparse learning-rate grid {0.1,0.5,2}.
- Compare best fixed cap, hindsight best and oracle cap separately.
- Include adversary targeting selected expert/action.
- Report clean adaptation cost.

## Stop rule
If master needs clean reward, hidden C, true corruption masks or an operationally meaningless comparator, stop. Do not merge into main FRPE theorem until proof closes.
