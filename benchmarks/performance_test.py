"""Load test: 1,000 orders + 50 vehicles. Start the API first (uvicorn app.main:app)."""
import random
import time

import httpx

BASE = "http://localhost:8000/api/dispatch"
random.seed(42)


def rand_point():
    # roughly around Delhi NCR
    return round(random.uniform(28.40, 28.90), 5), round(random.uniform(76.90, 77.60), 5)


orders = []
for i in range(1000):
    lat, lon = rand_point()
    orders.append({
        "orderId": f"ORD{i:04d}", "latitude": lat, "longitude": lon,
        "address": f"Address {i}", "packageWeight": round(random.uniform(1, 30), 1),
        "priority": random.choice(["HIGH", "MEDIUM", "LOW"]),
    })

vehicles = []
for i in range(50):
    lat, lon = rand_point()
    vehicles.append({
        "vehicleId": f"VEH{i:03d}", "capacity": 300.0,
        "currentLatitude": lat, "currentLongitude": lon, "currentAddress": f"Depot {i}",
    })

with httpx.Client(timeout=60) as c:
    t = time.perf_counter()
    c.post(f"{BASE}/orders", json={"orders": orders}).raise_for_status()
    print(f"Upload 1000 orders : {time.perf_counter() - t:.3f}s")

    t = time.perf_counter()
    c.post(f"{BASE}/vehicles", json={"vehicles": vehicles}).raise_for_status()
    print(f"Upload 50 vehicles : {time.perf_counter() - t:.3f}s")

    t = time.perf_counter()
    plan = c.get(f"{BASE}/plan")
    plan.raise_for_status()
    print(f"Generate plan      : {time.perf_counter() - t:.3f}s")

data = plan.json()
over = [v for v in data["dispatchPlan"] if v["totalLoad"] > v["capacity"]]
assigned = sum(len(v["assignedOrders"]) for v in data["dispatchPlan"])
print(f"Assigned: {assigned} | Unassigned: {len(data['unassignedOrders'])}")
print("Capacity check     :", "FAILED" if over else "OK (no vehicle overloaded)")
