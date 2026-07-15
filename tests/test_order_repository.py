import pytest

from datapersistence.models import OrderStatus
from datapersistence.repository import OrderRepository


@pytest.fixture
def repo(tmp_path):
    return OrderRepository(tmp_path / "orders.json")


def test_create_defaults_to_reserved(repo):
    order = repo.create(sample_id="s1", customer_name="ACME", quantity=100)
    assert order.status == OrderStatus.RESERVED
    assert order.created_at  # non-empty timestamp string


def test_get_by_id_and_list_all(repo):
    o1 = repo.create(sample_id="s1", customer_name="ACME", quantity=10)
    repo.create(sample_id="s2", customer_name="Globex", quantity=20)
    assert repo.get_by_id(o1.order_id).customer_name == "ACME"
    assert len(repo.list_all()) == 2


def test_list_by_status(repo):
    o1 = repo.create(sample_id="s1", customer_name="ACME", quantity=10)
    repo.create(sample_id="s2", customer_name="Globex", quantity=20)
    repo.transition_status(o1.order_id, OrderStatus.CONFIRMED)
    confirmed = repo.list_by_status(OrderStatus.CONFIRMED)
    reserved = repo.list_by_status(OrderStatus.RESERVED)
    assert len(confirmed) == 1
    assert len(reserved) == 1


@pytest.mark.parametrize(
    "start,target",
    [
        (OrderStatus.RESERVED, OrderStatus.CONFIRMED),
        (OrderStatus.RESERVED, OrderStatus.PRODUCING),
        (OrderStatus.RESERVED, OrderStatus.REJECTED),
        (OrderStatus.PRODUCING, OrderStatus.CONFIRMED),
        (OrderStatus.CONFIRMED, OrderStatus.RELEASE),
    ],
)
def test_valid_transitions(repo, start, target):
    order = repo.create(sample_id="s1", customer_name="ACME", quantity=10, status=start)
    updated = repo.transition_status(order.order_id, target)
    assert updated.status == target


@pytest.mark.parametrize(
    "start,target",
    [
        (OrderStatus.REJECTED, OrderStatus.CONFIRMED),
        (OrderStatus.RELEASE, OrderStatus.RESERVED),
        (OrderStatus.CONFIRMED, OrderStatus.PRODUCING),
        (OrderStatus.RESERVED, OrderStatus.RELEASE),
    ],
)
def test_invalid_transitions_raise(repo, start, target):
    order = repo.create(sample_id="s1", customer_name="ACME", quantity=10, status=start)
    with pytest.raises(ValueError):
        repo.transition_status(order.order_id, target)


def test_delete(repo):
    order = repo.create(sample_id="s1", customer_name="ACME", quantity=10)
    assert repo.delete(order.order_id) is True
    assert repo.get_by_id(order.order_id) is None
    assert repo.delete(order.order_id) is False


def test_persistence_across_repository_instances(tmp_path):
    path = tmp_path / "orders.json"
    repo1 = OrderRepository(path)
    repo1.create(sample_id="s1", customer_name="ACME", quantity=10, order_id="o1")

    repo2 = OrderRepository(path)
    fetched = repo2.get_by_id("o1")
    assert fetched is not None
    assert fetched.customer_name == "ACME"
