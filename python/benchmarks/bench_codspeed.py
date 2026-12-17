"""Benchmark representative Pareto and hypervolume computations in CI."""

import numpy as np
import pytest
from front_cases import (
    HYPERVOLUME_FRONTS,
    NONDOMINANCE_FRONTS,
    generate_front,
    nondominated_indices,
)

import moocore


@pytest.mark.parametrize("case", HYPERVOLUME_FRONTS)
def test_hypervolume(benchmark, case):
    points = generate_front(HYPERVOLUME_FRONTS[case])
    hypervolume = moocore.Hypervolume(ref=np.ones(points.shape[1]))
    volume = benchmark(hypervolume, points)
    assert 0 < volume < 1


@pytest.mark.parametrize("case", NONDOMINANCE_FRONTS)
def test_is_nondominated(benchmark, case):
    points = generate_front(NONDOMINANCE_FRONTS[case])
    indices = benchmark(nondominated_indices, points)
    np.testing.assert_array_equal(indices, np.arange(len(points)))
