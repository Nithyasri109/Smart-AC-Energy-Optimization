from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from backend.database.db import get_db
from backend.services.iot_service import (
    process_and_save_sensor_data,
    get_latest_sensor_data,
    get_historical_records
)

router = APIRouter(prefix="/api/sensor", tags=["IoT Sensor Data"])

class SensorDataSchema(BaseModel):
    room_temperature: float = Field(..., example=27.5, description="Indoor room temperature in °C")
    room_humidity: float = Field(..., example=62.0, description="Indoor humidity in %")
    outside_temperature: Optional[float] = Field(32.0, example=32.0, description="Outdoor ambient temp in °C")
    outside_humidity: Optional[float] = Field(65.0, example=65.0, description="Outdoor humidity in %")
    occupancy: int = Field(..., example=2, description="Number of room occupants")
    ac_setpoint: float = Field(..., example=23.0, description="Current AC target setpoint in °C")
    ac_mode: Optional[int] = Field(0, example=0, description="0: Cool, 1: Fan, 2: Dry, 3: Auto")
    fan_speed: Optional[int] = Field(2, example=2, description="1: Low, 2: Med, 3: High, 4: Auto")
    power_consumption: float = Field(..., example=1.85, description="Current power draw in kW")
    ac_runtime: Optional[float] = Field(60.0, example=60.0, description="Runtime in minutes")
    source: Optional[str] = Field("simulator", example="esp32")

@router.get("/latest")
def get_latest_sensor_reading(db: Session = Depends(get_db)):
    """
    Returns the most recent sensor reading, prediction, and setpoint recommendation.
    """
    data = get_latest_sensor_data(db)
    if not data:
        # Return default initial state if database is empty
        return {
            "status": "empty",
            "message": "No sensor readings recorded yet. Start simulator or ESP32."
        }
    return data

@router.post("/data")
def receive_sensor_data(payload: SensorDataSchema, db: Session = Depends(get_db)):
    """
    Ingests sensor data from ESP32 or Simulator.
    Triggers DNN energy prediction & Setpoint Optimization logic automatically.
    """
    sensor_dict = payload.dict()
    source = sensor_dict.pop("source", "simulator")
    
    result = process_and_save_sensor_data(sensor_dict, db, source=source)
    return {
        "status": "success",
        "message": "Sensor reading ingested, DNN prediction & recommendation generated.",
        "data": result
    }
