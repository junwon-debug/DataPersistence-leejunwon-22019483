"""Repository layer: CRUD operations for Sample and Order backed by JSON files."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

from .models import Order, OrderStatus, Sample
from .storage import JsonFileStore


class SampleRepository:
    def __init__(self, path: str | Path = "data/samples.json"):
        self._store = JsonFileStore(path)

    # ---- Create ----
    def create(
        self,
        name: str,
        avg_production_time_min: float,
        yield_: float,
        stock: int = 0,
        id: str | None = None,
    ) -> Sample:
        records = self._store.load()
        sample_id = id or str(uuid.uuid4())
        if any(r["id"] == sample_id for r in records):
            raise ValueError(f"Sample id already exists: {sample_id}")
        sample = Sample(
            id=sample_id,
            name=name,
            avg_production_time_min=avg_production_time_min,
            yield_=yield_,
            stock=stock,
        )
        records.append(sample.to_dict())
        self._store.save(records)
        return sample

    # ---- Read ----
    def list_all(self) -> list[Sample]:
        return [Sample.from_dict(r) for r in self._store.load()]

    def get_by_id(self, sample_id: str) -> Sample | None:
        for r in self._store.load():
            if r["id"] == sample_id:
                return Sample.from_dict(r)
        return None

    def search_by_name(self, keyword: str) -> list[Sample]:
        keyword_lower = keyword.lower()
        return [
            Sample.from_dict(r)
            for r in self._store.load()
            if keyword_lower in r["name"].lower()
        ]

    # ---- Update ----
    def update(self, sample_id: str, **fields) -> Sample:
        records = self._store.load()
        for r in records:
            if r["id"] == sample_id:
                if "yield_" in fields:
                    fields["yield"] = fields.pop("yield_")
                for key, value in fields.items():
                    if key not in ("id", "name", "avg_production_time_min", "yield", "stock"):
                        raise ValueError(f"Unknown field: {key}")
                    r[key] = value
                self._store.save(records)
                return Sample.from_dict(r)
        raise KeyError(f"Sample not found: {sample_id}")

    def adjust_stock(self, sample_id: str, delta: int) -> Sample:
        """Increase (delta > 0) or decrease (delta < 0) stock quantity."""
        records = self._store.load()
        for r in records:
            if r["id"] == sample_id:
                new_stock = r["stock"] + delta
                if new_stock < 0:
                    raise ValueError("Stock cannot go below zero")
                r["stock"] = new_stock
                self._store.save(records)
                return Sample.from_dict(r)
        raise KeyError(f"Sample not found: {sample_id}")

    # ---- Delete ----
    def delete(self, sample_id: str) -> bool:
        records = self._store.load()
        new_records = [r for r in records if r["id"] != sample_id]
        if len(new_records) == len(records):
            return False
        self._store.save(new_records)
        return True


class OrderRepository:
    def __init__(self, path: str | Path = "data/orders.json"):
        self._store = JsonFileStore(path)

    # ---- Create ----
    def create(
        self,
        sample_id: str,
        customer_name: str,
        quantity: int,
        order_id: str | None = None,
        status: str = OrderStatus.RESERVED,
        created_at: str | None = None,
    ) -> Order:
        records = self._store.load()
        oid = order_id or str(uuid.uuid4())
        if any(r["order_id"] == oid for r in records):
            raise ValueError(f"Order id already exists: {oid}")
        order = Order(
            order_id=oid,
            sample_id=sample_id,
            customer_name=customer_name,
            quantity=quantity,
            status=status,
            created_at=created_at or datetime.now(timezone.utc).isoformat(),
        )
        records.append(order.to_dict())
        self._store.save(records)
        return order

    # ---- Read ----
    def list_all(self) -> list[Order]:
        return [Order.from_dict(r) for r in self._store.load()]

    def get_by_id(self, order_id: str) -> Order | None:
        for r in self._store.load():
            if r["order_id"] == order_id:
                return Order.from_dict(r)
        return None

    def list_by_status(self, status: str) -> list[Order]:
        return [Order.from_dict(r) for r in self._store.load() if r["status"] == status]

    # ---- Update ----
    def transition_status(self, order_id: str, new_status: str) -> Order:
        if new_status not in OrderStatus.ALL:
            raise ValueError(f"Unknown status: {new_status}")
        records = self._store.load()
        for r in records:
            if r["order_id"] == order_id:
                current = r["status"]
                allowed = OrderStatus.TRANSITIONS.get(current, set())
                if new_status not in allowed:
                    raise ValueError(
                        f"Invalid status transition: {current} -> {new_status}"
                    )
                r["status"] = new_status
                self._store.save(records)
                return Order.from_dict(r)
        raise KeyError(f"Order not found: {order_id}")

    # ---- Delete ----
    def delete(self, order_id: str) -> bool:
        records = self._store.load()
        new_records = [r for r in records if r["order_id"] != order_id]
        if len(new_records) == len(records):
            return False
        self._store.save(new_records)
        return True
