"""CodSpeed benchmarks for nondominance filtering."""

import numpy as np
import pytest

import moocore

# Synthetic datasets and sample ranges from python/benchmarks/bench_ndom.py.
DATASETS = [
    pytest.param(25_000, 4, "sphere", 500, id="sphere-4d"),
    pytest.param(25_000, 4, "convex-sphere", 500, id="convex-4d"),
    pytest.param(20_000, 5, "sphere", 100, id="sphere-5d"),
]


@pytest.mark.parametrize(("size", "dim", "method", "start"), DATASETS)
@pytest.mark.parametrize("keep_weakly", [True, False], ids=["keep", "drop"])
def test_is_nondominated(benchmark, size, dim, method, start, keep_weakly):
    """Measure filtering at an intermediate documentation sample size."""
    front = moocore.generate_ndset(size, dim, method=method, seed=42)
    sample_size = np.geomspace(start, size, num=10, dtype=int)[-4]
    points = front[:sample_size]

    mask = benchmark(
        moocore.is_nondominated, points, maximise=True, keep_weakly=keep_weakly
    )
    assert mask.dtype == np.bool_
    assert mask.shape == (len(points),) and mask.all()
