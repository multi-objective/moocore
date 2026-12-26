"""CodSpeed benchmarks for the epsilon indicators."""

import numpy as np
import pytest

import moocore

# There are no specialized algorithms, so one dimension is enough.
SIZE = 2000
DIM = 5


@pytest.mark.parametrize("method", ["simplex", "inverted-simplex"])
@pytest.mark.parametrize(
    "indicator",
    [moocore.epsilon_additive, moocore.epsilon_mult],
    ids=["additive", "multiplicative"],
)
def test_epsilon(benchmark, method, indicator):
    """Measure one epsilon indicator on two disjoint subsets of a front."""
    front = moocore.generate_ndset(SIZE, DIM, method=method, seed=42)
    approximation, reference = np.split(front, 2)

    value = benchmark(indicator, approximation, reference)
    assert np.isfinite(value) and value > 0
