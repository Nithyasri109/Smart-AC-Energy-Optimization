from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database.db import Base

class SensorReadingDB(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    room_temperature = Column(Float, nullable=False)
    room_humidity = Column(Float, nullable=False)
    outside_temperature = Column(Float, nullable=False)
    outside_humidity = Column(Float, nullable=False)
    occupancy = Column(Integer, nullable=False)
    ac_setpoint = Column(Float, nullable=False)
    ac_mode = Column(Integer, default=0) # 0: Cool, 1: Fan, 2: Dry, 3: Auto
    fan_speed = Column(Integer, default=2) # 1: Low, 2: Med, 3: High, 4: Auto
    power_consumption = Column(Float, nullable=False)
    ac_runtime = Column(Float, default=60.0)
    source = Column(String, default="simulator") # 'simulator' or 'esp32'

    # Relationships
    prediction = relationship("PredictionDB", back_populates="sensor_reading", uselist=False)
    recommendation = relationship("RecommendationDB", back_populates="sensor_reading", uselist=False)

class PredictionDB(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sensor_reading_id = Column(Integer, ForeignKey("sensor_readings.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    predicted_energy_kwh = Column(Float, nullable=False)

    sensor_reading = relationship("SensorReadingDB", back_populates="prediction")

class RecommendationDB(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sensor_reading_id = Column(Integer, ForeignKey("sensor_readings.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    current_setpoint = Column(Float, nullable=False)
    recommended_setpoint = Column(Float, nullable=False)
    current_predicted_energy = Column(Float, nullable=False)
    recommended_predicted_energy = Column(Float, nullable=False)
    estimated_saving_kwh = Column(Float, nullable=False)
    estimated_saving_percent = Column(Float, nullable=False)
    recommendation_text = Column(String, nullable=False)
    applied = Column(Integer, default=0) # 0: Pending, 1: Applied

    sensor_reading = relationship("SensorReadingDB", back_populates="recommendation")
