"""CodSpeed benchmarks for Pareto ranking."""

import numpy as np
import pytest

import moocore


@pytest.mark.parametrize(
    ("size", "dim"), [(4096, 3), (2048, 4)], ids=["3d", "4d"]
)
def test_pareto_rank(benchmark, size, dim):
    """Measure ranking a cloud with multiple Pareto layers."""
    points = np.random.default_rng(42).random((size, dim))

    ranks = benchmark(moocore.pareto_rank, points)

    assert len(ranks) == size
    assert ranks.min() == 0 < ranks.max()
