"""CodSpeed benchmarks for adding a batch to an existing archive."""

import moocore


def test_archive_add_many(benchmark, archive_points):
    """Measure a batch of successful inserts into a fresh archive."""
    prefix = archive_points[:1024]
    batch = archive_points[1024:]

    def setup():
        archive = moocore.UnboundedArchive(dim=archive_points.shape[1])
        archive.add_many(prefix)
        return (archive, batch), {}

    accepted = benchmark.pedantic(
        moocore.BaseUnboundedArchive.add_many, setup=setup, rounds=5
    )

    assert len(accepted) == len(batch) and all(accepted)
