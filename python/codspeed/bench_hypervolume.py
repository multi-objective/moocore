"""CodSpeed benchmarks for hypervolume."""

import numpy as np
import pytest

import moocore


@pytest.mark.parametrize(
    ("size", "dim"),
    [(2000, 3), (1200, 4), (600, 5), (300, 6)],
    ids=["cliff-3d", "cliff-4d", "cliff-5d", "cliff-6d"],
)
def test_hypervolume(benchmark, size, dim):
    """Measure hypervolume of a generated concave-cliff front."""
    points = moocore.generate_ndset(size, dim, method="concave-cliff", seed=42)
    hypervolume = moocore.Hypervolume(ref=np.ones(dim))

    volume = benchmark(hypervolume, points)

    assert 0 < volume < 1
