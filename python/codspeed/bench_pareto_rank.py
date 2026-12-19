"""CodSpeed benchmarks for Pareto ranking."""

import numpy as np
import pytest

import moocore

DATASETS = {
    "hypercube-uniform": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="cube", seed=rng
    ),
    "each-dominates-next": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="each-dominates-next", seed=rng
    ),
    "within-concave-sphere": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="sphere", r_min=0.5, seed=rng
    ),
    "glas2017,c=1": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="glas2017", c_value=1, seed=rng
    ),
}
SIZES = {2: 20_000, 3: 20_000, 5: 20_000, 10: 10_000}


@pytest.mark.parametrize(
    ("name", "dim"),
    [
        pytest.param(name, dim, id=f"{name}-{dim}d")
        for name in DATASETS
        for dim in SIZES
    ],
)
def test_pareto_rank(benchmark, name, dim):
    """Measure Pareto ranking for one generated point sequence."""
    points = DATASETS[name](SIZES[dim], dim, np.random.default_rng(42))

    ranks = benchmark(moocore.pareto_rank, points)
    assert len(ranks) == len(points) and ranks.min() == 0
