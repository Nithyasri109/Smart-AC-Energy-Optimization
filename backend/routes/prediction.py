from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from backend.database.db import get_db
from backend.services.ml_service import ml_service
from backend.services.optimization_service import calculate_ac_recommendation
from backend.services.iot_service import get_latest_sensor_data, get_historical_records
from backend.database.models import RecommendationDB

router = APIRouter(prefix="/api", tags=["Predictions & Recommendations"])

class PredictPayloadSchema(BaseModel):
    room_temperature: float = 27.0
    room_humidity: float = 60.0
    outside_temperature: float = 33.0
    outside_humidity: float = 65.0
    occupancy: int = 2
    ac_setpoint: float = 22.0
    ac_mode: int = 0
    fan_speed: int = 2
    previous_power: float = 1.8
    ac_runtime: float = 60.0
    power_consumption: float = 2.0

class ApplyRecommendationSchema(BaseModel):
    recommendation_id: Optional[int] = None
    target_setpoint: float

@router.post("/predict")
def predict_energy(payload: PredictPayloadSchema):
    """
    Direct model prediction endpoint. Preprocesses sensor data and runs DNN model.
    """
    sensor_dict = payload.dict()
    try:
        predicted_kwh, formatted_payload = ml_service.predict(sensor_dict)
        rec = calculate_ac_recommendation(sensor_dict)
        return {
            "status": "success",
            "predicted_energy_kwh": predicted_kwh,
            "current_setpoint": payload.ac_setpoint,
            "recommended_setpoint": rec["recommended_setpoint"],
            "estimated_saving_percent": rec["estimated_saving_percent"],
            "estimated_saving_kwh": rec["estimated_saving_kwh"],
            "recommendation_details": rec
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML Prediction failed: {str(e)}")

@router.get("/prediction/latest")
def get_latest_prediction(db: Session = Depends(get_db)):
    """
    Returns latest prediction result.
    """
    latest = get_latest_sensor_data(db)
    if not latest or not latest.get("prediction"):
        raise HTTPException(status_code=404, detail="No prediction records found yet.")
    return latest["prediction"]

@router.get("/recommendation")
def get_latest_recommendation(db: Session = Depends(get_db)):
    """
    Returns the latest AC setpoint optimization recommendation.
    """
    latest = get_latest_sensor_data(db)
    if not latest or not latest.get("recommendation"):
        raise HTTPException(status_code=404, detail="No recommendation generated yet.")
    return latest["recommendation"]

@router.post("/recommendation/apply")
def apply_recommendation(payload: ApplyRecommendationSchema, db: Session = Depends(get_db)):
    """
    Simulates sending target setpoint command back to AC hardware / ESP32.
    """
    if payload.recommendation_id:
        rec_entry = db.query(RecommendationDB).filter(RecommendationDB.id == payload.recommendation_id).first()
        if rec_entry:
            rec_entry.applied = 1
            db.commit()
            
    return {
        "status": "success",
        "message": f"Successfully applied recommended setpoint {payload.target_setpoint}°C to AC unit.",
        "applied_setpoint": payload.target_setpoint
    }

@router.get("/history")
def get_energy_history(
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Returns energy, sensor reading, and prediction historical records for analytical display.
    """
    records = get_historical_records(db, timeframe="today", limit=limit)
    return {
        "status": "success",
        "count": len(records),
        "records": records
    }

