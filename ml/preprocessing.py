import os
import joblib
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# Feature columns expected by the DNN model
FEATURE_COLUMNS = [
    'room_temperature',
    'room_humidity',
    'outside_temperature',
    'outside_humidity',
    'occupancy',
    'ac_setpoint',
    'ac_mode',
    'fan_speed',
    'time_of_day',
    'day_of_week',
    'previous_power',
    'ac_runtime',
    'power_consumption'
]

TARGET_COLUMN = 'energy_consumption_kwh'
SCALER_PATH = os.path.join(os.path.dirname(__file__), '../models/scaler.pkl')

def prepare_data(df, scaler=None, fit_scaler=False):
    """
    Cleans data, selects features, handles missing values, and scales numeric features.
    """
    df = df.copy()
    
    # Handle missing values if any
    df = df.fillna(df.median(numeric_only=True))
    
    # Ensure all required feature columns exist
    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            # Default fallbacks for missing columns
            df[col] = 0.0
            
    X = df[FEATURE_COLUMNS]
    
    if fit_scaler:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        os.makedirs(os.path.dirname(SCALER_PATH), exist_ok=True)
        joblib.dump(scaler, SCALER_PATH)
        print(f"[Preprocessing] Fitted and saved scaler to {SCALER_PATH}")
    else:
        if scaler is None:
            scaler = load_scaler()
        X_scaled = scaler.transform(X)
        
    y = df[TARGET_COLUMN].values if TARGET_COLUMN in df.columns else None
    
    return X_scaled, y, scaler

def load_scaler(path=SCALER_PATH):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Scaler file not found at {path}. Train model first.")
    return joblib.load(path)

def preprocess_sensor_payload(sensor_dict, scaler=None):
    """
    Converts a single real-time sensor reading payload (dict) into a scaled numpy array for prediction.
    """
    if scaler is None:
        scaler = load_scaler()
        
    # Default values for fields if omitted from IoT payload
    full_payload = {
        'room_temperature': float(sensor_dict.get('room_temperature', 24.0)),
        'room_humidity': float(sensor_dict.get('room_humidity', 50.0)),
        'outside_temperature': float(sensor_dict.get('outside_temperature', 30.0)),
        'outside_humidity': float(sensor_dict.get('outside_humidity', 65.0)),
        'occupancy': int(sensor_dict.get('occupancy', 1)),
        'ac_setpoint': float(sensor_dict.get('ac_setpoint', 24.0)),
        'ac_mode': int(sensor_dict.get('ac_mode', 0)), # 0: Cool
        'fan_speed': int(sensor_dict.get('fan_speed', 2)), # 2: Medium
        'time_of_day': int(sensor_dict.get('time_of_day', 14)), # 2 PM
        'day_of_week': int(sensor_dict.get('day_of_week', 2)), # Wednesday
        'previous_power': float(sensor_dict.get('previous_power', sensor_dict.get('power_consumption', 1.5))),
        'ac_runtime': float(sensor_dict.get('ac_runtime', 60.0)), # Default 60 mins
        'power_consumption': float(sensor_dict.get('power_consumption', 1.5))
    }
    
    df = pd.DataFrame([full_payload])
    X_scaled, _, _ = prepare_data(df, scaler=scaler, fit_scaler=False)
    return X_scaled, full_payload

def get_train_test_split(dataset_path, test_size=0.2, seed=42):
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")
        
    df = pd.read_csv(dataset_path)
    X_scaled, y, scaler = prepare_data(df, fit_scaler=True)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=test_size, random_state=seed
    )
    return X_train, X_test, y_train, y_test, scaler, df
