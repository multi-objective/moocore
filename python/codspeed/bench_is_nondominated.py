"""CodSpeed benchmarks for nondominance filtering."""

import numpy as np
import pytest

import moocore


@pytest.fixture(scope="module", params=[4, 5], ids=["4d", "5d"])
def points_with_duplicates(request):
    """Generate a front and append exact copies of its first points."""
    front = moocore.generate_ndset(
        20_000, request.param, method="sphere", seed=42
    )
    duplicates = 64
    return np.concatenate((front, front[:duplicates])), duplicates


@pytest.mark.parametrize("keep_weakly", [True, False], ids=["keep", "drop"])
def test_is_nondominated(benchmark, points_with_duplicates, keep_weakly):
    """Measure the original boolean mask with each duplicate policy."""
    points, duplicates = points_with_duplicates

    mask = benchmark(
        moocore.is_nondominated, points, maximise=True, keep_weakly=keep_weakly
    )

    assert mask.dtype == np.bool_
    assert np.count_nonzero(mask) == len(points) - (
        0 if keep_weakly else duplicates
    )
