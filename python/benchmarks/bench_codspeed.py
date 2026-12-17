"""Benchmark representative Pareto and hypervolume computations in CI."""

import numpy as np
import pytest

import moocore


@pytest.fixture(params=[2, 3, 5], ids=["2d", "3d", "5d"])
def points(request):
    return np.random.default_rng(42).random((1_000, request.param))


def test_hypervolume(benchmark, points):
    reference = np.ones(points.shape[1])
    volume = benchmark(moocore.hypervolume, points, ref=reference)
    assert 0 < volume < 1


def test_is_nondominated(benchmark, points):
    mask = benchmark(moocore.is_nondominated, points)
    assert mask.shape == (len(points),)
    assert 0 < np.count_nonzero(mask) < len(mask)
