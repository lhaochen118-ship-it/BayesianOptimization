"""Independent endpoint oracle: unambiguous sorting, not implementation reuse."""
from itertools import product

import numpy as np
import pytest

from bo_research.crkpe.signed_envelope import (
    signed_envelope,
    signed_envelope_grouped,
    signed_half_width,
    symmetric_envelope,
)


def endpoint_oracle(w, C, L, A):
    def top(scores):
        return sum(sorted(scores, reverse=True)[:C])

    return max(A + (top(L * abs(w) - w * np.array(z)) + top(L * abs(w) + w * np.array(z))) / 2
               for z in product((-L, L), repeat=len(w)))


@pytest.mark.parametrize("L", [0.0, 0.3, 2.5])
def test_exhaustive_endpoints_fixed_random_weights(L):
    rng = np.random.default_rng(50397)
    for n in range(0, 9):
        for _ in range(7):
            weights, base = rng.normal(size=n), rng.random()
            if n > 1:
                weights[:2] = 0.0  # ties and inactive coefficients
            for C in range(n + 3):
                expected = endpoint_oracle(weights, C, L, base)
                answer = signed_envelope(weights, cap=C, clip=L, base=base)
                assert abs(answer - expected) <= 3e-13
                assert answer <= symmetric_envelope(weights, cap=C, clip=L, base=base) + 3e-13
                z = rng.uniform(-L, L, size=n)
                assert signed_half_width(weights, z, cap=C, clip=L, base=base) <= answer + 3e-13


def test_grouped_multiplicity_matches_expansion_and_saturation():
    rng = np.random.default_rng(50398)
    for k in range(0, 12):
        for _ in range(9):
            counts = rng.integers(0, 9, size=k)
            weights = rng.normal(size=k)
            for cap in (0, 1, 3, 7, 99):
                expected = signed_envelope(np.repeat(weights, counts), cap=cap, clip=1.5, base=0.1)
                got = signed_envelope_grouped(weights, counts, cap=cap, clip=1.5, base=0.1)
                assert got == pytest.approx(expected, abs=2e-13, rel=0)
    assert signed_envelope_grouped([3, .5], [1, 20], cap=2, clip=2) == 9


def test_strict_saving_unequal_weights_and_invalid_inputs():
    w = [4., 3., 1., .5, .01]
    assert signed_envelope(w, cap=2, clip=1) == 8.5
    assert symmetric_envelope(w, cap=2, clip=1) == 14.0
    with pytest.raises(ValueError):
        signed_envelope(w, cap=True, clip=1)
    with pytest.raises(ValueError):
        signed_envelope(w, cap=2, clip=-1)
    with pytest.raises(ValueError):
        signed_half_width(w, [0, 0, 0, 0, 2], cap=2, clip=1)
    with pytest.raises(ValueError):
        signed_envelope_grouped(w, [-1, 1, 0, 1, 0], cap=2, clip=1)
    with pytest.raises(ValueError):
        signed_envelope([float("nan")], cap=2, clip=1)


def test_correlated_static_fixture_has_distinct_strict_minimizers():
    from experiments.crkpe.signed_envelope_fixture import fixture

    row = fixture()
    assert row["allocations"] == 35
    assert row["min_offdiag_G"] > 0.28
    assert row["symmetric_minimizer"]["counts"] == (3, 1, 1, 3)
    assert row["signed_minimizer"]["counts"] == (2, 1, 1, 4)
    assert row["relative_signed_saving"] == pytest.approx(0.016480194359001055, abs=1e-10)
    assert row["symmetric_minimizer"]["symmetric"] < row["signed_minimizer"]["symmetric"]
