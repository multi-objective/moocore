"""Hypervolume Computation Benchmarks
=======================================

This example benchmarks the hypervolume implementation in ``moocore`` against other implementations.

"""

import pathlib

import matplotlib.pyplot as plt
import numpy as np
from bench import Bench, check_float_values, read_data
from jmetal.core.quality_indicator import EpsilonIndicator as jmetal_EPS

import moocore

path_to_data = "../../testsuite/data/"
if not pathlib.Path(path_to_data).expanduser().exists():
    path_to_data = (
        "https://github.com/multi-objective/testsuite/raw/refs/heads/main/data/"
    )

files = {
    "rmnk_10D_random_search": (
        path_to_data + "rmnk_0.0_10_16_1_0_random_search_1.txt.xz",
        path_to_data + "rmnk_0.0_10_16_1_0_ref.txt.xz",
    ),
}

title = "eps+ computation"
file_prefix = "eps"

print(f"Running benchmark: {title}")
names = files.keys()
for name in names:
    x = read_data(files[name][0])
    ref = read_data(files[name][1])
    n = np.arange(10, min(len(x), 100) + 1, 10)

    bench = Bench(
        name=name,
        n=n,
        bench={
            "moocore": lambda z: moocore.epsilon_additive(
                z,
                ref=ref,  # noqa: B023
            ),
            "jMetalPy": jmetal_EPS(ref).compute,
        },
        check=check_float_values,
    )

    bench(lambda n: x[:n, :])  # noqa: B023
    bench.plots(file_prefix=file_prefix, title=title)

if "__file__" not in globals():  # Running interactively.
    plt.show()
