import json

import pytest

from datapersistence.storage import JsonFileStore


def test_creates_empty_file_if_missing(tmp_path):
    path = tmp_path / "data.json"
    store = JsonFileStore(path)
    assert path.exists()
    assert store.load() == []


def test_save_then_load_round_trip(tmp_path):
    store = JsonFileStore(tmp_path / "data.json")
    records = [{"id": "1", "name": "a"}, {"id": "2", "name": "b"}]
    store.save(records)
    assert store.load() == records


def test_atomic_write_leaves_no_tmp_file_behind(tmp_path):
    path = tmp_path / "data.json"
    store = JsonFileStore(path)
    store.save([{"id": "1"}])
    tmp_file = path.with_suffix(path.suffix + ".tmp")
    assert not tmp_file.exists()
    assert path.exists()


def test_corrupted_file_raises_value_error(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{not valid json", encoding="utf-8")
    store = JsonFileStore(path)
    with pytest.raises(ValueError):
        store.load()
