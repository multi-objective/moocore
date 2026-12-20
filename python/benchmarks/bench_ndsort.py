"""Dominance Filtering Benchmarks
==============================

This example benchmarks the hypervolume implementation in ``moocore`` against other implementations.

"""

import itertools

import matplotlib.pyplot as plt
import numpy as np
from bench import Bench, check_array_equal, get_geomrange
from desdeo.tools.non_dominated_sorting import (
    fast_non_dominated_sort as desdeo_nds,
)
from paretoset import paretorank as paretoset_paretorank
from pygmo import fast_non_dominated_sorting as pygmo_nds

import moocore

## It cannot be installed: https://github.com/esa/pygmo2/issues/152
# from pygmo import pareto_dominance as pg_pareto_dominance

datasets = {
    "hypercube-uniform": lambda max_size, n_obj, rng: moocore.generate_sequence(
        max_size, n_obj, method="cube", seed=rng
    ),
    "each-dominates-next": lambda max_size, n_obj, rng: (
        moocore.generate_sequence(
            max_size, n_obj, method="each-dominates-next", seed=rng
        )
    ),
    ## This one is too slow
    # "each-dominates-previous": lambda max_size, n_obj, rng: (
    #     moocore.generate_sequence(
    #         max_size, n_obj, method="each-dominates-previous", seed=rng
    #     )
    # ),
    "within-concave-sphere": lambda max_size, n_obj, rng: (
        moocore.generate_sequence(
            max_size, n_obj, method="sphere", r_min=0.5, seed=rng
        )
    ),
    "glas2017,c=1": lambda max_size, n_obj, rng: moocore.generate_sequence(
        max_size, n_obj, method="glas2017", c_value=1, seed=rng
    ),
}
# ranges are the (start, stop, num) parameters for np.geomspace()
ranges = {
    2: (10, 10_000, 10),
    3: (10, 10_000, 10),
    4: (10, 10_000, 10),
    10: (10, 10_000, 10),
}

rng = np.random.default_rng(42)

title = "pareto_rank()"
file_prefix = "ndsort"

print(f"# Running benchmark: {title}")
names = datasets.keys()
n_objs = list(ranges)
for n_obj, name in itertools.product(n_objs, names):
    max_size = ranges[n_obj][1]
    x = datasets[name](max_size, n_obj, rng)
    n = get_geomrange(len(x), *ranges[n_obj])

    bench = Bench(
        name=f"{name}-{n_obj}d",
        n=n,
        bench={
            "moocore": lambda z: moocore.pareto_rank(z),
            "paretoset": lambda z: paretoset_paretorank(z, use_numba=True) - 1,
            "desdeo": lambda z: desdeo_nds(z).argmax(axis=0),
            "pygmo": lambda z: pygmo_nds(z)[3],
        },
        check=check_array_equal,
    )

    bench(lambda n: x[:n, :])  # noqa: B023
    bench.plots(file_prefix=file_prefix, title=title, log="xy")

if "__file__" not in globals():  # Running interactively.
    plt.show()
