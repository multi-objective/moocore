"""Dominance Filtering Benchmarks
==============================

This example benchmarks the hypervolume implementation in ``moocore`` against other implementations.

"""

import time

import matplotlib.pyplot as plt
import numpy as np
import torch
from bench import Bench, check_float_vector, get_geomrange
from botorch.utils.multi_objective.pareto import (
    is_non_dominated as botorch_is_nondominated,
)
from desdeo.tools.non_dominated_sorting import (
    non_dominated as desdeo_is_nondominated,
)
from fast_pareto import is_pareto_front as fast_pareto_is_pf
from optuna.study._multi_objective import _is_pareto_front as optuna_is_pf

## paretobench is always slower than botorch, too slow for benchmarking.
# import paretobench
from paretoset import paretoset
from patatune.util import get_dominated as patatune_get_dominated

import moocore

# See https://github.com/multi-objective/testsuite/tree/main/data
files = {
    # range are the (start, stop, num) parameters for np.geomspace()
    "test2D-200k": {"file": "test2D-200k.inp.xz", "range": (100, 50_000, 10)},
    "cube-2d": {"sequence": (2, "cube"), "range": (100, 50_000, 10)},
    "dominates-prev-2d": {
        "sequence": (2, "each-dominates-previous"),
        "range": (100, 50_000, 10),
    },
    "dominates-next-2d": {
        "sequence": (2, "each-dominates-next"),
        "range": (100, 50_000, 10),
    },
    "ran3d-40k": {"file": "ran.40000pts.3d.1.xz", "range": (100, 30_000, 10)},
    "concave-cliff-3d": {
        "ndset": (3, "concave-cliff"),
        "range": (100, 30_000, 10),
    },
    "cube-3d": {"sequence": (3, "cube"), "range": (100, 40_000, 10)},
    "dominates-prev-3d": {
        "sequence": (3, "each-dominates-previous"),
        "range": (100, 40_000, 10),
    },
    "dominates-next-3d": {
        "sequence": (3, "each-dominates-next"),
        "range": (100, 40_000, 10),
    },
    "sphere-4d": {"ndset": (4, "sphere"), "range": (100, 20_000, 10)},
    "concave-cliff-4d": {
        "ndset": (4, "concave-cliff"),
        "range": (100, 20_000, 10),
    },
    "sphere-5d": {"ndset": (5, "sphere"), "range": (100, 10_000, 10)},
    "rmnk-10d": {
        "file": "rmnk_0.0_10_16_1_0_ref.txt.xz",
        "range": (100, 20_000, 10),
    },
}


def bool2pos(x):
    return np.nonzero(np.asarray(x))[0]


def get_dataset(name):
    kwargs = {}
    seed = 42
    n = files[name]["range"][1]
    if "ndset" in files[name]:
        d, method = files[name]["ndset"]
        return moocore.generate_ndset(n, d, method=method, seed=seed, **kwargs)
    if "sequence" in files[name]:
        d, method = files[name]["sequence"]
        if name.startswith("cube-rep"):
            rep = int(name.removeprefix("cube-rep").split("-")[0])
            kwargs["n_rep"] = int(n)
            n = n // rep
        return moocore.generate_sequence(
            n, d, method=method, seed=seed, **kwargs
        )
    if "file" in files[name]:
        return moocore.get_dataset(files[name]["file"])[:, :-1]
    return None


# Exclude the conversion to torch from the timing.
setup = {"botorch": lambda z: torch.from_numpy(np.ascontiguousarray(z))}

start_time = time.time()
title = "is_non_dominated(keep_weakly=True)"
file_prefix = "wndom"

print(f"Running benchmark: {title}")
names = files.keys()
for name in names:
    x = get_dataset(name)
    dim = x.shape[1]
    n = get_geomrange(len(x), *files[name]["range"])

    benchmarks = {
        "moocore": lambda z: bool2pos(
            moocore.is_nondominated(z, maximise=True, keep_weakly=True)
        ),
        "botorch": lambda z: bool2pos(
            botorch_is_nondominated(z, deduplicate=False)
        ),
        "paretoset (numba)": lambda z: bool2pos(
            paretoset(
                z, sense=z.shape[1] * ["max"], distinct=False, use_numba=True
            )
        ),
        "desdeo": lambda z: bool2pos(desdeo_is_nondominated(-z)),
        "fast_pareto": lambda z: bool2pos(
            fast_pareto_is_pf(-z, assume_unique_lexsorted=False)
        ),
        "optuna": lambda z: bool2pos(
            optuna_is_pf(-z, assume_unique_lexsorted=False)
        ),
        "patatune (numba)": lambda z: bool2pos(
            np.logical_not(patatune_get_dominated(-z, 0))
        ),
    }

    bench = Bench(
        name=name,
        n=n,
        setup=setup,
        bench=benchmarks,
        check=check_float_vector,
        max_time=1,
    )

    bench(lambda n: x[:n, :])  # noqa: B023
    bench.plots(file_prefix=file_prefix, title=title, log="xy")


title = "is_non_dominated(keep_weakly=False)"
file_prefix = "ndom"

print(f"Running benchmark: {title}")
names = files.keys()
for name in names:
    x = get_dataset(name)
    dim = x.shape[1]
    # Deduplicate so that we can benchmark packages that do not remove duplicates.
    x = np.unique(x, axis=0)
    n = get_geomrange(len(x), *files[name]["range"])

    benchmarks = {
        "moocore": lambda z: bool2pos(
            moocore.is_nondominated(z, maximise=True, keep_weakly=False)
        ),
        "botorch": lambda z: bool2pos(
            botorch_is_nondominated(z, deduplicate=True)
        ),
        "paretoset (numba)": lambda z: bool2pos(
            paretoset(
                z, sense=z.shape[1] * ["max"], distinct=True, use_numba=True
            )
        ),
        "desdeo": lambda z: bool2pos(desdeo_is_nondominated(-z)),
        "fast_pareto": lambda z: bool2pos(
            fast_pareto_is_pf(-z, assume_unique_lexsorted=False)
        ),
        "optuna": lambda z: bool2pos(
            optuna_is_pf(-z, assume_unique_lexsorted=False)
        ),
        "patatune (numba)": lambda z: bool2pos(
            np.logical_not(patatune_get_dominated(-z, 0))
        ),
        ## paretobench only supports deduplication.
        # "paretobench": lambda z: bool2pos(paretobench.Population(f=-z).get_nondominated_indices()),
    }

    bench = Bench(
        name=name,
        n=n,
        setup=setup,
        bench=benchmarks,
        check=check_float_vector,
        max_time=1,
    )

    bench(lambda n: x[:n, :])  # noqa: B023
    bench.plots(file_prefix=file_prefix, title=title, log="xy")

elapsed_time = time.time() - start_time
print(f"Total running time of the benchmark: {int(elapsed_time)}s")

if plt.isinteractive():
    plt.show()
