"""FRPE-RCGP: Frequency-Robust Phased Elimination with fixed-centre RCGP (spec handoff_v3).

Theory and proofs: reports/FRPE_THEORY.md.  Finite domain, frequentist RKHS setting (||f||_k <= B_k known),
non-anticipating FREQ adversary.  The policy never receives the environment, logger, corruption masks or the
true corruption count.
"""
from .p_imq_constants import PIMQConstants, compute_pimq_constants, best_shape  # noqa: F401
from .algorithm import FRPERCGP  # noqa: F401
