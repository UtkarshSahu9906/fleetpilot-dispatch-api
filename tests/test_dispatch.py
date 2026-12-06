from types import SimpleNamespace as NS

from app.services.dispatch import generate_plan


def order(oid, weight=10, priority="MEDIUM", lat=28.6139, lon=77.2090):
    return NS(order_id=oid, latitude=lat, longitude=lon, address="addr",
              package_weight=weight, priority=priority)


def vehicle(vid, capacity=100, lat=28.6139, lon=77.2090):
    return NS(vehicle_id=vid, capacity=capacity, current_latitude=lat,
              current_longitude=lon, current_address="depot")


def test_empty_orders():
    plan = generate_plan([], [vehicle("V1")])
    assert plan["unassigned_orders"] == []
    assert plan["dispatch_plan"][0]["assigned_orders"] == []


def test_no_vehicles_marks_all_unassigned():
    plan = generate_plan([order("O1")], [])
    assert plan["dispatch_plan"] == []
    assert plan["unassigned_orders"][0]["reason"] == "No vehicles available"


def test_order_heavier_than_any_vehicle_is_unassigned():
    plan = generate_plan([order("O1", weight=500)], [vehicle("V1", capacity=100)])
    assert len(plan["unassigned_orders"]) == 1
    assert "capacity" in plan["unassigned_orders"][0]["reason"]


def test_high_priority_gets_capacity_first():
    orders = [order("A", 60, "LOW"), order("B", 60, "HIGH")]
    plan = generate_plan(orders, [vehicle("V1", capacity=100)])
    assigned = [o.order_id for o in plan["dispatch_plan"][0]["assigned_orders"]]
    assert assigned == ["B"]
    assert plan["unassigned_orders"][0]["order"].order_id == "A"


def test_nearest_vehicle_is_chosen():
    near = vehicle("NEAR", lat=28.61, lon=77.20)
    far = vehicle("FAR", lat=19.07, lon=72.87)
    plan = generate_plan([order("O1")], [far, near])
    by_id = {p["vehicle_id"]: p for p in plan["dispatch_plan"]}
    assert len(by_id["NEAR"]["assigned_orders"]) == 1
    assert by_id["FAR"]["assigned_orders"] == []


def test_load_never_exceeds_capacity():
    orders = [order(f"O{i}", weight=30) for i in range(10)]
    plan = generate_plan(orders, [vehicle("V1", 100), vehicle("V2", 100)])
    for p in plan["dispatch_plan"]:
        assert p["total_load"] <= p["capacity"]
