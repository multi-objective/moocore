"""Hypervolume Approximation Benchmarks
=======================================

This example benchmarks the methods for approximating the hypervolume in
``moocore`` against other implementations.

"""

import pathlib
import timeit  # time_hv_exact

import matplotlib.pyplot as plt
import numpy as np
from bench import (
    Bench,
    get_range,
    read_datasets_and_filter_dominated,
    timeit_template_return_1_value,  # time_hv_exact
)

import moocore

# See https://github.com/multi-objective/testsuite/tree/main/data
path_to_data = "../../testsuite/data/"
assert pathlib.Path(path_to_data).expanduser().exists()

files = {
    "DTLZLinearShape.6d": {
        "file": "DTLZLinearShape.6d.front.700pts.10.xz",
        "ref": 1,
        "range": (100, 1000, 100),
    },
    "DTLZSphereShape.6d": {
        "file": "DTLZSphereShape.6d.front.500pts.10.xz",
        "ref": 1.1,
        "range": (100, 1000, 100),
    },
    "ran.6d": {
        "file": "ran.800pts.6d.10",
        "ref": 10,
        "range": (100, 1000, 100),
    },
    "ran.9d": {
        "file": "ran.80pts.9d.10",
        "ref": 10,
        "range": (50, 150, 10),
    },
    "DTLZLinearShape.9d": {
        "file": "DTLZLinearShape.9d.front.60pts.10",
        "ref": 1,
        "range": (50, 150, 10),
    },
    "DTLZSphereShape.10d": {
        "file": "DTLZSphereShape.10d.front.150pts.10",
        "ref": 1,
        "range": (50, 150, 10),
    },
}


def relerror(true, approx):
    return abs(true - approx) / true


def time_hv_exact(name, maxrow, z, ref):
    tmp_template = timeit.template
    timeit.template = timeit_template_return_1_value
    duration, exact = timeit.Timer(
        lambda: moocore.hypervolume(z, ref=ref)
    ).timeit(number=1)
    timeit.template = tmp_template
    print(f"{name}:{maxrow}:exact:{duration}")
    return exact


title = "HV approximation"
file_prefix = "hvapprox"

print(f"Running benchmark: {title}")
names = files.keys()
for name in names:
    x = read_datasets_and_filter_dominated(path_to_data + files[name]["file"])
    ref = np.full(x.shape[1], files[name]["ref"], dtype=float)
    n = get_range(len(x), *files[name]["range"])

    def setup(z):
        return {"z": z, "exact": time_hv_exact(name, len(z), z, ref)}  # noqa: B023

    benchmarks = {
        "moocore DZ2019-MC": lambda z, exact: relerror(
            exact,
            moocore.hv_approx(z, ref=ref, method="DZ2019-MC"),  # noqa: B023
        ),
        "moocore DZ2019-HW": lambda z, exact: relerror(
            exact,
            moocore.hv_approx(z, ref=ref, method="DZ2019-HW"),  # noqa: B023
        ),
        "moocore Rphi-FWE+": lambda z, exact: relerror(
            exact,
            moocore.hv_approx(z, ref=ref, method="Rphi-FWE+"),  # noqa: B023
        ),
    }
    bench = Bench(
        name=name,
        n=n,
        setup=setup,
        bench=benchmarks,
        report_values="HV Relative Error",
    )
    bench(lambda n: x[:n, :])  # noqa: B023
    bench.plots(file_prefix=file_prefix, title=title)

if "__file__" not in globals():  # Running interactively.
    plt.show()
