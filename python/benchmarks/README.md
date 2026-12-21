
Install dependencies with:

    python3 -m pip install moocore[benchmarks]


Benchmark results: https://multi-objective.github.io/moocore/python/#benchmarks

CodSpeed benchmarks
-------------------

The benchmarks under `codspeed/` measure the core algorithms of `moocore`
(hypervolume, dominance filtering, nondominated sorting, archives, quality
indicators, EAF). They run in CI with [CodSpeed](https://codspeed.io) on every
pull request and push to `main`, and the results are at
https://app.codspeed.io/multi-objective/moocore.

To run them locally, from the `python/` directory:

    python3 -m pip install .[codspeed]
    make codspeed
