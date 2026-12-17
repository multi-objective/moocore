
Install dependencies with:

    python3 -m pip install moocore[benchmarks]


Benchmark results: https://multi-objective.github.io/moocore/python/#benchmarks

## CodSpeed

The CodSpeed workflow tracks hypervolume and nondominance performance on seeded 2D, 3D and 5D datasets.
Connect the repository to the [CodSpeed GitHub App](https://codspeed.io/docs#connect-your-repository) to publish the reports.
To run the same benchmark cases from the repository root on a supported local platform:

```sh
python -m pip install ./python pytest-codspeed
python -m pytest --codspeed python/benchmarks/bench_codspeed.py
```
