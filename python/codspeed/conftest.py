"""Deterministic, offline inputs for the CodSpeed benchmarks."""

import pytest

import moocore


@pytest.fixture(scope="session", params=[3, 5], ids=["3d", "5d"])
def indicator_fronts(request):
    """Generate independent approximation and reference fronts."""
    dim = request.param
    approximation = moocore.generate_ndset(768, dim, method="sphere", seed=40)
    reference = moocore.generate_ndset(1536, dim, method="sphere", seed=41)
    return approximation, reference


@pytest.fixture(scope="session", params=[2, 4], ids=["2d", "4d"])
def archive_points(request):
    """Generate a nondominated archive prefix and additional points."""
    return moocore.generate_ndset(1152, request.param, method="sphere", seed=42)
