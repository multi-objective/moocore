"""CodSpeed benchmarks for the core algorithms of moocore.

Run with ``pytest benchmarks/codspeed --codspeed`` from the ``python/``
directory. The input data is generated with fixed seeds, so every run measures
the same work.
"""

import numpy as np
import pytest

import moocore


def ndset(n, d, method="sphere", seed=42):
    return moocore.generate_ndset(n, d, method=method, seed=seed)


def sequence(n, d, method="cube", seed=42, **kwargs):
    return moocore.generate_sequence(n, d, method=method, seed=seed, **kwargs)


# Hypervolume: each dimension uses a different algorithm in the C code.
HV_CASES = {
    "2d-sphere-10000": ndset(10_000, 2),
    "3d-sphere-2000": ndset(2000, 3),
    "3d-cliff-2000": ndset(2000, 3, method="concave-cliff"),
    "4d-sphere-500": ndset(500, 4),
    "4d-cliff-500": ndset(500, 4, method="concave-cliff"),
    "5d-simplex-200": ndset(200, 5, method="simplex"),
    "6d-sphere-100": ndset(100, 6),
}


@pytest.mark.parametrize("name", HV_CASES)
def test_hypervolume(benchmark, name):
    x = HV_CASES[name]
    ref = np.full(x.shape[1], 1.1)
    benchmark(moocore.hypervolume, x, ref=ref)


HVC_CASES = {
    "2d-sphere-5000": ndset(5000, 2),
    "3d-sphere-1000": ndset(1000, 3),
    "4d-sphere-200": ndset(200, 4),
}


@pytest.mark.parametrize("name", HVC_CASES)
def test_hv_contributions(benchmark, name):
    x = HVC_CASES[name]
    ref = np.full(x.shape[1], 1.1)
    benchmark(moocore.hv_contributions, x, ref=ref)


@pytest.mark.parametrize("method", ["DZ2019-HW", "DZ2019-MC", "Rphi-FWE+"])
def test_hv_approx(benchmark, method):
    x = ndset(100, 6)
    ref = np.full(6, 1.1)
    benchmark(
        moocore.hv_approx, x, ref=ref, nsamples=2**13, seed=42, method=method
    )


# Dominance filtering: 2D and 3D have dedicated algorithms, higher dimensions
# use a generic one.
NDOM_CASES = {
    "2d-cube-20000": sequence(20_000, 2),
    "3d-cube-10000": sequence(10_000, 3),
    "3d-sphere-5000": sequence(5000, 3, method="sphere", r_min=0.5),
    "4d-sphere-2000": sequence(2000, 4, method="sphere", r_min=0.5),
    "10d-cube-1000": sequence(1000, 10),
}


@pytest.mark.parametrize("name", NDOM_CASES)
def test_is_nondominated(benchmark, name):
    benchmark(moocore.is_nondominated, NDOM_CASES[name])


@pytest.mark.parametrize("name", NDOM_CASES)
def test_pareto_rank(benchmark, name):
    benchmark(moocore.pareto_rank, NDOM_CASES[name])


ARCHIVE_CASES = {
    "2d-cube-5000": sequence(5000, 2),
    "3d-sphere-2000": sequence(2000, 3, method="sphere", r_min=0.5),
    "5d-sphere-1000": sequence(1000, 5, method="sphere", r_min=0.5),
}


@pytest.mark.parametrize("name", ARCHIVE_CASES)
def test_unbounded_archive_add_many(benchmark, name):
    x = ARCHIVE_CASES[name]

    def run():
        archive = moocore.UnboundedArchive(x.shape[1])
        archive.add_many(x)
        return archive

    benchmark(run)


# Unary quality indicators against a reference set.
INDICATOR_POINTS = ndset(1000, 3, seed=1)
INDICATOR_REF = ndset(1000, 3, method="simplex", seed=2)


@pytest.mark.parametrize(
    "indicator",
    [
        moocore.igd,
        moocore.igd_plus,
        moocore.avg_hausdorff_dist,
        moocore.epsilon_additive,
        moocore.epsilon_mult,
    ],
    ids=lambda f: f.__name__,
)
def test_indicator(benchmark, indicator):
    benchmark(indicator, INDICATOR_POINTS, ref=INDICATOR_REF)


def test_r2_exact_2d(benchmark):
    x = ndset(5000, 2)
    benchmark(moocore.r2_exact, x, ref=np.zeros(2))


def test_whv_hype(benchmark):
    x = ndset(100, 2)
    benchmark(
        moocore.whv_hype,
        x,
        ref=np.full(2, 1.1),
        ideal=np.zeros(2),
        nsamples=20_000,
        seed=42,
    )


def _eaf_input(n_sets, n_points, d):
    rng = np.random.default_rng(42)
    sets = [
        np.column_stack(
            (
                ndset(n_points, d, method="sphere", seed=rng),
                np.full(n_points, i),
            )
        )
        for i in range(n_sets)
    ]
    return np.vstack(sets)


EAF_2D = _eaf_input(10, 200, 2)
EAF_3D = _eaf_input(10, 50, 3)


def test_eaf_2d(benchmark):
    benchmark(moocore.eaf, EAF_2D[:, :-1], sets=EAF_2D[:, -1])


def test_eaf_3d(benchmark):
    benchmark(moocore.eaf, EAF_3D[:, :-1], sets=EAF_3D[:, -1])


def test_eafdiff_2d(benchmark):
    half = EAF_2D[:, -1] < 5
    x = EAF_2D[half]
    y = EAF_2D[~half]
    y[:, -1] -= 5
    benchmark(moocore.eafdiff, x, y)
