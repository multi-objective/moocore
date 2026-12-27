# ruff: noqa: D100, D103, N802
import os

import numpy as np
import pytest
from numpy.testing import (
    assert_array_equal,
)

import moocore


def no_print(x):
    return


RANK_QUERY_STRATEGIES = moocore._nds_archive.BaseNDSForest.RANK_QUERY_STRATEGIES


def rank_query_strategies():
    if os.environ.get("MOOCORE_SKIP_SLOW_TESTS") == "1":
        return RANK_QUERY_STRATEGIES[:1]  # nocov
    return RANK_QUERY_STRATEGIES


@pytest.fixture(scope="module", params=[(1000, 2), (1000, 3), (1000, 10)])
def generate_points(request):
    n, d = request.param
    seed = np.random.default_rng().integers(2**32 - 2)
    print(f"seed={seed}")
    rng = np.random.default_rng(seed)
    array = rng.integers(0, 100, (n, d))
    array.flags.writeable = False
    return array


@pytest.fixture(scope="module")
def pareto_rank_front_sizes(generate_points):
    points = generate_points
    ranks = moocore.pareto_rank(points)
    # FIXME: Use fronts to test exact equality of results.
    # FIXME: Is there a faster way to generate the front sizes?
    ## fronts = [points.compress((g == ranks), axis=0) for g in np.unique(ranks)]
    _, counts = np.unique_counts(ranks)
    return counts


@pytest.mark.parametrize("strategy", rank_query_strategies())
def test_NDSortedArchive_random(
    strategy, generate_points, pareto_rank_front_sizes
):
    points = generate_points
    expected = pareto_rank_front_sizes
    nds_archive = moocore.NDSortedArchive(
        dim=points.shape[1], query_strategy=strategy, has_x_values=True
    )
    for i, p in enumerate(points):
        no_print(f"p = {p}")
        nds_archive.add(p, x=i)

    nds_sizes = nds_archive.fronts_total_sizes()
    assert_array_equal(expected, nds_sizes)


@pytest.mark.parametrize("strategy", rank_query_strategies())
def test_NDSortedArchive(strategy):
    arch = moocore.NDSortedArchive(dim=2, query_strategy=strategy)

    def assert_add(arch, z, rank, total_sizes):
        assert arch.add(z) == rank
        assert_array_equal(arch.fronts_total_sizes(), total_sizes)

    assert_add(arch, [1, 1], 0, [1])
    assert arch.n_fronts == 1
    assert_add(arch, [2, 2], 1, [1, 1])
    assert_add(arch, [0, 3], 0, [2, 1])
    assert_add(arch, [3, 0], 0, [3, 1])
    assert_add(arch, [9, 1], 1, [3, 2])
    assert_add(arch, [1, 9], 1, [3, 3])
    assert arch.n_fronts == 2
    assert_add(arch, [2, 0], 0, [3, 3, 1])
    assert_add(arch, [0, 2], 0, [3, 3, 2])
    assert arch.n_fronts == 3
    assert_add(arch, [0, 0], 0, [1, 3, 3, 2])
    assert_add(arch, [0, 0], 0, [2, 3, 3, 2])
    assert arch.n_fronts == 4
    assert_array_equal(arch.fronts_unique_sizes(), [1, 3, 3, 2])


def test_NDSortedArchive_validation():
    with pytest.raises(ValueError, match="'dim' cannot be smaller than 2"):
        moocore.NDSortedArchive(dim=1)


def test_NDSortedArchive_add_many():

    arch = moocore.NDSortedArchive(dim=2, has_x_values=True)
    z = np.array([[2, 1], [1, 2]])
    with pytest.raises(ValueError, match="'x' must be a sequence"):
        arch.add_many(z, x=[["a", "b"]])
    with pytest.raises(ValueError, match="'x' must be a sequence"):
        arch.add_many(z, x=["a"])
    with pytest.raises(ValueError, match="'x' must be a sequence"):
        arch.add_many(z, x=None)

    arch = moocore.NDSortedArchive(dim=2, has_x_values=False)
    with pytest.raises(ValueError, match="'x' must be None"):
        arch.add_many(z, x=["a", "b"])


@pytest.mark.parametrize("dim", [2, 3])
def test_NDSortedArchive_dominance(dim):
    def full(v):
        return [v] * dim

    archive = moocore.NDSortedArchive(dim=dim)
    assert_array_equal(
        archive.add_many([full(1), full(2), full(3), full(4)]),
        [0, 1, 2, 3],
    )
    # Test __contains__
    assert full(4) in archive
    assert full(5) not in archive

    # Any point in any front is dominated by a given point
    assert not archive.front_dominated_by(-1, full(5))
    assert archive.front_dominated_by(-1, full(3))

    # All points in all fronts are dominated by a given point
    assert not archive.front_dominated_by(0, full(3))
    assert archive.front_dominated_by(0, full(0))

    # Any front dominates a point
    assert not archive.front_dominates(0, full(0))
    assert archive.front_dominates(0, full(2))

    # All fronts dominate a point
    assert not archive.front_dominates(-1, full(1))
    assert archive.front_dominates(-1, full(5))


@pytest.mark.parametrize("dim", [2, 3])
def test_invalid_iterator(dim):
    archive = moocore.NDSortedArchive(dim)
    rng = np.random.default_rng()
    n = 5
    z = rng.uniform(size=(n, dim))
    archive.add_many(z)
    with pytest.raises(RuntimeError, match=r"invalid 'BaseNDSForest' iterator"):
        for r, z, x in archive:
            archive.add(np.full(dim, 1))

    # The archive was modified.
    assert len(archive) == n + 1

    # Test that the iterator keeps the archive alive.
    iterator = iter(archive)
    del archive
    r, z, x = next(iterator)
    assert r < n + 1
    assert len(z) == dim
    assert x is None


@pytest.mark.parametrize("dim", [2, 3])
def test_conversion_to_list(dim):
    archive = moocore.NDSortedArchive(dim)
    n = 5
    z = np.arange(n)
    z = np.full(dim, 1) * z[:, np.newaxis]
    archive.add_many(z)
    res = []
    for r, z, x in archive:
        res.append((r, z.copy(), x))

    res2 = list(archive)

    def archive_lists_equal(list1, list2):
        return len(list1) == len(list2) and all(
            r1 == r2 and np.array_equal(z1, z2) and x1 == x2
            for (r1, z1, x1), (r2, z2, x2) in zip(list1, list2)
        )

    assert archive_lists_equal(res, res2)
