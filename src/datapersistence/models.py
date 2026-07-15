"""Data models shared with other POC teams.

Sample:  {id, name, avg_production_time_min, yield, stock}
Order:   {order_id, sample_id, customer_name, quantity, status, created_at}
         status in {RESERVED, REJECTED, PRODUCING, CONFIRMED, RELEASE}
"""
from __future__ import annotations

from dataclasses import asdict, dataclass


class OrderStatus:
    RESERVED = "RESERVED"
    REJECTED = "REJECTED"
    PRODUCING = "PRODUCING"
    CONFIRMED = "CONFIRMED"
    RELEASE = "RELEASE"

    ALL = {RESERVED, REJECTED, PRODUCING, CONFIRMED, RELEASE}

    # Allowed status transitions per the spec.
    TRANSITIONS = {
        RESERVED: {CONFIRMED, PRODUCING, REJECTED},
        PRODUCING: {CONFIRMED},
        CONFIRMED: {RELEASE},
        REJECTED: set(),
        RELEASE: set(),
    }


@dataclass
class Sample:
    id: str
    name: str
    avg_production_time_min: float
    yield_: float  # 'yield' is a Python builtin name, stored as "yield" in JSON
    stock: int

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "avg_production_time_min": self.avg_production_time_min,
            "yield": self.yield_,
            "stock": self.stock,
        }

    @staticmethod
    def from_dict(d: dict) -> "Sample":
        return Sample(
            id=d["id"],
            name=d["name"],
            avg_production_time_min=d["avg_production_time_min"],
            yield_=d["yield"],
            stock=d["stock"],
        )


@dataclass
class Order:
    order_id: str
    sample_id: str
    customer_name: str
    quantity: int
    status: str
    created_at: str

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Order":
        return Order(**d)
