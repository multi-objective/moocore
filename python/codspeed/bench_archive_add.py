"""CodSpeed benchmarks for adding a point to an existing archive."""

import moocore


def test_archive_add(benchmark, archive_points):
    """Measure one successful insert into a fresh, populated archive."""
    prefix = archive_points[:1024]
    point = archive_points[1024]

    def setup():
        archive = moocore.UnboundedArchive(dim=archive_points.shape[1])
        archive.add_many(prefix)
        return (archive, point), {}

    accepted = benchmark.pedantic(
        moocore.BaseUnboundedArchive.add, setup=setup, rounds=5
    )

    assert accepted
