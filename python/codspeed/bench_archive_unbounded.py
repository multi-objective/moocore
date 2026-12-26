"""CodSpeed benchmarks for UnboundedArchive.add and add_many."""

import numpy as np
import pytest

import moocore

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
# Mutually nondominated sets of 2^16 points in 5D take over 10 s per case.
NONDOMINATED = {"inverted-simplex", "convex-cliff", "concave-cliff"}
DIMS = [2, 3, 5]
# Number of points is 2**i.
EXPONENTS = [4, 8, 12, 16]


def _points(name, dim, exponent):
    rng = np.random.default_rng(42)
    return DATASETS[name](2**exponent, dim, rng)


CASES = [
    pytest.param(name, dim, i, id=f"{name}-{dim}d-2^{i}")
    for name in DATASETS
    for dim in DIMS
    for i in EXPONENTS
    if not (name.endswith("cliff") and dim == 2)
    and not (name in NONDOMINATED and dim == 5 and i == 16)
]


def _empty_archive(points):
    return (moocore.UnboundedArchive(dim=points.shape[1]),), {}


@pytest.mark.parametrize(("name", "dim", "exponent"), CASES)
def test_archive_add(benchmark, name, dim, exponent):
    """Measure adding the points one at a time to an empty archive."""
    points = _points(name, dim, exponent)

    def add_each(archive):
        return [archive.add(point) for point in points]

    accepted = benchmark.pedantic(
        add_each, setup=lambda: _empty_archive(points), rounds=5
    )
    assert len(accepted) == len(points) and accepted[0]


@pytest.mark.parametrize(("name", "dim", "exponent"), CASES)
def test_archive_add_many(benchmark, name, dim, exponent):
    """Measure adding all points in one call to an empty archive."""
    points = _points(name, dim, exponent)

    def add_all(archive):
        return archive.add_many(points)

    accepted = benchmark.pedantic(
        add_all, setup=lambda: _empty_archive(points), rounds=5
    )
    assert len(accepted) == len(points) and any(accepted)
