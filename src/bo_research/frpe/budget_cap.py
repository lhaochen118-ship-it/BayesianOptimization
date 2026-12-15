"""T2: budget-free robustness radius from the explicit Theorem T1 bound (reports/FRPE_THEORY.md §T1, Eq. (T1)).

R_T <= R0 + R_clean + C_cap * (R_corr_per_unit + R_dam_per_unit) with
  R0              = 4 (3+psi) B
  R_clean         = 8 sqrt2 (2+sqrt2) (3+psi) beta_H sqrt(eta C1 gamma_T T)
  R_corr_per_unit = 8 sqrt2 (3+psi) sqrt(2 eta C1 / ln eta) H Z_rep gamma_T
  R_dam_per_unit  = 32 (3+psi) B gamma_T / ln eta
C_cap(T) = floor( R_clean / (R_corr_per_unit + R_dam_per_unit) ): the largest public cap for which the corruption
terms do not exceed the clean term.  Uses public constants only.
"""
from __future__ import annotations

import math


def t1_terms(T, gamma_T, Z_rep, B, Bk, sigma, kappa=1.0, eta=2.0, delta=0.1, psi=None):
    psi = math.log(eta) / (2.0 * gamma_T) if psi is None else psi
    H = max(1, math.ceil(math.log2(T)))
    C1 = 2.0 * kappa / math.log1p(kappa / sigma**2)
    beta_H = Bk + math.sqrt(2.0 * gamma_T + 2.0 * math.log(2.0 * H / delta))
    k = 3.0 + psi
    return {"R0": 4 * k * B,
            "R_clean": 8 * math.sqrt(2) * (2 + math.sqrt(2)) * k * beta_H * math.sqrt(eta * C1 * gamma_T * T),
            "R_corr_per_unit": 8 * math.sqrt(2) * k * math.sqrt(2 * eta * C1 / math.log(eta)) * H * Z_rep * gamma_T,
            "R_dam_per_unit": 32 * k * B * gamma_T / math.log(eta), "H": H, "beta_H": beta_H, "C1": C1, "psi": psi}


def c_cap(T, gamma_T, Z_rep, B=1.5, Bk=1.5, sigma=0.25, kappa=1.0, eta=2.0, delta=0.1):
    t = t1_terms(T, gamma_T, Z_rep, B, Bk, sigma, kappa, eta, delta)
    return int(math.floor(t["R_clean"] / (t["R_corr_per_unit"] + t["R_dam_per_unit"])))
