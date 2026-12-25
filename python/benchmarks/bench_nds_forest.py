import itertools
import time

import matplotlib.pyplot as plt
import numpy as np
from bench import Bench

import moocore

datasets = [
    "hypercube-uniform",
    "hypercube-uniform-rep4",
    "each-dominates-next",
    "each-dominates-previous",
    "hypercube-ndsort=1",
    "hypercube-ndsort=-1",
    "glas2017,c=0.5",
    "glas2017,c=1.5",
]


def generate_dataset(dataset, max_size, n_obj, rng):
    kwargs = {}

    if dataset.startswith("hypercube-"):
        method = "cube"
        variant = dataset.removeprefix("hypercube-")

        if variant == "uniform":
            pass
        elif variant.startswith("uniform-rep"):
            rep = int(variant.removeprefix("uniform-rep"))
            kwargs["n_rep"] = max_size
            max_size //= rep
        elif variant.startswith("ndsort="):
            kwargs["ndsort"] = int(variant.removeprefix("ndsort="))
        else:
            raise ValueError(f"Unknown hypercube variant: {variant!r}")

    elif dataset in ("each-dominates-next", "each-dominates-previous"):
        method = dataset

    elif dataset == "within-concave-sphere":
        method = "sphere"
        kwargs["r_min"] = 0.5

    elif dataset.startswith("glas2017,c="):
        method = "glas2017"
        kwargs["c_value"] = float(dataset.removeprefix("glas2017,c="))

    else:
        raise ValueError(f"Unknown dataset: {dataset!r}")

    return moocore.generate_sequence(
        max_size, n_obj, method=method, seed=rng, **kwargs
    )


start_time = time.time()

n_repeats = 5

title = "Adding a point to the archive"
file_prefix = "nds_forest_add"
max_exp = {2: 17, 3: 17, 5: 17, 10: 17}
print(f"Running benchmark: {title}")
n_objs = [2, 3, 5, 10]
strategies = moocore.BaseNDSForest.RANK_QUERY_STRATEGIES
for n_obj, name in itertools.product(n_objs, datasets):
    if n_obj == 2 and name.endswith("cliff"):
        continue

    test_archive_sizes = 2 ** np.arange(1, max_exp[n_obj])
    max_size = int(test_archive_sizes[-1])

    setup = {
        f"moocore [{strategy}]": lambda z, strategy=strategy, dim=n_obj: {
            "moa": moocore.NDSortedArchive(dim, query_strategy=strategy),
            "z": z,
        }
        for strategy in strategies
    }

    benchmarks = {
        f"moocore [{strategy}]": lambda moa, z: [moa.add(p) for p in z]
        for strategy in strategies
    }
    # benchmarks["moocore (pareto_rank)"] = lambda z: moocore.pareto_rank(z)

    bench = Bench(
        name=f"{name}-{n_obj}d",
        n=test_archive_sizes,
        bench=benchmarks,
        setup=setup,
        reps=1,
        max_time=1,
        baseline="moocore [zero-then-binary]",
    )

    for r in range(n_repeats):
        # We generate the dataset outside setup because we want to do it once
        # per repetition, not once per benchmark.
        z = generate_dataset(name, max_size, n_obj, 42 + r)
        bench(lambda n: z[:n])  # noqa: B023

    # Divide time by number of points, so that we report the average time per
    # point for different input sizes.
    bench.normalise_times(set(benchmarks))
    bench.plots(
        file_prefix=file_prefix,
        title=title,
        log="xy",
        xlabel="Archive size",
        logx_base=2,
        show_ci=True,
        ylim=(10**-6, 10**-4) if n_obj > 5 else (10**-6, 6 * 10**-5),
    )

elapsed_time = time.time() - start_time
print(f"Total running time of the benchmark: {int(elapsed_time)}s")

if plt.isinteractive():
    plt.show()
