from dataclasses import dataclass, field

from app.services.haversine import haversine_km

PRIORITY_RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


@dataclass
class _Route:
    vehicle: object
    position: tuple[float, float]
    load: float = 0.0
    distance: float = 0.0
    stops: list = field(default_factory=list)


def generate_plan(orders, vehicles) -> dict:
    """Greedy dispatch: HIGH -> LOW priority, each order goes to the eligible
    vehicle with the smallest extra travel distance."""
    routes = [
        _Route(vehicle=v, position=(v.current_latitude, v.current_longitude))
        for v in sorted(vehicles, key=lambda v: v.vehicle_id)
    ]
    unassigned = []

    ordered = sorted(orders, key=lambda o: (PRIORITY_RANK[str(getattr(o.priority, "value", o.priority))], o.order_id))

    for order in ordered:
        if not routes:
            unassigned.append({"order": order, "reason": "No vehicles available"})
            continue

        best, best_extra = None, float("inf")
        for route in routes:
            if route.load + order.package_weight > route.vehicle.capacity:
                continue
            extra = haversine_km(*route.position, order.latitude, order.longitude)
            if extra < best_extra:
                best, best_extra = route, extra

        if best is None:
            unassigned.append(
                {"order": order, "reason": "No vehicle with enough remaining capacity"}
            )
            continue

        best.stops.append(order)
        best.load += order.package_weight
        best.distance += best_extra
        best.position = (order.latitude, order.longitude)

    return {
        "dispatch_plan": [
            {
                "vehicle_id": r.vehicle.vehicle_id,
                "current_address": r.vehicle.current_address,
                "capacity": r.vehicle.capacity,
                "total_load": round(r.load, 2),
                "total_distance": round(r.distance, 2),
                "assigned_orders": r.stops,
            }
            for r in routes
        ],
        "unassigned_orders": unassigned,
    }
