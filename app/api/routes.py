from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, Vehicle
from app.schemas import DispatchPlan, MessageResponse, OrderBatch, VehicleBatch
from app.services.dispatch import generate_plan

router = APIRouter(prefix="/api/dispatch", tags=["dispatch"])


@router.post("/orders", response_model=MessageResponse)
def upsert_orders(batch: OrderBatch, db: Session = Depends(get_db)):
    for item in batch.orders:
        db.merge(Order(**item.model_dump(mode="json")))
    db.commit()
    return {"status": "success", "message": "Delivery orders accepted."}


@router.post("/vehicles", response_model=MessageResponse)
def upsert_vehicles(batch: VehicleBatch, db: Session = Depends(get_db)):
    for item in batch.vehicles:
        db.merge(Vehicle(**item.model_dump(mode="json")))
    db.commit()
    return {"status": "success", "message": "Vehicles accepted."}


@router.get("/plan", response_model=DispatchPlan)
def get_dispatch_plan(db: Session = Depends(get_db)):
    orders = db.scalars(select(Order)).all()
    vehicles = db.scalars(select(Vehicle)).all()
    return generate_plan(orders, vehicles)
