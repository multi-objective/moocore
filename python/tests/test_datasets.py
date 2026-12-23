"""Tests for downloading and validating remote datasets."""

import hashlib
from urllib.error import URLError

import pytest

from moocore import _datasets, get_dataset_path


@pytest.fixture
def remote_dataset(monkeypatch, tmp_path):
    """Configure a synthetic remote dataset in an isolated cache."""
    filename = "coverage-fixture.txt"
    data = b"1 2\n3 4\n"
    monkeypatch.setitem(
        _datasets._DATASETS_CHECKSUMS,
        filename,
        hashlib.sha256(data).hexdigest(),
    )
    monkeypatch.setattr(_datasets, "user_cache_path", lambda **kwargs: tmp_path)
    return filename, tmp_path / filename, data


def test_stale_cached_dataset_is_replaced(monkeypatch, remote_dataset):
    """An invalid cached copy is replaced by a verified download."""
    filename, cached, data = remote_dataset
    cached.write_bytes(b"stale")

    def download(url, path):
        assert url.endswith(filename)
        path.write_bytes(data)

    monkeypatch.setattr(_datasets, "urlretrieve", download)
    with pytest.warns(UserWarning, match="existing local file"):
        assert get_dataset_path(filename) == cached
    assert cached.read_bytes() == data


def test_dataset_download_retries(monkeypatch, remote_dataset):
    """A temporary failure is retried in the same download."""
    filename, cached, data = remote_dataset
    attempts = []

    def download(url, path):
        attempts.append(path)
        if len(attempts) == 1:
            raise URLError("temporary failure")
        path.write_bytes(data)

    monkeypatch.setattr(_datasets, "urlretrieve", download)
    with pytest.warns(UserWarning, match="Retry downloading"):
        assert get_dataset_path(filename, n_retries=1, delay=0) == cached
    assert len(attempts) == 2
    assert cached.read_bytes() == data


@pytest.mark.parametrize("force", [False, True])
def test_dataset_remote_checksum_mismatch(monkeypatch, remote_dataset, force):
    """An invalid remote copy requires an explicit forced download."""
    filename, cached, _ = remote_dataset
    data = b"incorrect content"
    monkeypatch.setattr(
        _datasets, "urlretrieve", lambda url, path: path.write_bytes(data)
    )

    if force:
        with pytest.warns(UserWarning, match="Overwriting local file"):
            assert get_dataset_path(filename, force=True) == cached
        assert cached.read_bytes() == data
        assert list(cached.parent.iterdir()) == [cached]
    else:
        with pytest.raises(OSError, match="differs from expected"):
            get_dataset_path(filename)
        assert list(cached.parent.iterdir()) == []
