# ruff: noqa: D100
import numpy as np
import pytest
from numpy.testing import (
    assert_array_equal,
)

import moocore


def test_bug27():
    """Invalid output of is_nondominated() with single-objective inputs."""
    x = np.array([[0.5], [0.6], [0.3], [0.1], [0.0], [0.9], [0.0]])

    assert_array_equal(
        moocore.is_nondominated(x),
        [False, False, False, False, True, False, False],
    )
    assert_array_equal(
        moocore.is_nondominated(x.tolist()),
        [False, False, False, False, True, False, False],
    )
    assert_array_equal(
        moocore.is_nondominated(x, keep_weakly=True),
        [False, False, False, False, True, False, True],
    )
    assert_array_equal(
        moocore.is_nondominated(x.tolist(), keep_weakly=True),
        [False, False, False, False, True, False, True],
    )

    assert_array_equal(
        moocore.is_nondominated(x, maximise=True),
        [False, False, False, False, False, True, False],
    )
    assert_array_equal(
        moocore.is_nondominated(x.tolist(), maximise=True),
        [False, False, False, False, False, True, False],
    )
    assert_array_equal(
        moocore.is_nondominated(x, keep_weakly=True, maximise=True),
        [False, False, False, False, False, True, False],
    )
    assert_array_equal(
        moocore.is_nondominated(x.tolist(), keep_weakly=True, maximise=True),
        [False, False, False, False, False, True, False],
    )


def test_bug29():
    """Invalid output of pareto_rank() with single-objective inputs."""
    x = [[0.2], [0.1], [0.2], [0.5], [0.3]]
    assert_array_equal(moocore.pareto_rank(x), [1, 0, 1, 3, 2])
    assert_array_equal(moocore.pareto_rank(x, maximise=True), [2, 3, 2, 0, 1])


def test_bug38():
    """Unexpected behavior of is_nondominated with 4+ objectives."""
    x = np.array([[0, 0, 0, 0], [1, 1, 1, 1]])
    assert_array_equal(
        moocore.is_nondominated(x, maximise=[False, True, True, True]),
        [True, True],
    )
    assert_array_equal(
        moocore.is_nondominated(x, maximise=[True, False, True, True]),
        [True, True],
    )
    assert_array_equal(
        moocore.is_nondominated(x, maximise=[True, True, False, True]),
        [True, True],
    )
    assert_array_equal(
        moocore.is_nondominated(x, maximise=[True, True, True, False]),
        [True, True],
    )
    assert_array_equal(
        moocore.is_nondominated(x, maximise=False), [True, False]
    )
    assert_array_equal(moocore.is_nondominated(x, maximise=True), [False, True])


@pytest.mark.parametrize(
    "points, sets, exp_eaf, exp_vorob_t, exp_vorob_dev",
    [
        (
            [[1, 4], [3, 3], [4, 1], [2, 2]],
            [1, 2, 1, 2],
            [[1, 4, 50], [2, 2, 50], [4, 1, 50], [2, 4, 100], [4, 2, 100]],
            {"threshold": 62.5, "ve": [[2, 4], [4, 2]], "avg_hyp": 68.0},
            8.0,
        ),
        (
            [[7, 2], [4, 6], [8, 1], [3, 8], [1, 9], [5, 4]],
            [3, 2, 1, 2, 3, 1],
            [
                [1, 9, 100 / 3],
                [3, 8, 100 / 3],
                [4, 6, 100 / 3],
                [5, 4, 100 / 3],
                [7, 2, 100 / 3],
                [8, 1, 100 / 3],
                [3, 9, 200 / 3],
                [5, 6, 200 / 3],
                [7, 4, 200 / 3],
                [8, 2, 200 / 3],
                [5, 9, 100],
                [7, 6, 100],
            ],
            {
                "threshold": 200 / 3,
                "ve": [[3, 9], [5, 6], [7, 4], [8, 2]],
                "avg_hyp": 92 / 3,
            },
            32 / 3,
        ),
        (
            [[8, 1, 7], [6, 5, 5], [4, 9, 1], [6, 6, 1], [3, 6, 4], [2, 5, 6]],
            [2, 2, 1, 2, 1, 1],
            [
                [6, 6, 1, 50],
                [4, 9, 1, 50],
                [6, 5, 5, 50],
                [3, 6, 4, 50],
                [2, 5, 6, 50],
                [8, 1, 7, 50],
                [6, 9, 1, 100],
                [6, 6, 4, 100],
                [6, 5, 6, 100],
            ],
            {
                "threshold": 62.5,
                "ve": [[6.0, 9.0, 1.0], [6.0, 6.0, 4.0], [6.0, 5.0, 6.0]],
                "avg_hyp": 211.0,
            },
            87.0,
        ),
    ],
)
def test_sets_not_contiguous(points, sets, exp_eaf, exp_vorob_t, exp_vorob_dev):
    """eaf() assumed that the rows of each set were contiguous."""
    points, sets = np.array(points), np.array(sets)
    order = sets.argsort(stable=True)
    grouped = points[order], sets[order]

    assert_array_equal(moocore.eaf(points, sets), exp_eaf)
    assert_array_equal(moocore.eaf(*grouped), exp_eaf)

    def assert_vorobtresult_equal(res, exp):
        assert res.threshold == pytest.approx(exp["threshold"])
        assert res.avg_hyp == pytest.approx(exp["avg_hyp"])
        assert_array_equal(res.ve, exp["ve"])

    ref = np.full(points.shape[1], 10)
    res = moocore.vorob_t(points, sets, ref=ref)
    assert_vorobtresult_equal(res, exp_vorob_t)
    assert_vorobtresult_equal(moocore.vorob_t(*grouped, ref=ref), exp_vorob_t)
    assert moocore.vorob_dev(points, sets, ref=ref, ve=res.ve) == pytest.approx(
        exp_vorob_dev
    )
    assert moocore.vorob_dev(*grouped, ref=ref, ve=res.ve) == pytest.approx(
        exp_vorob_dev
    )
