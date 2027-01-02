# ruff: noqa: D100, D103
import numpy as np
import pytest

from moocore._moocore import _parse_maximise_to_bool_array


def test_parse_maximise_int():
    assert list(_parse_maximise_to_bool_array([2, 0], 2)) == [1, 0]


def test_parse_maximise_copies_input():
    values = np.array([True, False])
    result = _parse_maximise_to_bool_array(values, 2)
    values[:] = False
    assert list(result) == [1, 0]


def test_parse_maximise_invalid_length():
    with pytest.raises(ValueError, match="'maximise' must have length 2"):
        _parse_maximise_to_bool_array([True, False, True], 2)
