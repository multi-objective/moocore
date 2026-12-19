"""CodSpeed benchmarks for Pareto ranking."""

import numpy as np
import pytest

import moocore

# Synthetic datasets from python/benchmarks/bench_ndsort.py.
DATASETS = {
    "ran-2d": (20_000, 2),
    "ran-3d": (20_000, 3),
    "ran-4d": (20_000, 4),
    "ran-5d": (20_000, 5),
    "ran-9d": (10_000, 9),
    "ran-10d": (10_000, 10),
}


@pytest.fixture(scope="module")
def rank_points():
    """Generate the documentation datasets in their original seed order."""
    rng = np.random.default_rng(42)
    datasets = {}
    for name, size in DATASETS.items():
        points = rng.random(size=size)
        while len(np.unique(points, axis=0)) < len(points):
            points = rng.random(size=size)
        datasets[name] = points
    return datasets


@pytest.mark.parametrize("name", DATASETS)
def test_pareto_rank(benchmark, rank_points, name):
    """Measure Pareto ranking for one seeded point cloud."""
    points = rank_points[name]

    ranks = benchmark(moocore.pareto_rank, points)
    assert len(ranks) == len(points) and ranks.min() == 0 < ranks.max()
