"""CodSpeed benchmarks for nondominance filtering."""

import numpy as np
import pytest

import moocore

# 2D and 3D have specialized algorithms.
SIZES = {2: 50_000, 3: 20_000, 5: 3_000}
METHODS = ["sphere", "convex-sphere", "concave-cliff", "inverted-simplex"]
DATASETS = [
    pytest.param(method, dim, id=f"{method}-{dim}d")
    for method in METHODS
    for dim in SIZES
    if method != "concave-cliff" or dim > 2
]


@pytest.mark.parametrize(("method", "dim"), DATASETS)
@pytest.mark.parametrize("keep_weakly", [True, False], ids=["keep", "drop"])
def test_is_nondominated(benchmark, method, dim, keep_weakly):
    """Measure filtering of a generated nondominated set."""
    points = moocore.generate_ndset(SIZES[dim], dim, method=method, seed=42)

    mask = benchmark(
        moocore.is_nondominated, points, maximise=True, keep_weakly=keep_weakly
    )
    assert mask.dtype == np.bool_
    assert mask.shape == (len(points),) and mask.all()
