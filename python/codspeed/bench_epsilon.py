"""CodSpeed benchmarks for the epsilon indicators."""

import numpy as np
import pytest

import moocore


@pytest.mark.parametrize(
    "indicator",
    [moocore.epsilon_additive, moocore.epsilon_mult],
    ids=["additive", "multiplicative"],
)
def test_epsilon(benchmark, indicator_fronts, indicator):
    """Measure an epsilon indicator on strictly positive fronts."""
    approximation, reference = indicator_fronts

    value = benchmark(indicator, approximation, reference)

    assert np.isfinite(value) and value > 0
