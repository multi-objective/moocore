"""CodSpeed benchmarks for inverted generational distance."""

import numpy as np

import moocore


def test_igd(benchmark, indicator_fronts):
    """Measure the distance between two independently generated fronts."""
    approximation, reference = indicator_fronts

    value = benchmark(moocore.igd, approximation, reference)

    assert np.isfinite(value) and value > 0
