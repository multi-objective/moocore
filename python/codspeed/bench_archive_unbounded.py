"""CodSpeed benchmarks for UnboundedArchive.add and add_many."""

import numpy as np
import pytest

import moocore

DATASETS = {
    "hypercube-uniform": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="cube", seed=rng
    ),
    "within-concave-sphere": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="sphere", r_min=0.5, seed=rng
    ),
    "glas2017,c=0.5": lambda size, dim, rng: moocore.generate_sequence(
        size, dim, method="glas2017", c_value=0.5, seed=rng
    ),
}
DIMS = [2, 3, 5]
# Number of points is 2**i.
EXPONENTS = [4, 8, 12, 16]


def _points(name, dim, exponent):
    rng = np.random.default_rng(42)
    return DATASETS[name](2**exponent, dim, rng)


@pytest.fixture(
    params=[
        pytest.param((name, dim, i), id=f"{name}-{dim}d-2^{i}")
        for name in DATASETS
        for dim in DIMS
        for i in EXPONENTS
    ]
)
def points(request):
    """Generate the points added to an empty archive."""
    return _points(*request.param)


def _empty_archive(points):
    return (moocore.UnboundedArchive(dim=points.shape[1]),), {}


def test_archive_add(benchmark, points):
    """Measure adding the points one at a time to an empty archive."""

    def add_each(archive):
        return [archive.add(point) for point in points]

    accepted = benchmark.pedantic(
        add_each, setup=lambda: _empty_archive(points), rounds=5
    )
    assert len(accepted) == len(points) and accepted[0]


def test_archive_add_many(benchmark, points):
    """Measure adding all points in one call to an empty archive."""

    def add_all(archive):
        return archive.add_many(points)

    accepted = benchmark.pedantic(
        add_all, setup=lambda: _empty_archive(points), rounds=5
    )
    assert len(accepted) == len(points) and any(accepted)
