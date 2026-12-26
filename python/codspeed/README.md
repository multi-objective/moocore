# CodSpeed benchmarks

Run the CI workloads locally from the repository root:

```sh
python -m pip install ./python pytest-codspeed
python -m pytest --codspeed --codspeed-mode=walltime -o 'python_files=bench_*.py' python/codspeed
```

Each workload generates seeded synthetic datasets outside the timed call.
Hypervolume and nondominance filtering cover 2D and 3D, which have specialized
algorithms, and higher dimensions. IGD and the epsilon indicators use one
dimension (5D) because they have no specialized algorithms. IGD and epsilon use
disjoint halves of one generated front. The archive benchmarks start from an
empty archive and add 2^i points with `add()` (one call per point) and
`add_many()`, for i = 4, 8, 12, 16. In CI, the CodSpeed action runs one
measured call per case in [CPU simulation mode](https://codspeed.io/docs/instruments/cpu).

The documentation benchmarks have separate dependencies and timing settings.
