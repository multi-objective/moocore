
Install dependencies with:

    python3 -m pip install moocore[benchmarks]


Benchmark results: https://multi-objective.github.io/moocore/python/#benchmarks

## CodSpeed

The CodSpeed workflow runs the moocore cases from `bench_hv.py` for four concave-cliff fronts and from `bench_ndom.py` for three sphere and convex-sphere fronts.
The cases use the full generated datasets, from 500 to 25,000 points.
Setup generates each front before CodSpeed measures the operation.
The CI job gives the full run 15 minutes.
Each case runs once in [CPU simulation mode](https://codspeed.io/docs/instruments/cpu).
Connect the repository in the [CodSpeed setup guide](https://codspeed.io/docs#connect-your-repository) to publish reports.
To run the same benchmark cases from the repository root on a supported local platform:

```sh
python -m pip install ./python pytest-codspeed
python -m pytest --import-mode=prepend --codspeed python/benchmarks/bench_codspeed.py
```
