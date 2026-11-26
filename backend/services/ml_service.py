import os
import sys
from ml.predict import EnergyPredictor

class MLService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MLService, cls).__new__(cls)
            cls._instance.predictor = None
        return cls._instance
        
    def initialize(self):
        if self.predictor is None:
            try:
                self.predictor = EnergyPredictor()
                print("[MLService] ML Predictor loaded successfully.")
            except Exception as e:
                print(f"[MLService] Warning: Could not load model yet ({e}). Will retry upon request.")

    def predict(self, sensor_dict):
        if self.predictor is None:
            self.initialize()
        if self.predictor is None:
            raise RuntimeError("DNN Model not loaded. Please train the model first.")
        return self.predictor.predict_energy(sensor_dict)

ml_service = MLService()
