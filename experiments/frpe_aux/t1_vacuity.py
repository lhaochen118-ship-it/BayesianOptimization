"""T1 vacuity and T2 cap table (reports/FRPE_THEORY.md, T1 practical caveat and T2 table) -> results/FRPE/T1_vacuity_check.txt.
K = 32 rbf d = 1 arms as in the F-series; gamma_T from the greedy upper bound; Z_rep from the P-IMQ constants at T.
'vacuous' means (R0 + R_clean)/T > 2B = 3 (the trivial bound). Usage: python experiments/frpe_aux/t1_vacuity.py [Tmax]
T = 1e8 needs a 1e8-step greedy loop (over an hour on one core)."""
import importlib.util, sys
sys.path.insert(0, "src")
spec = importlib.util.spec_from_file_location("s", "experiments/frpe_finite_screen.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from bo_research.frpe.budget_cap import t1_terms, c_cap
from bo_research.frpe.algorithm import plateau
from bo_research.frpe.p_imq_constants import best_shape, compute_pimq_constants
Tmax = float(sys.argv[1]) if len(sys.argv) > 1 else 1e8
_, Km = m.arms_kernel(32, 1, "rbf")
lines = ["K=32 rbf d=1; vacuous means (R0+R_clean)/T > 2B = 3"]
for T in [512, 2048, 10**4, 10**5, 10**6, 10**7, 10**8]:
    if T > Tmax: break
    g = m.gamma_T(Km, T, ("t1", T)); L = plateau(1.5, 0.25, T, 0.1)
    Z = compute_pimq_constants(L, 1.5, best_shape(L, 1.5, 0.25), 0.25).Z_rep
    t = t1_terms(T, g, Z, 1.5, 1.5, 0.25)
    r = (t["R0"] + t["R_clean"]) / T
    lines.append(f"{T} gamma {g:.1f} clean R/T {r:.2f} {'vacuous' if r > 3 else 'non-vacuous'} cap {c_cap(T, g, Z)}")
    print(lines[-1], flush=True)
if Tmax >= 1e8:
    open("results/FRPE/T1_vacuity_check.txt", "w").write("\n".join(lines) + "\n")
