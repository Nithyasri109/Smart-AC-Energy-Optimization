import os
import sys
import tensorflow as tf
import numpy as np

# Ensure base project path is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ml.preprocessing import preprocess_sensor_payload, load_scaler

MODEL_PATH = os.path.join(BASE_DIR, "models", "ac_energy_model.keras")

class EnergyPredictor:
    def __init__(self, model_path=MODEL_PATH):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self._load_resources()
        
    def _load_resources(self):
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Trained model not found at {self.model_path}. Please run ml/train_model.py first.")
        
        self.model = tf.keras.models.load_model(self.model_path)
        self.scaler = load_scaler()
        print(f"[EnergyPredictor] Loaded model from {self.model_path} and scaler successfully.")
        
    def predict_energy(self, sensor_payload):
        """
        Takes raw dictionary of sensor values and returns predicted energy consumption (kWh).
        """
        X_scaled, formatted_payload = preprocess_sensor_payload(sensor_payload, scaler=self.scaler)
        pred_array = self.model.predict(X_scaled, verbose=0)
        predicted_kwh = float(np.maximum(0.0, pred_array[0][0]))
        return round(predicted_kwh, 3), formatted_payload

if __name__ == "__main__":
    predictor = EnergyPredictor()
    sample_data = {
        "room_temperature": 27.5,
        "room_humidity": 62.0,
        "outside_temperature": 34.0,
        "outside_humidity": 70.0,
        "occupancy": 2,
        "ac_setpoint": 22.0,
        "ac_mode": 0,
        "fan_speed": 2,
        "time_of_day": 15,
        "day_of_week": 3,
        "previous_power": 1.95,
        "ac_runtime": 60,
        "power_consumption": 2.10
    }
    predicted_kwh, payload = predictor.predict_energy(sample_data)
    print(f"\nSample Prediction Test:")
    print(f"Input Setpoint: {sample_data['ac_setpoint']}°C | Room Temp: {sample_data['room_temperature']}°C")
    print(f"Predicted Energy Consumption: {predicted_kwh} kWh\n")
