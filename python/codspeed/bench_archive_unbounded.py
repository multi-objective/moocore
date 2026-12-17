"""CodSpeed benchmarks for UnboundedArchive.add and add_many."""

import numpy as np
import pytest

import moocore

# Synthetic datasets from python/benchmarks/bench_archive_unbounded.py.
DATASETS = {
    "hypercube-uniform": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="cube", seed=rng
    ),
    "hypercube-uniform-rep4": lambda size, dim, rng: moocore.generate_sequence(
        size // 4, dim, method="cube", seed=rng, n_rep=size
    ),
    "hypercube-ndsort=1": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="cube", ndsort=1, seed=rng
    ),
    "hypercube-ndsort=-1": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="cube", ndsort=-1, seed=rng
    ),
    "within-concave-sphere": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="sphere", r_min=0.5, seed=rng
    ),
    "inverted-simplex": lambda size, dim, rng: moocore.generate_ndset(
        size, dim, method="inverted-simplex", seed=rng
    ),
    "glas2017,c=0.5": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="glas2017", c_value=0.5, seed=rng
    ),
    "glas2017,c=2.0": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="glas2017", c_value=2.0, seed=rng
    ),
    "convex-cliff": lambda size, dim, rng: moocore.generate_ndset(
        size, dim, method="convex-cliff", seed=rng
    ),
    "concave-cliff": lambda size, dim, rng: moocore.generate_ndset(
        size, dim, method="concave-cliff", seed=rng
    ),
}
DATASET_SIZES = {2: 2**18, 3: 2**16, 4: 2**12}


@pytest.fixture(
    scope="module",
    params=[
        pytest.param((name, dim), id=f"{name}-{dim}d")
        for dim in DATASET_SIZES
        for name in DATASETS
        if dim != 2 or not name.endswith("cliff")
    ],
)
def archive_points(request):
    """Prepare a populated archive prefix and its subsequent input."""
    name, dim = request.param
    points = DATASETS[name](DATASET_SIZES[dim], dim, np.random.default_rng(42))
    return points[:1024].copy(), points[1024:1152].copy()


@pytest.mark.parametrize("operation", ["add", "add_many"])
def test_archive(benchmark, archive_points, operation):
    """Measure insertion into a freshly populated archive."""
    prefix, batch = archive_points
    points = batch[0] if operation == "add" else batch

    def setup():
        archive = moocore.UnboundedArchive(dim=prefix.shape[1])
        archive.add_many(prefix)
        return (getattr(archive, operation),), {}

    def insert(method):
        return method(points)

    accepted = benchmark.pedantic(insert, setup=setup, rounds=5)
    if operation == "add":
        assert isinstance(accepted, bool)
    else:
        assert len(accepted) == len(batch)
