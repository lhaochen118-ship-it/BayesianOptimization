# 09 — Repository, Baseline and Prior-Art Notes

## 1. Target repository

User-provided repository:

https://github.com/lhaochen118-ship-it/BayesianOptimization

The prior inspection in this conversation reported that the accessible default branch had an empty README and no accessible implementation. Treat this as an initial inspection note, not a permanent fact. The Agent must re-inspect the live repository before acting.

Required first checks:
```bash
git status --short --branch
git remote -v
git log -5 --oneline --decorate
find . -maxdepth 3 -type f | sort | head -300
```

Do not overwrite existing content. If repository contents differ from this note, preserve them and adapt the project layout.

## 2. RCGP baseline

Repository:
https://github.com/EZZERG/RCGP

Pinned commit:
`68bd978dfe4de28aed02184efc64ea343cfa9afc`

The prior inspection found:
- `rcgp/models/robust_gp.py`
- `rcgp/models/a2rcgp.py`
- `bo_framework/base/acquisition.py`
- `experiments/synthetic/forrester_adversarial.py`
- `experiments/synthetic/forrester_manual_L.py`
- Python requirement `>=3.12,<3.13`
- Dependencies include PyTorch, BoTorch and GPyTorch.
- README documents `uv sync`, `uv run pytest tests -q`, and example experiment scripts.

Verify these details at the pinned commit before relying on them. Do not modify upstream files.

## 3. Prior-art verification checklist

The previous research discussion referenced:
- RCGP-UCB, ICML 2026.
- FITR, Fisher Information Geometry / trust-region BO, NeurIPS 2026.
- Length-scale adaptation and multi-surrogate BO.
- Robust GP regression under adversarial contamination.
- Effective-dimension methods for high-dimensional BO.
- Sparse RKHS/manifold approaches.

These are search leads, not a complete literature review. Before making a novelty claim, retrieve and read:
1. Full paper.
2. Supplementary material.
3. Official code, if available.
4. Relevant cited papers.
5. Papers that cite the work, up to the research cutoff.

Record title, authors, venue/status, date, URL, exact theorem/algorithm overlap and remaining difference.

## 4. Candidate references to verify

- RCGP implementation: https://github.com/EZZERG/RCGP
- RCGP paper landing page previously cited: https://proceedings.mlr.press/v306/ezzerg26a.html
- FITR candidate paper previously cited: https://arxiv.org/abs/2609.31107
- Target research repository: https://github.com/lhaochen118-ship-it/BayesianOptimization

The Agent must verify each URL resolves to the intended paper and metadata is correct. Do not cite a URL merely because it appears in this handoff.

## 5. Novelty rules

- JARBO novelty cannot be “use Mahalanobis influence” alone; establish the observable certificate and a distinct theorem/algorithm.
- MABO novelty cannot be “apply Fano to BO” alone; establish an adaptive BO-specific lower bound and characterize adaptation cost.
- FRG-BO novelty cannot be “use Fisher metric for trust region” alone; distinguish the work from FITR and related information-geometric BO.

A negative novelty assessment is a valid research result.
