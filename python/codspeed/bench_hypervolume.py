"""CodSpeed benchmarks for hypervolume."""

import numpy as np
import pytest

import moocore

# 2D and 3D have specialized algorithms. Higher dimensions are too slow.
SIZES = {2: 50_000, 3: 10_000, 4: 2_000, 5: 1_000}
METHODS = [
    "concave-cliff",
    "inverted-simplex",
    "convex-sphere",
    "concave-sphere",
    "concave-simplex",
]
DATASETS = [
    pytest.param(method, dim, id=f"{method}-{dim}d")
    for method in METHODS
    for dim in SIZES
    if method != "concave-cliff" or dim > 2
]


@pytest.mark.parametrize(("method", "dim"), DATASETS)
def test_hypervolume(benchmark, method, dim):
    """Measure hypervolume for a generated front."""
    points = moocore.generate_ndset(SIZES[dim], dim, method=method, seed=42)
    hypervolume = moocore.Hypervolume(ref=np.ones(dim))

    volume = benchmark(hypervolume, points)
    assert 0 < volume < 1
