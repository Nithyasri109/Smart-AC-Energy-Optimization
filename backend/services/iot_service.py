from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.database.models import SensorReadingDB, PredictionDB, RecommendationDB
from backend.services.ml_service import ml_service
from backend.services.optimization_service import calculate_ac_recommendation

def process_and_save_sensor_data(sensor_data_dict: dict, db: Session, source: str = "simulator"):
    """
    1. Validates and saves raw sensor reading.
    2. Runs DNN model prediction.
    3. Calculates AC setpoint recommendation.
    4. Saves prediction & recommendation into database.
    5. Returns full combined payload for API/Frontend response.
    """
    # Create SensorReadingDB object
    reading = SensorReadingDB(
        timestamp=datetime.utcnow(),
        room_temperature=float(sensor_data_dict.get('room_temperature', 24.0)),
        room_humidity=float(sensor_data_dict.get('room_humidity', 50.0)),
        outside_temperature=float(sensor_data_dict.get('outside_temperature', 30.0)),
        outside_humidity=float(sensor_data_dict.get('outside_humidity', 65.0)),
        occupancy=int(sensor_data_dict.get('occupancy', 1)),
        ac_setpoint=float(sensor_data_dict.get('ac_setpoint', 24.0)),
        ac_mode=int(sensor_data_dict.get('ac_mode', 0)),
        fan_speed=int(sensor_data_dict.get('fan_speed', 2)),
        power_consumption=float(sensor_data_dict.get('power_consumption', 1.5)),
        ac_runtime=float(sensor_data_dict.get('ac_runtime', 60.0)),
        source=source
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    
    # 2. Predict energy with ML service
    predicted_kwh, formatted_payload = ml_service.predict(sensor_data_dict)
    
    prediction_entry = PredictionDB(
        sensor_reading_id=reading.id,
        timestamp=datetime.utcnow(),
        predicted_energy_kwh=predicted_kwh
    )
    db.add(prediction_entry)
    
    # 3. Calculate recommendation with Optimization service
    opt_result = calculate_ac_recommendation(sensor_data_dict)
    
    recommendation_entry = RecommendationDB(
        sensor_reading_id=reading.id,
        timestamp=datetime.utcnow(),
        current_setpoint=opt_result['current_setpoint'],
        recommended_setpoint=opt_result['recommended_setpoint'],
        current_predicted_energy=opt_result['current_predicted_energy'],
        recommended_predicted_energy=opt_result['recommended_predicted_energy'],
        estimated_saving_kwh=opt_result['estimated_saving_kwh'],
        estimated_saving_percent=opt_result['estimated_saving_percent'],
        recommendation_text=opt_result['recommendation_text'],
        applied=0
    )
    db.add(recommendation_entry)
    db.commit()
    
    return {
        "id": reading.id,
        "timestamp": reading.timestamp.isoformat(),
        "source": reading.source,
        "sensor_data": {
            "room_temperature": reading.room_temperature,
            "room_humidity": reading.room_humidity,
            "outside_temperature": reading.outside_temperature,
            "outside_humidity": reading.outside_humidity,
            "occupancy": reading.occupancy,
            "ac_setpoint": reading.ac_setpoint,
            "ac_mode": reading.ac_mode,
            "fan_speed": reading.fan_speed,
            "power_consumption": reading.power_consumption,
            "ac_runtime": reading.ac_runtime
        },
        "prediction": {
            "predicted_energy_kwh": predicted_kwh,
            "timestamp": prediction_entry.timestamp.isoformat(),
            "model_status": "Loaded (Trained Keras DNN)"
        },
        "recommendation": opt_result
    }

def get_latest_sensor_data(db: Session):
    latest_reading = db.query(SensorReadingDB).order_by(SensorReadingDB.id.desc()).first()
    if not latest_reading:
        return None
        
    prediction = db.query(PredictionDB).filter(PredictionDB.sensor_reading_id == latest_reading.id).first()
    recommendation = db.query(RecommendationDB).filter(RecommendationDB.sensor_reading_id == latest_reading.id).first()
    
    return format_combined_response(latest_reading, prediction, recommendation)

def format_combined_response(reading, prediction, recommendation):
    return {
        "id": reading.id,
        "timestamp": reading.timestamp.isoformat() if reading.timestamp else datetime.utcnow().isoformat(),
        "source": reading.source,
        "sensor_data": {
            "room_temperature": reading.room_temperature,
            "room_humidity": reading.room_humidity,
            "outside_temperature": reading.outside_temperature,
            "outside_humidity": reading.outside_humidity,
            "occupancy": reading.occupancy,
            "ac_setpoint": reading.ac_setpoint,
            "ac_mode": reading.ac_mode,
            "fan_speed": reading.fan_speed,
            "power_consumption": reading.power_consumption,
            "ac_runtime": reading.ac_runtime
        },
        "prediction": {
            "predicted_energy_kwh": prediction.predicted_energy_kwh if prediction else 0.0,
            "timestamp": prediction.timestamp.isoformat() if prediction and prediction.timestamp else "",
            "model_status": "Loaded (Trained Keras DNN)"
        } if prediction else None,
        "recommendation": {
            "current_setpoint": recommendation.current_setpoint if recommendation else reading.ac_setpoint,
            "recommended_setpoint": recommendation.recommended_setpoint if recommendation else reading.ac_setpoint,
            "current_predicted_energy": recommendation.current_predicted_energy if recommendation else 0.0,
            "recommended_predicted_energy": recommendation.recommended_predicted_energy if recommendation else 0.0,
            "estimated_saving_kwh": recommendation.estimated_saving_kwh if recommendation else 0.0,
            "estimated_saving_percent": recommendation.estimated_saving_percent if recommendation else 0.0,
            "recommendation_text": recommendation.recommendation_text if recommendation else "System initializing...",
            "applied": recommendation.applied == 1 if recommendation else False
        } if recommendation else None
    }

def get_historical_records(db: Session, timeframe: str = "today", limit: int = 100):
    query = db.query(SensorReadingDB)
    now = datetime.utcnow()
    
    # Filter for today's live telemetry records
    start_date = datetime(now.year, now.month, now.day)
    query = query.filter(SensorReadingDB.timestamp >= start_date)
        
    readings = query.order_by(SensorReadingDB.id.desc()).limit(limit).all()
    
    results = []
    for r in readings:
        pred = db.query(PredictionDB).filter(PredictionDB.sensor_reading_id == r.id).first()
        rec = db.query(RecommendationDB).filter(RecommendationDB.sensor_reading_id == r.id).first()
        results.append(format_combined_response(r, pred, rec))
        
    return results

