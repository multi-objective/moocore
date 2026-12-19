"""CodSpeed benchmarks for inverted generational distance."""

import numpy as np
import pytest

import moocore

# There are no specialized algorithms, so one dimension is enough.
SIZE = 2000
DIM = 5


@pytest.mark.parametrize("method", ["simplex", "inverted-simplex"])
def test_igd(benchmark, method):
    """Measure distance between disjoint subsets of a generated front."""
    front = moocore.generate_ndset(SIZE, DIM, method=method, seed=42)
    approximation, reference = np.split(front, 2)

    value = benchmark(moocore.igd, approximation, reference)
    assert np.isfinite(value) and value > 0
