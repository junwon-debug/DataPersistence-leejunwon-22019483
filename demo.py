"""Console demo script showing Sample/Order CRUD against JSON-file persistence.

Run twice in a row (``uv run demo.py``) to see that data created in the
first run is still there in the second run -- proving the persistence
layer survives an application restart.
"""
from __future__ import annotations

from datapersistence.models import OrderStatus
from datapersistence.repository import OrderRepository, SampleRepository

SAMPLES_PATH = "data/samples.json"
ORDERS_PATH = "data/orders.json"


def line(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> None:
    sample_repo = SampleRepository(SAMPLES_PATH)
    order_repo = OrderRepository(ORDERS_PATH)

    line("Existing samples (loaded from disk, if any)")
    for s in sample_repo.list_all():
        print(s)

    line("Create sample")
    sample_name = f"Wafer-{len(sample_repo.list_all()) + 1}"
    sample = sample_repo.create(
        name=sample_name,
        avg_production_time_min=45.0,
        yield_=0.92,
        stock=50,
    )
    print("Created:", sample)

    line("Read: get_by_id / search_by_name")
    print("get_by_id:", sample_repo.get_by_id(sample.id))
    print("search 'Wafer':", sample_repo.search_by_name("Wafer"))

    line("Update: modify yield, adjust stock")
    sample_repo.update(sample.id, yield_=0.95)
    sample_repo.adjust_stock(sample.id, -5)
    print("After update:", sample_repo.get_by_id(sample.id))

    line("Create order (RESERVED)")
    order = order_repo.create(
        sample_id=sample.id,
        customer_name="ACME Corp",
        quantity=10,
    )
    print("Created:", order)

    line("Transition order status: RESERVED -> PRODUCING -> CONFIRMED -> RELEASE")
    order = order_repo.transition_status(order.order_id, OrderStatus.PRODUCING)
    print("PRODUCING:", order)
    order = order_repo.transition_status(order.order_id, OrderStatus.CONFIRMED)
    print("CONFIRMED:", order)
    order = order_repo.transition_status(order.order_id, OrderStatus.RELEASE)
    print("RELEASE:", order)

    line("List orders by status")
    print("RELEASE orders:", order_repo.list_by_status(OrderStatus.RELEASE))

    line("All samples / orders currently on disk")
    for s in sample_repo.list_all():
        print(s)
    for o in order_repo.list_all():
        print(o)

    print(
        f"\nData persisted to '{SAMPLES_PATH}' and '{ORDERS_PATH}'. "
        "Re-run this script to see the records above still there, "
        "plus a newly created Wafer/Order on top."
    )


if __name__ == "__main__":
    main()
