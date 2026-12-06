ORDER = {
    "orderId": "ORD001", "latitude": 28.6139, "longitude": 77.2090,
    "address": "Connaught Place, Delhi", "packageWeight": 10.0, "priority": "HIGH",
}
VEHICLE = {
    "vehicleId": "VEH001", "capacity": 100.0, "currentLatitude": 28.6139,
    "currentLongitude": 77.2090, "currentAddress": "Delhi",
}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_add_orders_and_vehicles(client):
    r1 = client.post("/api/dispatch/orders", json={"orders": [ORDER]})
    r2 = client.post("/api/dispatch/vehicles", json={"vehicles": [VEHICLE]})
    assert r1.status_code == 200 and r1.json()["status"] == "success"
    assert r2.status_code == 200


def test_upsert_updates_existing_order(client):
    client.post("/api/dispatch/orders", json={"orders": [ORDER]})
    client.post("/api/dispatch/vehicles", json={"vehicles": [VEHICLE]})
    client.post("/api/dispatch/orders", json={"orders": [{**ORDER, "packageWeight": 25.0}]})
    plan = client.get("/api/dispatch/plan").json()
    assert plan["dispatchPlan"][0]["totalLoad"] == 25.0


def test_plan_assigns_order(client):
    client.post("/api/dispatch/orders", json={"orders": [ORDER]})
    client.post("/api/dispatch/vehicles", json={"vehicles": [VEHICLE]})
    body = client.get("/api/dispatch/plan").json()
    assert body["unassignedOrders"] == []
    assert body["dispatchPlan"][0]["assignedOrders"][0]["orderId"] == "ORD001"


def test_plan_reports_unassigned_with_reason(client):
    client.post("/api/dispatch/orders", json={"orders": [{**ORDER, "packageWeight": 999}]})
    client.post("/api/dispatch/vehicles", json={"vehicles": [VEHICLE]})
    body = client.get("/api/dispatch/plan").json()
    assert body["unassignedOrders"][0]["reason"]


def test_invalid_latitude_returns_400(client):
    r = client.post("/api/dispatch/orders", json={"orders": [{**ORDER, "latitude": 123}]})
    assert r.status_code == 400
    assert r.json()["status"] == "error"


def test_negative_weight_returns_400(client):
    r = client.post("/api/dispatch/orders", json={"orders": [{**ORDER, "packageWeight": -5}]})
    assert r.status_code == 400


def test_duplicate_ids_in_batch_returns_400(client):
    r = client.post("/api/dispatch/orders", json={"orders": [ORDER, ORDER]})
    assert r.status_code == 400


def test_malformed_priority_returns_400(client):
    r = client.post("/api/dispatch/orders", json={"orders": [{**ORDER, "priority": "URGENT"}]})
    assert r.status_code == 400
