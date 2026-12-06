# FleetPilot Dispatch API

FastAPI service that assigns delivery orders to vehicles using priority, vehicle capacity and
Haversine distance. Python port of my Spring Boot project
[Dispatch-Load-Balancer](https://github.com/UtkarshSahu9906/Dispatch-Load-Balancer).

Frontend: [fleetpilot-dashboard](https://github.com/UtkarshSahu9906/fleetpilot-dashboard)

## Features

- Batch upsert of orders and vehicles
- Priority-based allocation (HIGH > MEDIUM > LOW)
- Capacity validation and unassigned orders with reasons
- Haversine distance calculation
- Request validation (coordinate ranges, positive weights, duplicate IDs)
- Centralized error handling, Swagger docs, CORS for the React frontend
- Pytest suite, benchmark script, Dockerfile

## Tech stack

FastAPI, Pydantic v2, SQLAlchemy 2, SQLite, Pytest, Docker

## Run locally

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements-dev.txt
    uvicorn app.main:app --reload

Swagger UI: http://localhost:8000/docs

## Tests

    python -m pytest -q

## API

Base path: `/api/dispatch`

| Method | Path | Description |
|--------|------|-------------|
| POST | /orders | Add or update a batch of orders |
| POST | /vehicles | Add or update a batch of vehicles |
| GET | /plan | Generate the dispatch plan |

## Algorithm

1. Sort orders by priority, then by order ID.
2. For each order, keep only vehicles with enough remaining capacity.
3. Pick the vehicle with the smallest extra distance (Haversine) from its current position.
4. If none fits, mark the order unassigned with a reason.

Greedy is fast but not globally optimal. Possible next steps: Hungarian algorithm or OR-Tools VRP.

## Benchmark (1,000 orders, 50 vehicles)

    python benchmarks/performance_test.py

| Operation | Time |
|-----------|------|
| Upload orders | X s |
| Upload vehicles | X s |
| Generate plan | X s |

## Author

Utkarsh Sahu
