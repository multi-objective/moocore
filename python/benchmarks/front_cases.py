"""Generated fronts shared by the comparison and CodSpeed benchmarks."""

import numpy as np

import moocore

HYPERVOLUME_FRONTS = {
    "concave-cliff-3d": (2000, 3, "concave-cliff", 42),
    "concave-cliff-4d": (1200, 4, "concave-cliff", 42),
    "concave-cliff-5d": (600, 5, "concave-cliff", 42),
    "concave-cliff-6d": (500, 6, "concave-cliff", 42),
}

NONDOMINANCE_FRONTS = {
    "sphere-4d": (25_000, 4, "sphere", 42),
    "convex-4d": (25_000, 4, "convex-sphere", 42),
    "sphere-5d": (20_000, 5, "sphere", 42),
}


def generate_front(case):
    n, d, method, seed = case
    return moocore.generate_ndset(n, d, method=method, seed=seed)


def nondominated_indices(points):
    return np.flatnonzero(
        moocore.is_nondominated(points, maximise=True, keep_weakly=True)
    )
