from collections import Counter
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Accepts/returns camelCase JSON (same as the Java API) but uses snake_case in Python."""

    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True
    )


class Priority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class OrderSchema(CamelModel):
    order_id: str = Field(min_length=1, max_length=50)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    address: str = Field(min_length=1, max_length=255)
    package_weight: float = Field(gt=0)
    priority: Priority


class VehicleSchema(CamelModel):
    vehicle_id: str = Field(min_length=1, max_length=50)
    capacity: float = Field(gt=0)
    current_latitude: float = Field(ge=-90, le=90)
    current_longitude: float = Field(ge=-180, le=180)
    current_address: str = Field(min_length=1, max_length=255)


def _reject_duplicates(ids: list[str], label: str) -> None:
    dupes = sorted(i for i, n in Counter(ids).items() if n > 1)
    if dupes:
        raise ValueError(f"Duplicate {label} in request: {', '.join(dupes)}")


class OrderBatch(CamelModel):
    orders: list[OrderSchema] = Field(min_length=1)

    @field_validator("orders")
    @classmethod
    def no_duplicate_ids(cls, orders: list[OrderSchema]) -> list[OrderSchema]:
        _reject_duplicates([o.order_id for o in orders], "order IDs")
        return orders


class VehicleBatch(CamelModel):
    vehicles: list[VehicleSchema] = Field(min_length=1)

    @field_validator("vehicles")
    @classmethod
    def no_duplicate_ids(cls, vehicles: list[VehicleSchema]) -> list[VehicleSchema]:
        _reject_duplicates([v.vehicle_id for v in vehicles], "vehicle IDs")
        return vehicles


class MessageResponse(CamelModel):
    status: str
    message: str


class VehiclePlan(CamelModel):
    vehicle_id: str
    current_address: str
    capacity: float
    total_load: float
    total_distance: float
    assigned_orders: list[OrderSchema]


class UnassignedOrder(CamelModel):
    order: OrderSchema
    reason: str


class DispatchPlan(CamelModel):
    dispatch_plan: list[VehiclePlan]
    unassigned_orders: list[UnassignedOrder]
