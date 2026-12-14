"""C1 (single-observation sensitivity) and C2 (magnitude scaling) on finite arms, CLEAN/FREQ.
History H: RCGP-UCB[T_c=0] (FC fixed centre, theory plateau) run cleanly for t0 = 40 rounds on f ~ GP(0, RBF).
H' differs from H ONLY in observation s (y_s -> y_s - A).  Exact acquisitions under H and H' via leave-one-out
(trajectory_stability/rcgp_influence.py), for the RCGP surrogate and for a vanilla GP surrogate on the SAME data.
Then the clean continuation (same later queries/observations in H and H') for dt in {0,5,10,20,40} more rounds.
Usage: python experiments/c12_single_observation.py [nproc]"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from a_common import SIGMA, problem, theory, to_csv  # noqa
from bo_research.core.finite_gp import ArmPosterior, pimq_terms  # noqa
from bo_research.corruption.freq_env import stream, TAG_NOISE, TAG_ADVERSARY  # noqa
from bo_research.trajectory_stability.rcgp_influence import (acquisition_given, leave_one_out,  # noqa
                                                             magnitude_free_bound)
from bo_research.trajectory_stability.softmax_sensitivity import gibbs, tv  # noqa

T0, DTS, ETAS = 40, [0, 5, 10, 20, 40], [0.1, 0.5, 1.0, 4.0]
SEEDS = {"smoke": list(range(5)), "screening": list(range(100, 130))}
LABEL = "EXPLORATORY (C Wave-0 INCONCLUSIVE; run at owner's request). eta=4 is an added sparse point beyond the spec grid."


def one(args):
    stage, seed, K, A_s = args
    X, Km, f = problem(seed, 1, K)
    T = T0 + max(DTS) + 1
    th = theory(K, 1.0, T)
    s2 = SIGMA**2
    eps = stream(seed, TAG_NOISE).normal(0, SIGMA, T + 1)
    s = int(stream(seed, TAG_ADVERSARY).integers(0, T0))
    rob, gp = ArmPosterior(Km), ArmPosterior(Km)
    arms, ys = [], []
    rows = []
    for t in range(1, T0 + max(DTS) + 1):
        acq = rob.mu + np.sqrt(th.beta_prime(t)) * rob.sd()
        i = int(np.argmax(acq))
        y = float(f[i] + eps[t])
        yt, v, _, _ = pimq_terms(y, 0.0, th.L_fc, th.c, s2)
        rob.add(i, float(yt), float(v)); gp.add(i, y, s2)
        arms.append(i); ys.append(y)
        dt = t - T0
        if t >= T0 and dt in DTS:
            sb = float(np.sqrt(th.beta_prime(t + 1)))
            a_s, y_s = arms[s], ys[s]
            ytc, vc, _, _ = pimq_terms(y_s, 0.0, th.L_fc, th.c, s2)
            rmin = leave_one_out(rob, a_s, float(ytc), float(vc))
            gmin = leave_one_out(gp, a_s, y_s, s2)
            yc = y_s - A_s * SIGMA
            for sur, pm, kw in (("RCGP", rmin, dict(center=0.0, L=th.L_fc, c=th.c)), ("GP", gmin, {})):
                acqs = acquisition_given(pm, a_s, [y_s, yc], sb, s2, **kw)
                da = np.abs(acqs[1] - acqs[0]).max()
                lam, rp = magnitude_free_bound(pm, a_s, sb, s2, 0.0, th.L_fc, th.c) if sur == "RCGP" else (np.inf, np.inf)
                for eta in ETAS:
                    p, q = gibbs(acqs[0], eta), gibbs(acqs[1], eta)
                    tvv = float(tv(p, q))
                    rows.append({"stage": stage, "seed": seed, "K": K, "A_over_sigma": A_s, "surrogate": sur,
                                 "t": t + 1, "dt": dt, "s": s + 1, "eta": eta, "dA_inf": float(da),
                                 "Lambda_bound": float(lam), "rho_psi": float(rp), "tv": tvv,
                                 "bound_spec": min(1.0, eta * da), "bound_sharp_osc": min(1.0, eta * float(np.ptp(acqs[1] - acqs[0])) / 4),
                                 "bound_magfree": min(1.0, eta * lam / 2) if np.isfinite(lam) else 1.0,
                                 "ok_spec": tvv <= min(1.0, eta * da) + 1e-12,
                                 "ok_magfree": (tvv <= min(1.0, eta * lam / 2) + 1e-12) if np.isfinite(lam) else None,
                                 "dA_le_Lambda": (da <= lam + 1e-9) if np.isfinite(lam) else None})
    return rows


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    from bo_research.experiment_runner.artifacts import TestDir
    jobs1 = [(st, sd, K, 100.0) for st, ss in SEEDS.items() for sd in ss for K in (32, 64, 128)]
    jobs2 = [(st, sd, 64, A) for st, ss in SEEDS.items() for sd in ss for A in (1.0, 10.0, 100.0, 1e4)]
    with Pool(nproc) as pool:
        r1 = [r for rr in pool.map(one, jobs1) for r in rr]
        r2 = [r for rr in pool.map(one, jobs2) for r in rr]
    for tid, rows, cfg in (("C1", r1, {"K": [32, 64, 128], "A_over_sigma": [100.0]}),
                           ("C2", r2, {"K": [64], "A_over_sigma": [1.0, 10.0, 100.0, 1e4]})):
        td = TestDir(tid)
        cfg.update({"test_id": tid, "label": LABEL, "t0": T0, "dts": DTS, "etas": ETAS, "sigma": SIGMA,
                    "objective": "f ~ GP(0, RBF ls=0.1) on 1-D grid", "history_policy": "RCGP-UCB[T_c=0] clean",
                    "model": "CLEAN history + one FREQ corruption", "seeds": SEEDS})
        td.write_config(cfg)
        to_csv(td.path("raw_results.csv"), rows)
        td.write_manifest(0, notes=[LABEL, "command: python experiments/c12_single_observation.py 4"])
        print(tid, len(rows))
