# ruff: noqa: D100, D103
import math
import random

import numpy as np
import pytest
from numpy.testing import (
    assert_allclose,
    assert_array_equal,
)

import moocore

fun_c2py = {
    "avg_hausdorff_dist": moocore._moocore._avg_hausdorff_dist_python,
    "epsilon_additive": moocore._moocore._epsilon_addi_python,
    "epsilon_mult": moocore._moocore._epsilon_mult_python,
    "igd": moocore._moocore._igd_python,
    "igd_plus": moocore._moocore._igd_plus_python,
    "hypervolume": None,
}


def assert_expected(value, fun, *args, **kwargs):
    """Check that fun return the expected value.

    Once we require numpy>=2, we can use assert_allclose(strict=True) and avoid importing math.
    """
    assert math.isclose(fun(*args, **kwargs), value)
    if hasattr(fun, "__name__"):
        py_fun = fun_c2py[fun.__name__]
        if py_fun is not None:
            assert math.isclose(py_fun(*args, **kwargs), value)


@pytest.mark.parametrize(
    "test,expected_name,expected_shape",
    [
        ("input1.dat", "dat1_read_datasets.txt", (100, 3)),
        (
            "spherical-250-10-3d.txt.xz",
            "spherical_read_datasets.txt.xz",
            (2500, 4),
        ),
        ("uniform-250-10-3d.txt.xz", "uniform_read_datasets.txt.xz", (2500, 4)),
        ("wrots_l10w100_dat.xz", "wrots_l10_read_datasets.txt", (3262, 3)),
        ("wrots_l100w10_dat.xz", "wrots_l100_read_datasets.txt", (888, 3)),
        ("ALG_1_dat.xz", "ALG_1_dat_read_datasets.txt.xz", (23260, 3)),
    ],
)
def test_read_datasets_data(test_datapath, test, expected_name, expected_shape):
    """Check that the moocore.read_datasets() functions returns the same array as that which is calculated from the R library."""
    test_path = test_datapath(test)
    testdata = moocore.read_datasets(test_path)
    assert testdata.shape == expected_shape, (
        f"Read data array has incorrect shape, should be {expected_shape} but is {testdata.shape}"
    )
    check_data = np.loadtxt(
        test_datapath("expected_output/read_datasets/" + expected_name)
    )
    assert_allclose(
        testdata,
        check_data,
        err_msg=f"read_datasets does not produce expected array for file {test_path}",
    )


def test_read_datasets_badname():
    """Check that the `moocore.read_datasets()` functions fails correctly after a bad file name is input."""
    with pytest.raises(
        FileNotFoundError, match=r"file 'nonexistent_file.txt' not found"
    ):
        moocore.read_datasets("nonexistent_file.txt")


def test_read_datasets_errorcode(test_datapath):
    """Checks that an exception is raised when `read_datasets()` returns an error code, as well as checking specific error types from the `ReadDatasetsError` type."""
    with pytest.raises(moocore.ReadDatasetsError) as expt:
        moocore.read_datasets(test_datapath("empty"))
    assert expt.value.message == "READ_INPUT_FILE_EMPTY"

    with pytest.raises(moocore.ReadDatasetsError) as expt:
        moocore.read_datasets(test_datapath("column_error.dat"))
    assert expt.value.message == "ERROR_COLUMNS"


class TestHypervolume:
    """Test hypervolume function."""

    input1 = moocore.get_dataset("input1.dat")

    def test_hv_output(self, test_datapath, immutable_call):
        """Checks the hypervolume calculation produces the correct value."""
        X = self.input1
        dat = X[X[:, 2] == 1, :2]
        ref = np.array([10, 10])
        hv_ind = moocore.Hypervolume(ref=ref)
        assert_expected(90.46272765, moocore.hypervolume, dat, ref=ref)
        assert_expected(90.46272765, hv_ind, dat)

        dat = X[X[:, 2] == 2, :2]
        assert_expected(53.969708954, moocore.hypervolume, dat, ref=ref)
        assert_expected(53.969708954, hv_ind, dat)

        X = moocore.read_datasets(test_datapath("duplicated3.inp"))[:, :-1]
        ref = [-14324, -14906, -14500, -14654, -14232, -14093]
        assert_expected(1.52890128312393e20, moocore.hypervolume, X, ref=ref)

        ref_set = moocore.filter_dominated(X)
        rhv_ind = moocore.RelativeHypervolume(ref=ref, ref_set=ref_set)
        assert rhv_ind(X) == 0

        ref = [2, 2, 2]
        x = [[1, 0, 1], [0, 1, 0]]
        assert immutable_call(moocore.hypervolume, x, ref) == 5.0

        ref = np.array([2, -2, 2], dtype=float)
        x = [[1, 0, 1], [0, -1, 0]]
        maximise = [False, True, False]
        assert (
            immutable_call(moocore.hypervolume, x, ref, maximise=maximise)
            == 5.0
        )
        hv = moocore.Hypervolume(ref=ref, maximise=maximise)
        assert immutable_call(hv, x) == 5.0

        ref = [-2, -2, -2]
        x = [[-1, 0, -1], [0, -1, 0]]
        assert immutable_call(moocore.hypervolume, x, ref, maximise=True) == 5.0


def test_wrong_ref():
    """Check that the moocore.hypervolume() fails correctly after a ref with the wrong dimensions is input."""
    x = [[1, 1, 1]]
    ref = [10, 10]
    hv = moocore.Hypervolume(ref=ref)
    with pytest.raises(ValueError, match="same number of"):
        hv(x)

    with pytest.raises(ValueError, match="must have length 3"):
        moocore.hypervolume(x, ref=ref)

    with pytest.raises(ValueError, match="must have length 3"):
        moocore.hv_contributions(x, ref=ref)

    with pytest.raises(ValueError, match="must have length 3"):
        moocore.hv_approx(x, ref=ref)


@pytest.mark.parametrize("dim", range(5, 9))
@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_hv_dominated(dim, seed):
    rng = np.random.default_rng(seed)
    ref = np.full(dim, 1.0)
    nrows = 50
    points = rng.uniform(size=(nrows, dim))
    hv = moocore.hypervolume(points, ref=ref)
    hv_nondom = moocore.hypervolume(moocore.filter_dominated(points), ref=ref)
    assert_allclose(hv, hv_nondom)
    assert hv < 1


def test_hv_dim0_dim1():
    x = np.empty((5, 0))
    with pytest.raises(ValueError):
        moocore.hypervolume(x, ref=[])
    x = np.array([[0.0]])
    assert moocore.hypervolume(x, ref=np.array([0.0])) == 0.0
    points = np.random.default_rng().uniform(size=(5, 1))
    ref = 1.1
    assert math.isclose(
        ref - points.min(), moocore.hypervolume(points, ref=[ref])
    )


def test_igd():
    ref = np.array([10, 0, 6, 1, 2, 2, 1, 6, 0, 10]).reshape((-1, 2))
    A = np.array([4, 2, 3, 3, 2, 4]).reshape((-1, 2))
    B = np.array([8, 2, 4, 4, 2, 8]).reshape((-1, 2))
    assert_expected(3.707092031609239, moocore.igd, A, ref)
    assert_expected(2.591483465847630, moocore.igd, B, ref)
    assert_expected(3.707092031609239, moocore.igd, A, ref, maximise=True)
    assert_expected(2.591483465847630, moocore.igd, B, ref, maximise=True)
    assert_expected(
        3.707092031609239, moocore.igd, A, ref, maximise=[True, False]
    )
    assert_expected(
        2.591483465847630, moocore.igd, B, ref, maximise=[True, False]
    )

    assert_expected(1.482842712474619, moocore.igd_plus, A, ref)
    assert_expected(2.260112615949154, moocore.igd_plus, B, ref)
    assert_expected(
        1.482842712474619, moocore.igd_plus, -A, -ref, maximise=True
    )
    assert_expected(
        2.260112615949154, moocore.igd_plus, -B, -ref, maximise=True
    )
    assert_expected(
        1.482842712474619,
        moocore.igd_plus,
        A * [[-1, 1]],
        ref * [[-1, 1]],
        maximise=[True, False],
    )
    assert_expected(
        2.260112615949154,
        moocore.igd_plus,
        B * [[-1, 1]],
        ref * [[-1, 1]],
        maximise=[True, False],
    )

    assert_expected(3.707092031609239, moocore.avg_hausdorff_dist, A, ref)
    assert_expected(2.591483465847630, moocore.avg_hausdorff_dist, B, ref)
    assert_expected(
        3.707092031609239, moocore.avg_hausdorff_dist, A, ref, maximise=True
    )
    assert_expected(
        2.591483465847630, moocore.avg_hausdorff_dist, B, ref, maximise=True
    )
    assert_expected(
        3.707092031609239,
        moocore.avg_hausdorff_dist,
        A,
        ref,
        maximise=[True, False],
    )
    assert_expected(
        2.591483465847630,
        moocore.avg_hausdorff_dist,
        B,
        ref,
        maximise=[True, False],
    )

    ref = np.array([[1, 1]])
    assert_expected(0.0, moocore.igd, ref, ref)
    assert_expected(0.0, moocore.igd_plus, ref, ref)

    ref = np.array([[1, 1], [2, 2]])
    x = np.array([[1, 1]])
    assert_expected(0.7071067811865476, moocore.igd, x, ref)
    assert_expected(0.0, moocore.igd_plus, x, ref)

    x = [[1.5, 1.5], [2.2, 2.2], [1.9, 1.9]]
    assert_expected(0.4242640687119286, moocore.igd, x, ref)

    ref = [[1.0, 1.0], [2.1, 2.1]]
    x = [[1.5, 1.5], [2.2, 2.2]]
    assert_expected(0.4242640687119286, moocore.igd, x, ref)

    ref = np.array([[1, 1, 1], [2, 2, 2]])
    x = np.array([[1, 1, 1]])
    assert_expected(0.8660254037844386, moocore.igd, x, ref)

    ref = np.eye(5, 255)
    x = (ref + 1) * 5
    assert_expected(80.19351594736, moocore.igd, x, ref)
    assert_expected(80.19351594736, moocore.igd_plus, x, ref)
    assert_expected(80.19351594736, moocore.avg_hausdorff_dist, x, ref)
    assert_expected(80.19351594736, moocore.igd, x, ref, maximise=True)
    assert_expected(0, moocore.igd_plus, x, ref, maximise=True)
    assert_expected(
        80.19351594736, moocore.avg_hausdorff_dist, x, ref, maximise=True
    )

    ref = np.eye(5, 256)
    x = (ref + 1) * 5
    assert_expected(80.3492377064, moocore.igd, x, ref)
    assert_expected(80.3492377064, moocore.igd_plus, x, ref)
    assert_expected(80.3492377064, moocore.avg_hausdorff_dist, x, ref)
    assert_expected(80.3492377064, moocore.igd, x, ref, maximise=True)
    assert_expected(0, moocore.igd_plus, x, ref, maximise=True)
    assert_expected(
        80.3492377064, moocore.avg_hausdorff_dist, x, ref, maximise=True
    )

    x = np.arange(5.0).reshape(-1, 1)
    assert moocore.igd(x, ref=x) == 0.0


def test_unary_setref_single_column():
    rng = np.random.default_rng()
    a = rng.random((6, 1))
    r = rng.random((4, 1))

    gd_ref = np.mean([np.min(np.abs(r - a_k)) for a_k in a.ravel()])
    igd_ref = np.mean([np.min(np.abs(a - r_k)) for r_k in r.ravel()])
    igdp_ref = np.mean([np.min(np.maximum(a - r_k, 0)) for r_k in r.ravel()])
    eps_add = (a - r.T).min(axis=0).max()
    eps_mul = (a / r.T).min(axis=0).max()

    assert_expected(eps_add, moocore.epsilon_additive, a, ref=r)
    assert_expected(eps_mul, moocore.epsilon_mult, a, ref=r)
    assert_expected(igd_ref, moocore.igd, a, ref=r)
    assert_expected(igdp_ref, moocore.igd_plus, a, ref=r)
    assert_expected(max(igd_ref, gd_ref), moocore.avg_hausdorff_dist, a, ref=r)


@pytest.mark.parametrize("dim", range(3))
def test_is_nondominated_keep_weakly(dim):

    def check_keep_weakly(x, true_ndom, true_wndom):
        true_ndom = np.array(true_ndom)
        true_wndom = np.array(true_wndom)

        test_is_ndom = moocore.is_nondominated(x)
        assert_array_equal(test_is_ndom, true_ndom)
        test_filter = moocore.filter_dominated(x)
        assert_array_equal(test_filter, x[true_ndom, :])
        test_is_weak_ndom = moocore.is_nondominated(x, keep_weakly=True)
        assert_array_equal(test_is_weak_ndom, true_wndom)
        test_weak_filter = moocore.filter_dominated(x, keep_weakly=True)
        assert_array_equal(test_weak_filter, x[true_wndom, :])

    def check_roll_column(x, dim):
        true_ndom = moocore.is_nondominated(x)
        true_wndom = moocore.is_nondominated(x, keep_weakly=True)
        a = np.append(np.zeros((len(x), dim)), x, axis=1)
        for i in range(a.shape[1]):
            x = np.roll(a, i, axis=1)
            assert_array_equal(true_ndom, moocore.is_nondominated(x))
            assert_array_equal(
                true_wndom, moocore.is_nondominated(x, keep_weakly=True)
            )

    x = np.array(
        [[2, 0], [1, 1], [3, 0], [2, 0], [1, 2], [3, 0], [0, 2], [1, 1], [1, 1]]
    )
    check_keep_weakly(
        x=np.append(x, np.zeros((len(x), dim)), axis=1),
        true_ndom=[True, True, False, False, False, False, True, False, False],
        true_wndom=[True, True, False, True, False, False, True, True, True],
    )
    check_roll_column(np.vstack((x, x)), dim)

    x = np.array(
        [[1, 0, 1], [1, 1, 1], [0, 1, 1], [1, 0, 1], [1, 1, 0], [1, 1, 1]]
    )
    check_keep_weakly(
        x=np.append(x, np.zeros((len(x), dim)), axis=1),
        true_ndom=[True, False, True, False, True, False],
        true_wndom=[True, False, True, True, True, False],
    )
    # KUNG_SMALL_THRESHOLD is 16, so use 18 points.
    check_roll_column(np.vstack((x, x, x)), dim)


@pytest.mark.parametrize("dim", [2, 3])
@pytest.mark.parametrize("keep_weakly", [False, True])
@pytest.mark.parametrize("incomparable_index", [None, 1, -1])
def test_is_nondominated_first_point(dim, keep_weakly, incomparable_index):
    points = np.zeros((5, dim))
    points[1, 0] = 2
    points[2, -1] = 1
    points[3, 0] = -0.0
    points[4, 0] = 1
    expected = [True, False, False, keep_weakly, False]
    if incomparable_index is not None:
        points[incomparable_index, -1] = -1
        expected[incomparable_index] = True

    # The first objective is minimized and the others are maximized.
    points[:, 1:] *= -1
    maximise = [False] + [True] * (dim - 1)
    options = {"maximise": maximise, "keep_weakly": keep_weakly}
    assert_array_equal(moocore.is_nondominated(points, **options), expected)
    assert_array_equal(
        moocore.filter_dominated(points, **options), points[expected]
    )


@pytest.mark.parametrize("dim", [2, 3])
@pytest.mark.parametrize("keep_weakly", [False, True])
@pytest.mark.parametrize("first_survives", [False, True])
def test_is_nondominated_partial_prefix(dim, keep_weakly, first_survives):
    points = np.zeros((6, dim))
    points[1, 0] = -0.0
    points[2:4] = [[1] * dim, [2] * dim]
    points[4, :2] = [-1, int(first_survives)]
    points[5] = 3
    expected = [
        first_survives,
        first_survives and keep_weakly,
        False,
        False,
        True,
        False,
    ]

    assert_array_equal(
        moocore.is_nondominated(points, keep_weakly=keep_weakly), expected
    )
    assert_array_equal(
        moocore.filter_dominated(points, keep_weakly=keep_weakly),
        points[expected],
    )


@pytest.mark.parametrize("dim", [2, 3])
@pytest.mark.parametrize("keep_weakly", [False, True])
@pytest.mark.parametrize("pivot_survives", [False, True])
def test_is_nondominated_replaces_pivot(dim, keep_weakly, pivot_survives):
    levels = np.array([5, 5, 4, 6, 4, 2, 2, 2, 4])
    points = np.repeat(levels[:, None], dim, axis=1)
    points[7, :2] = [1, 3]
    if not pivot_survives:
        points[8] = 1
    expected = [False] * 5 + [
        pivot_survives,
        pivot_survives and keep_weakly,
        pivot_survives,
        not pivot_survives,
    ]

    assert_array_equal(
        moocore.is_nondominated(points, keep_weakly=keep_weakly), expected
    )
    assert_array_equal(
        moocore.filter_dominated(points, keep_weakly=keep_weakly),
        points[expected],
    )


def test_is_nondominated(test_datapath):
    X = moocore.get_dataset("input1.dat")
    subset = X[X[:, 2] == 3, :2]
    non_dominated = moocore.is_nondominated(subset)
    assert_array_equal(
        non_dominated,
        [False, False, False, False, True, False, True, True, False, True],
    )

    x = np.array(
        [
            [0, 0, 0, 0],
            [0, 0, 0, 1],
            [0, 0, 1, 1],
            [0, 0, 1, 2],
            [1, 0, 0, 0],
            [10, 20, 0, 0],
            [20, 10, 0, 0],
            [2, 2, 0, 0],
        ]
    )
    x_nondom = x[moocore.is_nondominated(x, maximise=True)]
    expected_x_nondom = np.array([[0, 0, 1, 2], [10, 20, 0, 0], [20, 10, 0, 0]])
    assert_array_equal(x_nondom, expected_x_nondom)
    assert_array_equal(
        moocore.filter_dominated(x, maximise=True), expected_x_nondom
    )
    minmax = np.array([1, 2, 2, 1, 5, 6, 7, 5]).reshape((-1, 2))
    assert_array_equal(
        moocore.filter_dominated(minmax, maximise=[True, False]),
        np.array([[2, 1], [7, 5]]),
    )
    assert_array_equal(
        moocore.filter_dominated(minmax, maximise=[False, True]),
        np.array([[1, 2], [5, 6]]),
    )


def test_epsilon():
    """Same as in R package."""
    ref = np.array([10, 1, 6, 1, 2, 2, 1, 6, 1, 10]).reshape((-1, 2))
    A = np.array([4, 2, 3, 3, 2, 4]).reshape((-1, 2))
    assert_expected(1.0, moocore.epsilon_additive, A, ref)
    assert_expected(2.0, moocore.epsilon_mult, A, ref)
    assert_expected(2.5, moocore.epsilon_mult, A, ref, maximise=True)
    assert_expected(6.0, moocore.epsilon_additive, A, ref, maximise=True)
    assert_expected(1.0, moocore.epsilon_additive, -A, -ref, maximise=True)
    assert_expected(6.0, moocore.epsilon_additive, -A, -ref, maximise=False)
    assert_expected(2.5, moocore.epsilon_mult, A, ref, maximise=[True, False])
    assert_expected(2.5, moocore.epsilon_mult, A, ref, maximise=[False, True])


def test_epsilon_mult_negative_input():
    x = np.array([[-1, 2]])
    y = np.array([[1, 2]])
    with pytest.raises(ValueError, match="larger than 0"):
        moocore.epsilon_mult(x, ref=y)
    with pytest.raises(ValueError, match="larger than 0"):
        moocore.epsilon_mult(y, ref=x)


@pytest.mark.parametrize("dim", range(3, 6))
@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_epsilon_dim(dim, seed):
    rng = np.random.default_rng(seed)
    maximum = 100
    nrows = 25
    A = rng.integers(1, maximum, (nrows, dim))
    B = rng.integers(1, maximum, (nrows, dim))
    logA = np.log(A)
    logB = np.log(B)
    minmax = rng.choice([False, True], dim)
    for maximise in (False, True, minmax):
        mult = moocore.epsilon_mult(A, B, maximise=maximise)
        addi = np.exp(moocore.epsilon_additive(logA, logB, maximise=maximise))
        assert math.isclose(mult, addi), (
            f"{mult} != {addi} for seed {seed} and maximise = {maximise}"
        )


def test_normalise(immutable_call):
    A = np.array(
        [
            [0, 0, 0],
            [5, 3, 1],
            [10, 6, 2],
            [15, 9, 3],
            [20, 12, 4],
            [25, 15, 5],
        ]
    )
    # With default to_range = [0,1] - all columns should have their values normalised to same value
    expected_outcome = np.tile(np.linspace(0, 1, num=6).reshape(6, -1), 3)

    assert_allclose(moocore.normalise(A), expected_outcome)
    assert_allclose(
        moocore.normalise(A, to_range=[0, 10]), 10 * expected_outcome
    )
    expected_with_bounds = np.transpose(
        np.array(
            [
                np.linspace(0, 1, num=6),
                np.linspace(0, 0.6, num=6),
                np.linspace(0, 0.2, num=6),
            ]
        )
    )
    assert_allclose(
        moocore.normalise(A, upper=[25, 25, 25], lower=[0, 0, 0]),
        expected_with_bounds,
    )

    # Check that normalise does not modify the original array.
    A = np.array([[1.0, 2.0], [2.0, 1.0]])
    B = immutable_call(moocore.normalise, A)
    assert_allclose(B, [[0.0, 1.0], [1.0, 0.0]])


@pytest.mark.parametrize(
    "test_name, expected_eaf_name",
    [
        ("input1.dat", "dat1_eaf.txt"),
        ("spherical-250-10-3d.txt.xz", "spherical_eaf.txt.xz"),
        ("uniform-250-10-3d.txt.xz", "uniform_eaf.txt.xz"),
        ("wrots_l10w100_dat.xz", "wrots_l10_eaf.txt.xz"),
        ("wrots_l100w10_dat.xz", "wrots_l100_eaf.txt.xz"),
        ("ALG_1_dat.xz", "ALG_1_dat_eaf.txt.xz"),
    ],
)
def test_eaf(test_datapath, test_name, expected_eaf_name):
    filename = test_datapath(test_name)
    dataset = moocore.read_datasets(filename)
    x = dataset[:, :-1]
    sets = dataset[:, -1]
    eaf_test = moocore.eaf(x, sets=sets)
    eaf_pct_test = moocore.eaf(x, sets=sets, percentiles=[0, 50, 100])
    expected_eaf_result = np.loadtxt(
        test_datapath(f"expected_output/eaf/{expected_eaf_name}")
    )
    expected_eaf_pct_result = np.loadtxt(
        test_datapath(f"expected_output/eaf/pct_{expected_eaf_name}")
    )
    assert eaf_test.shape == expected_eaf_result.shape, (
        f"Shapes of {test_name} and {expected_eaf_name} do not match"
    )
    assert_allclose(
        eaf_test,
        expected_eaf_result,
        err_msg=f"{expected_eaf_name} test failed",
    )
    assert_allclose(
        eaf_pct_test,
        expected_eaf_pct_result,
        err_msg=f"pct_{expected_eaf_name} test failed",
    )


def test_get_dataset_path():
    with pytest.raises(ValueError):
        moocore.get_dataset_path("notavailable")


# def test_eafdiff(test_datapath):
#     diff1 = np.loadtxt(test_datapath("100_diff_points_1.txt"))
#     diff2 = np.loadtxt(test_datapath("100_diff_points_2.txt"))
#     diff = moocore.eaf(diff1, diff2)
#     diff_intervals = moocore.eafdiff(diff1, diff2, intervals=3)

#     expected_diff12 = np.loadtxt(
#         test_datapath("expected_output/eafdiff/points12_get_diff_eaf.txt")
#     )
#     expected_diff12_intervals3 = np.loadtxt(
#         test_datapath("expected_output/eafdiff/int3_points12_get_diff_eaf.txt")
#     )
#     assert np.allclose(diff, expected_diff12)
#     assert np.allclose(diff_intervals, expected_diff12_intervals3)

# FIXME add more tests including intervals


# method="DZ2019-HW" is very slow with dim > 15.
@pytest.mark.parametrize("dim", range(2, 12))
def test_hv_approx(dim):
    x = np.full((1, dim), 0.5)
    ref = np.full(dim, 1.0)
    true_hv = moocore.hypervolume(x, ref=ref)
    appr_hv = moocore.hv_approx(x, ref=ref, method="DZ2019-MC", seed=42)
    # print(f"{dim}: {(true_hv - appr_hv)/true_hv}")
    ## Precision goes down significantly with higher dimensions.
    signif = 3 if dim < 7 else 2
    np.testing.assert_approx_equal(true_hv, appr_hv, significant=signif)

    appr_hv = moocore.hv_approx(x, ref=ref, method="DZ2019-HW")
    # print(f"{dim}: {(true_hv - appr_hv)/true_hv}")
    ## Precision goes down significantly with higher dimensions.
    signif = 4 if dim < 8 else 3 if dim < 10 else 2
    np.testing.assert_approx_equal(true_hv, appr_hv, significant=signif)

    # method="Rphi-FWE+" is the default
    appr_hv = moocore.hv_approx(x, ref=ref)
    print(f"{dim}: {(true_hv - appr_hv) / true_hv}")
    ## Precision goes down significantly with higher dimensions.
    signif = 4 if dim < 8 else 3 if dim < 10 else 2
    np.testing.assert_approx_equal(true_hv, appr_hv, significant=signif)


def test_hv_approx_default_seed():
    x = np.full((1, 5), 0.5)
    ref = np.full(5, 0.0)
    true_hv = moocore.hypervolume(x, ref=ref, maximise=True)
    appr_hv = moocore.hv_approx(
        x, ref=ref, method="DZ2019-MC", seed=None, maximise=True
    )
    ## Precision goes down significantly with higher dimensions.
    signif = 2
    np.testing.assert_approx_equal(true_hv, appr_hv, significant=signif)


@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_hv_approx_seed_reproducibility(seed):
    kwargs = {"ref": 1, "method": "DZ2019-MC", "nsamples": 4096}
    points = [[0.3, 0.4, 0.5]]
    result = moocore.hv_approx(points, seed=seed, **kwargs)
    assert result == moocore.hv_approx(points, seed=seed, **kwargs)
    assert result != moocore.hv_approx(points, seed=seed + 1, **kwargs)


def test_hv_approx_errors():
    with pytest.raises(
        ValueError, match=r".*must be a positive integer value.*"
    ):
        moocore.hv_approx([[0, 0]], [1, 1], method="DZ2019-MC", nsamples="10")

    with pytest.raises(ValueError, match=r".*Unknown method.*"):
        moocore.hv_approx([[0, 0]], [1, 1], method="None")

    assert moocore.hv_approx([[1, 1, 1]], ref=1) == 0


def check_hvc(points, ref):
    hvc = moocore.hv_contributions(points, ref=ref)
    is_nondom = moocore.is_nondominated(points, keep_weakly=True)
    nondom = points[is_nondom, :]
    hv_total = moocore.hypervolume(nondom, ref=ref)
    true_hvc = np.zeros(len(is_nondom))
    true_hvc[is_nondom] = hv_total - np.array(
        [
            moocore.hypervolume(np.delete(nondom, i, axis=0), ref=ref)
            for i in range(len(nondom))
        ]
    )
    assert_allclose(true_hvc, hvc)
    hvc = moocore.hv_contributions(-points, ref=-ref, maximise=True)
    assert_allclose(true_hvc, hvc)


@pytest.mark.parametrize("dim", range(2, 7))
@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_hvc(dim, seed):
    rng = np.random.default_rng(seed)
    maximum = 100
    nrows = 20
    ref = np.full(dim, maximum + 1)
    points = rng.integers(1, maximum, (nrows, dim))
    check_hvc(points, ref)


@pytest.mark.parametrize("dim", range(5, 11))
def test_generate_ndset(dim):
    n = 10
    one = np.ones(n)
    points = moocore.generate_ndset(n, dim, "simplex")
    assert not moocore.any_dominated(points)
    assert_allclose(points.sum(axis=1), one)
    points = moocore.generate_ndset(n, dim, "concave-sphere")
    assert not moocore.any_dominated(points)
    assert_allclose((points**2).sum(axis=1), one)
    points = moocore.generate_ndset(n, dim, "convex-simplex")
    assert not moocore.any_dominated(points)
    assert_allclose(np.sqrt(points).sum(axis=1), one)
    points = moocore.generate_ndset(n, dim, "concave-cliff")
    assert not moocore.any_dominated(points)
    points = moocore.generate_ndset(n, dim, "convex-cliff")
    assert not moocore.any_dominated(points)


def test_generate_sequence_errors():
    with pytest.raises(ValueError, match="unknown"):
        moocore.generate_sequence(5, 2, "unknown")
    with pytest.raises(AttributeError, match="'str' object"):
        moocore.generate_sequence(5, 2, "glas2017", seed="X")


@pytest.mark.parametrize("dim", range(2, 5))
@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_pareto_rank(dim, seed):
    rng = np.random.default_rng(seed)
    nrows = 25
    points = rng.random(size=(nrows, dim))
    ranks = moocore.pareto_rank(points)
    r_max = ranks.max()
    r = 0
    while True:
        nondom = moocore.is_nondominated(points, keep_weakly=True)
        assert_array_equal(ranks == r, nondom)
        if r == r_max:
            break
        points = points[~nondom]
        ranks = ranks[ranks > r]
        r += 1


def test_pareto_rank_dim0_dim1():
    x = np.empty((5, 0))
    assert_array_equal(
        moocore.pareto_rank(x), np.zeros(shape=x.shape[0], dtype=int)
    )
    x = np.arange(5).reshape(-1, 1)
    assert_array_equal(
        moocore.pareto_rank(x), np.array([0, 1, 2, 3, 4], dtype=int)
    )
    x[2] = 1
    assert_array_equal(
        moocore.pareto_rank(x), np.array([0, 1, 1, 2, 3], dtype=int)
    )


def check_nondominated_sorting_fronts(x, expected):
    ranks = moocore.pareto_rank(np.array(x))
    fronts = [(g == ranks) for g in np.unique(ranks)]
    assert len(fronts) == len(expected)
    assert_array_equal(fronts, np.array(expected))


def test_nondominated_sorting_3d():
    three_fronts = [
        [1, 2, 3],
        [3, 1, 2],
        [2, 3, 1],
        [10, 20, 30],
        [30, 10, 20],
        [20, 30, 10],
        [100, 200, 300],
        [300, 100, 200],
        [200, 300, 100],
    ]
    three_fronts_expected = [
        [*(3 * [True]), *(6 * [False])],
        [*(3 * [False]), *(3 * [True]), *(3 * [False])],
        [*(6 * [False]), *(3 * [True])],
    ]

    check_nondominated_sorting_fronts(three_fronts, three_fronts_expected)

    # Should result in one front
    one_front = [[1, 2, 3], [3, 1, 2], [2, 3, 1]]
    one_front_expected = [3 * [True]]
    check_nondominated_sorting_fronts(one_front, one_front_expected)

    # Should result in 5 fronts (one for each solution)
    five_fronts = [[1, 1, 1], [2, 2, 2], [3, 3, 3], [4, 4, 4], [5, 5, 5]]
    five_fronts_expected = [
        [True, False, False, False, False],
        [False, True, False, False, False],
        [False, False, True, False, False],
        [False, False, False, True, False],
        [False, False, False, False, True],
    ]
    check_nondominated_sorting_fronts(five_fronts, five_fronts_expected)


class TestR2Exact:
    """Test exact R2 computation."""

    def test_r2_output(self):
        """Checks the exact R2 calculation produces the correct value for some known simple test cases."""
        # perfect approximation of ideal ref yields 0.0
        r2 = moocore.r2_exact([[0, 0]], [0, 0])
        assert_allclose(r2, 0.0)

        # [1,1] in normalized objective space should yield r2 = 0.75
        r2 = moocore.r2_exact([[2, 2]], [1, 1])
        assert_allclose(r2, 0.75)

        # [[1,0],[0,1]] should yield r2 = 0.25
        r2 = moocore.r2_exact([[0, 1], [1, 0]], [0, 0])
        assert_allclose(r2, 0.25)

        r2 = moocore.r2_exact(
            [[0, 1], [0.2, 0.8], [0.4, 0.6], [0.6, 0.4], [0.8, 0.2], [1, 0]],
            [0, 0],
        )
        assert_allclose(r2, 0.1833333333333333)

        # a closely sampled linear front should yield a value close to 1/6
        x = np.linspace(0, 1, 1000001)
        pf = list(zip(x, (1 - x)))
        r2 = moocore.r2_exact(pf, ref=[0, 0])
        assert_allclose(r2, 1 / 6, atol=1e-6)

    def test_r2_from_doc(self):
        """Checks that the exact R2 examples from the documentation work as expected."""
        dat = np.array([[5, 5], [4, 6], [2, 7], [7, 4]])
        r2 = moocore.r2_exact(dat, ref=[0, 0])
        assert_allclose(r2, 2.5941919191919194)

        r2 = moocore.r2_exact(dat, ref=[10, 10], maximise=True)
        assert_allclose(r2, 2.5196969696969695)

        dat = moocore.get_dataset("input1.dat")[:, :-1]
        r2 = moocore.r2_exact(dat, ref=[0, 0])

        assert_allclose(r2, 0.33360768789505657)

        dat = moocore.filter_dominated(dat)
        moocore.r2_exact(dat, ref=[10, 10])

        assert_allclose(r2, 0.33360768789505657)


@pytest.mark.parametrize(
    ("dist", "mu"),
    [("uniform", None), ("exponential", 0.2), ("point", [2.9, 0.9])],
)
@pytest.mark.parametrize("seed", [random.randint(0, 2**31)])
def test_whv_hype_seed_reproducibility(dist, mu, seed):
    kwargs = {"ref": 4, "ideal": 1, "dist": dist, "mu": mu}
    x = [[2, 2]]
    result = moocore.whv_hype(x, seed=seed, **kwargs)
    assert result == moocore.whv_hype(x, seed=seed, **kwargs)
    ## This one fails sometimes, try again when we have PCG64
    # assert result != moocore.whv_hype(x, seed=seed + 1, **kwargs)


def test_whv_hype_errors():
    """Check error handling of whv_hype()."""
    with pytest.raises(TypeError, match=r"real number"):
        moocore.whv_hype(
            [[2, 2]], ref=4, ideal=1, dist="exponential", mu=[2.9, 0.9]
        )
    with pytest.raises(NotImplementedError, match=r"Only 2D"):
        moocore.whv_hype([[2, 2, 2]], ref=4, ideal=1)
    with pytest.raises(ValueError, match=r"Unknown value of dist"):
        moocore.whv_hype([[2, 2]], ref=4, ideal=1, dist="unif")
