import pytest

from datapersistence.repository import SampleRepository


@pytest.fixture
def repo(tmp_path):
    return SampleRepository(tmp_path / "samples.json")


def test_create_and_get_by_id(repo):
    sample = repo.create(name="Wafer-A", avg_production_time_min=120.5, yield_=0.95, stock=10)
    fetched = repo.get_by_id(sample.id)
    assert fetched is not None
    assert fetched.name == "Wafer-A"
    assert fetched.stock == 10


def test_create_duplicate_id_raises(repo):
    repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1, id="s1")
    with pytest.raises(ValueError):
        repo.create(name="Wafer-B", avg_production_time_min=1, yield_=0.9, stock=1, id="s1")


def test_list_all(repo):
    repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1)
    repo.create(name="Wafer-B", avg_production_time_min=2, yield_=0.8, stock=2)
    samples = repo.list_all()
    assert len(samples) == 2


def test_search_by_name(repo):
    repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1)
    repo.create(name="Chip-B", avg_production_time_min=2, yield_=0.8, stock=2)
    results = repo.search_by_name("wafer")
    assert len(results) == 1
    assert results[0].name == "Wafer-A"


def test_update_fields(repo):
    sample = repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1)
    updated = repo.update(sample.id, name="Wafer-A2", yield_=0.99)
    assert updated.name == "Wafer-A2"
    assert updated.yield_ == 0.99


def test_update_unknown_sample_raises(repo):
    with pytest.raises(KeyError):
        repo.update("does-not-exist", name="X")


def test_adjust_stock_increase_and_decrease(repo):
    sample = repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=5)
    after_increase = repo.adjust_stock(sample.id, 3)
    assert after_increase.stock == 8
    after_decrease = repo.adjust_stock(sample.id, -2)
    assert after_decrease.stock == 6


def test_adjust_stock_below_zero_raises(repo):
    sample = repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1)
    with pytest.raises(ValueError):
        repo.adjust_stock(sample.id, -5)


def test_delete(repo):
    sample = repo.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1)
    assert repo.delete(sample.id) is True
    assert repo.get_by_id(sample.id) is None
    assert repo.delete(sample.id) is False


def test_persistence_across_repository_instances(tmp_path):
    path = tmp_path / "samples.json"
    repo1 = SampleRepository(path)
    repo1.create(name="Wafer-A", avg_production_time_min=1, yield_=0.9, stock=1, id="s1")

    # Simulate application restart: a brand new repository instance
    # pointed at the same file must see previously saved data.
    repo2 = SampleRepository(path)
    fetched = repo2.get_by_id("s1")
    assert fetched is not None
    assert fetched.name == "Wafer-A"
