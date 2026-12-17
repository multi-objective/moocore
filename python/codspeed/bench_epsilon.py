"""CodSpeed benchmarks for the epsilon indicators."""

import numpy as np
import pytest

import moocore

# The epsilon documentation benchmark requires external files. Use the
# strictly positive synthetic fronts from python/benchmarks/bench_hv.py.
DATASETS = [
    pytest.param(2000, 3, id="concave-cliff-3d"),
    pytest.param(1200, 4, id="concave-cliff-4d"),
    pytest.param(600, 5, id="concave-cliff-5d"),
    pytest.param(500, 6, id="concave-cliff-6d"),
]


@pytest.mark.parametrize(("size", "dim"), DATASETS)
@pytest.mark.parametrize(
    "indicator",
    [moocore.epsilon_additive, moocore.epsilon_mult],
    ids=["additive", "multiplicative"],
)
def test_epsilon(benchmark, size, dim, indicator):
    """Measure one epsilon indicator on two positive subsets."""
    front = moocore.generate_ndset(size, dim, method="concave-cliff", seed=42)
    approximation, reference = np.split(front, 2)

    value = benchmark(indicator, approximation, reference)
    assert np.isfinite(value) and value > 0
