"""CodSpeed benchmarks for hypervolume."""

import numpy as np
import pytest

import moocore

# Synthetic datasets from python/benchmarks/bench_hv.py.
DATASETS = [
    pytest.param(2000, 3, id="concave-cliff-3d"),
    pytest.param(1200, 4, id="concave-cliff-4d"),
    pytest.param(600, 5, id="concave-cliff-5d"),
    pytest.param(500, 6, id="concave-cliff-6d"),
]


@pytest.mark.parametrize(("size", "dim"), DATASETS)
def test_hypervolume(benchmark, size, dim):
    """Measure hypervolume for a generated concave-cliff front."""
    points = moocore.generate_ndset(size, dim, method="concave-cliff", seed=42)
    hypervolume = moocore.Hypervolume(ref=np.ones(dim))

    volume = benchmark(hypervolume, points)
    assert 0 < volume < 1
