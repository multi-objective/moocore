"""CodSpeed benchmarks for the core algorithms of moocore.

Run with ``pytest benchmarks/codspeed --codspeed`` from the ``python/``
directory. Testcases use ``{dim}d-{method}-{size}`` strings.
Arrays are generated per test, outside the measured callable, with fixed seeds.
In this suite, ``sphere`` always means a mutually nondominated set.
"""

import re

import numpy as np
import pytest

import moocore

SEED = 42

# All other methods are handled by generate_ndset, including "sphere".
SEQUENCE_METHODS = {
    "cube",
    "each-dominates-next",
    "each-dominates-previous",
    "glas2017",
}


def ndset(n, dim, method, seed=SEED):
    """Generate a reproducible nondominated set."""
    return moocore.generate_ndset(n, dim, method=method, seed=seed)


def sequence(n, dim, method, seed=SEED, **kwargs):
    """Generate a reproducible sequence, forwarding generator options."""
    return moocore.generate_sequence(n, dim, method=method, seed=seed, **kwargs)


def _parse_testcase(testcase):
    """Parse a testcase specification, allowing hyphens in method names."""
    match = re.fullmatch(r"([1-9][0-9]*)d-(.+)-([1-9][0-9]*)", testcase)
    if match is None:
        raise ValueError(
            f"Invalid dataset testcase {testcase!r}; expected "
            "'{dim}d-{method}-{size}' with positive dimensions and size"
        )
    dim, method, size = match.groups()
    return int(size), int(dim), method


def dataset(testcase, *, seed=SEED):
    """Generate a fresh dataset from a testcase string; never cache arrays.

    Sequence-only methods use ``sequence()``; all other methods, including
    ``sphere``, use ``ndset()``. Unknown methods are rejected by moocore.
    Passing a Generator as ``seed`` advances its state between calls.
    """
    size, dim, method = _parse_testcase(testcase)
    if method == "sphere-duplicates":
        if size < 4 or size % 2:
            raise ValueError("sphere-duplicates needs an even size >= 4")
        # Duplicate each row, including a final strictly dominated point.
        points = ndset(size // 2, dim, "sphere", seed=seed)
        points[-1] = 1.0
        return np.repeat(points, 2, axis=0)
    if method == "concave-cliff-revcols":
        # Place the odd, unstructured coordinate on Kung's first axis.
        points = ndset(size, dim, "concave-cliff", seed=seed)
        return points[:, ::-1].copy()
    generate = sequence if method in SEQUENCE_METHODS else ndset
    return generate(size, dim, method, seed=seed)


def _hv_testcases(sizes):
    """Build string testcases shared by the exact hypervolume benchmarks."""
    return [
        f"{dim}d-{method}-{size}"
        for dim, size in sizes.items()
        for method in ("sphere", "concave-cliff", "simplex")
        if not (dim == 2 and method == "concave-cliff")
    ]


# Each dimension uses a different algorithm in the C code.
HV_TESTCASES = [
    *_hv_testcases({2: 10_000, 3: 2000, 4: 1000, 5: 300}),
    "5d-sphere-12",  # Inclusion-exclusion, below the recursive-HV cutoff.
    "6d-sphere-100",  # Enter hv_recursive(), beyond the 5D base path.
    "7d-concave-cliff-50",  # Adversarial projections and deeper recursion.
    "8d-concave-cliff-40",
]


@pytest.mark.parametrize("testcase", HV_TESTCASES)
def test_hypervolume(benchmark, testcase):
    x = dataset(testcase)
    ref = np.full(x.shape[1], 1.1)
    benchmark(moocore.hypervolume, x, ref=ref)


HVC_TESTCASES = _hv_testcases({2: 2000, 3: 1000, 4: 200, 5: 100})


@pytest.mark.parametrize(
    ("testcase", "ignore_dominated"),
    [pytest.param(testcase, True, id=testcase) for testcase in HVC_TESTCASES]
    + [pytest.param("2d-cube-256", False, id="2d-cube-256-include-dominated")],
)
def test_hv_contributions(benchmark, testcase, ignore_dominated):
    x = dataset(testcase)
    ref = np.full(x.shape[1], 1.1)
    benchmark(
        moocore.hv_contributions,
        x,
        ref=ref,
        ignore_dominated=ignore_dominated,
    )


@pytest.mark.parametrize("method", ["DZ2019-HW", "DZ2019-MC", "Rphi-FWE+"])
def test_hv_approx(benchmark, method):
    x = dataset("6d-sphere-100")
    ref = np.full(x.shape[1], 1.1)
    benchmark(
        moocore.hv_approx, x, ref=ref, nsamples=2**13, seed=SEED, method=method
    )


# Dominance filtering: 2D and 3D have dedicated algorithms, higher dimensions
# use a generic one. Cube testcases contain dominated points; sphere testcases do not.
NDOM_TESTCASES = [
    "2d-cube-20000",
    "2d-sphere-10000",
    "2d-each-dominates-next-10000",
    "2d-each-dominates-previous-10000",
    "3d-cube-10000",
    "3d-sphere-5000",
    "3d-each-dominates-next-5000",
    "3d-each-dominates-previous-5000",
    "4d-cube-4000",
    "4d-sphere-2000",
    "10d-cube-1000",
]


@pytest.mark.parametrize("maximise", (True, False))
@pytest.mark.parametrize("testcase", NDOM_TESTCASES)
def test_is_nondominated(benchmark, testcase, maximise):
    x = dataset(testcase)
    benchmark(
        moocore.is_nondominated,
        x,
        maximise=maximise,
        keep_weakly=False,
    )


@pytest.mark.parametrize("keep_weakly", (True, False))
@pytest.mark.parametrize(
    "testcase",
    [
        "2d-sphere-duplicates-2000",  # Specialized 2D sweep.
        "3d-sphere-duplicates-2000",  # Specialized 3D sweep.
        "10d-sphere-duplicates-16",  # Brute-force dispatch.
        "10d-sphere-duplicates-1000",  # Kung recursion.
    ],
)
def test_is_nondominated_duplicates(benchmark, testcase, keep_weakly):
    x = dataset(testcase)
    mask = benchmark(moocore.is_nondominated, x, keep_weakly=keep_weakly)
    expected = np.ones(len(x), dtype=bool)
    expected[-2:] = False  # Dominated copies are rejected in both modes.
    if not keep_weakly:
        expected[1::2] = False  # Retain the first row of each other pair.
    np.testing.assert_array_equal(mask, expected)


def test_is_nondominated_mixed(benchmark):
    x = dataset("10d-cube-16")  # Public brute-force path.
    benchmark(moocore.is_nondominated, x, maximise=np.tile([False, True], 5))


@pytest.mark.parametrize(
    "testcase", ["5d-concave-cliff-revcols-2000", "10d-sphere-1000"]
)
def test_is_nondominated_stress(benchmark, testcase):
    x = dataset(testcase)
    mask = benchmark(moocore.is_nondominated, x)
    assert mask.all()  # No points can be filtered out.


@pytest.mark.parametrize("testcase", NDOM_TESTCASES)
def test_any_dominated(benchmark, testcase):
    x = dataset(testcase)
    benchmark(moocore.any_dominated, x)


def test_any_dominated_late(benchmark):
    x = dataset("4d-sphere-512")
    x[-1] = 1.0  # Every point in the nondominated prefix dominates this row.
    found = benchmark(moocore.any_dominated, x)
    assert found


def test_any_dominated_mixed(benchmark):
    x = dataset("2d-cube-16")  # Small, so argument parsing is measurable.
    benchmark(moocore.any_dominated, x, maximise=[False, True])


@pytest.mark.parametrize(
    "testcase",
    [
        *NDOM_TESTCASES,
        "4d-each-dominates-previous-512",  # Maximum front count: one per point.
        "3d-concave-cliff-5000",  # Large retained 2D frontier in the 3D sweep.
    ],
)
def test_pareto_rank(benchmark, testcase):
    x = dataset(testcase)
    ranks = benchmark(moocore.pareto_rank, x)
    if "each-dominates-previous" in testcase:
        np.testing.assert_array_equal(ranks, np.arange(len(x) - 1, -1, -1))
    elif "concave-cliff" in testcase:
        assert not ranks.any()


def _build_archive(archive_type, points):
    # Every measured invocation starts empty. add_many() would prefilter data
    # and repeat the dominance and insertion kernels measured elsewhere.
    archive = archive_type(points.shape[1])
    for point in points:
        archive.add(point)
    return archive


ARCHIVE_TESTCASES = [
    "2d-cube-5000",
    "2d-sphere-5000",
    "3d-cube-2000",
    "3d-sphere-2000",
    "5d-cube-1000",
    "5d-sphere-1000",
]


@pytest.mark.parametrize("testcase", ARCHIVE_TESTCASES)
def test_unbounded_archive_add(benchmark, testcase):
    x = dataset(testcase)
    benchmark(_build_archive, moocore.UnboundedArchive, x)


NDSORTED_TESTCASES = ["2d-cube-2000", "3d-cube-1000"]


@pytest.mark.parametrize("testcase", NDSORTED_TESTCASES)
def test_ndsorted_archive_add(benchmark, testcase):
    x = dataset(testcase)
    archive = benchmark(_build_archive, moocore.NDSortedArchive, x)
    assert len(archive) == len(x)
    assert len(archive.fronts_total_sizes()) > 1


@pytest.mark.parametrize(
    "indicator",
    [
        moocore.igd,
        moocore.igd_plus,
        # avg_hausdorff_dist(p=1) repeats the IGD kernel in both directions.
        moocore.epsilon_additive,
        moocore.epsilon_mult,
    ],
    ids=lambda f: f.__name__,
)
def test_indicator(benchmark, indicator):
    x = dataset("3d-sphere-1000")
    ref = dataset("3d-simplex-1000")
    benchmark(indicator, x, ref=ref)


def test_r2_exact_2d(benchmark):
    x = dataset("2d-sphere-5000")
    ref = np.zeros(x.shape[1])
    benchmark(moocore.r2_exact, x, ref=ref)


@pytest.mark.parametrize(
    ("dist", "mu"),
    [("uniform", None), ("exponential", 0.2), ("point", (0.5, 0.5))],
    ids=["uniform", "exponential", "point"],
)
def test_whv_hype(benchmark, dist, mu):
    x = dataset("2d-sphere-100")
    ref = np.full(x.shape[1], 1.1)
    ideal = np.zeros(x.shape[1])
    benchmark(
        moocore.whv_hype,
        x,
        ref=ref,
        ideal=ideal,
        nsamples=20_000,
        seed=SEED,
        dist=dist,
        mu=mu,
    )


def test_whv_rect(benchmark):
    x = dataset("2d-sphere-1000")
    ref = np.full(2, 1.1)
    edges = np.linspace(0.0, 1.1, 5)
    rectangles = np.array(
        [
            (edges[i], edges[j], edges[i + 1], edges[j + 1], 1.0)
            for i in range(4)
            for j in range(4)
        ]
    )
    value = benchmark(moocore.whv_rect, x, rectangles=rectangles, ref=ref)
    # Unit-weight tiles cover the reference region, so ordinary HV is equal.
    np.testing.assert_allclose(value, moocore.hypervolume(x, ref=ref))


def _eaf_input(testcase, n_sets=10):
    """Preallocate combined input, with sets in consecutive row blocks."""
    n_points, dim, _ = _parse_testcase(testcase)
    rng = np.random.default_rng(SEED)
    data = np.empty((n_sets * n_points, dim + 1))
    for i in range(n_sets):
        rows = slice(i * n_points, (i + 1) * n_points)
        data[rows, :-1] = dataset(testcase, seed=rng)
        data[rows, -1] = i
    return data


def test_eaf_2d(benchmark):
    x = _eaf_input("2d-sphere-200")
    benchmark(moocore.eaf, x[:, :-1], sets=x[:, -1])


def test_eaf_3d(benchmark):
    x = _eaf_input("3d-sphere-50")
    benchmark(moocore.eaf, x[:, :-1], sets=x[:, -1])


@pytest.mark.parametrize(
    "rectangles", (False, True), ids=["points", "rectangles"]
)
def test_eafdiff_2d(benchmark, rectangles):
    sets_per_group = 5
    data = _eaf_input("2d-sphere-200", n_sets=2 * sets_per_group)
    # Each set occupies a consecutive block of rows, so slices avoid copies.
    split = data.shape[0] // 2
    x = data[:split]
    y = data[split:]
    y[:, -1] -= sets_per_group
    result = benchmark(moocore.eafdiff, x, y, rectangles=rectangles)
    assert result.shape[1] == (5 if rectangles else 3)
