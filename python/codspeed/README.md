# CodSpeed benchmarks

Run the CI workloads locally from the repository root:

```sh
python -m pip install ./python pytest-codspeed
python -m pytest --codspeed --codspeed-mode=walltime -o 'python_files=bench_*.py' python/codspeed
```

Each workload uses seeded inputs generated outside the timed call. There are no
dataset downloads. The archive benchmarks rebuild the starting archive before
each measured insertion or batch. They use five local walltime rounds with one
operation per round. In CI, the CodSpeed action runs one measured call per case
in [CPU simulation mode](https://codspeed.io/docs/instruments/cpu).

The documentation comparisons under `python/benchmarks` have their own datasets,
dependencies and timing settings.
