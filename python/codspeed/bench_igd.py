"""CodSpeed benchmarks for inverted generational distance."""

import numpy as np
import pytest

import moocore

# The IGD+ documentation benchmark requires a dataset file. Use the
# synthetic fronts from python/benchmarks/bench_hv.py.
DATASETS = [
    pytest.param(2000, 3, id="concave-cliff-3d"),
    pytest.param(1200, 4, id="concave-cliff-4d"),
    pytest.param(600, 5, id="concave-cliff-5d"),
    pytest.param(500, 6, id="concave-cliff-6d"),
]


@pytest.mark.parametrize(("size", "dim"), DATASETS)
def test_igd(benchmark, size, dim):
    """Measure distance between disjoint subsets of a generated front."""
    front = moocore.generate_ndset(size, dim, method="concave-cliff", seed=42)
    approximation, reference = np.split(front, 2)

    value = benchmark(moocore.igd, approximation, reference)
    assert np.isfinite(value) and value > 0
