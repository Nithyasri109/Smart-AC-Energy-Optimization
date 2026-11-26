import numpy as np
import pandas as pd
import os

def generate_ac_dataset(num_samples=2000, seed=42):
    np.random.seed(seed)
    
    # Generate realistic features
    time_of_day = np.random.randint(0, 24, size=num_samples)
    day_of_week = np.random.randint(0, 7, size=num_samples)
    
    # Outside temperature varies with time of day (cooler at night, hotter in afternoon)
    base_outside_temp = 28 + 6 * np.sin((time_of_day - 8) / 24 * 2 * np.pi)
    outside_temperature = np.round(base_outside_temp + np.random.normal(0, 2.0, size=num_samples), 1)
    outside_temperature = np.clip(outside_temperature, 20.0, 42.0)
    
    # Outside humidity inversely related to temperature
    outside_humidity = np.round(80 - (outside_temperature - 20) * 1.5 + np.random.normal(0, 5, size=num_samples), 1)
    outside_humidity = np.clip(outside_humidity, 30.0, 95.0)
    
    # AC Setpoint typically between 18°C and 28°C
    ac_setpoint = np.random.choice([18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28], size=num_samples)
    
    # Room temperature fluctuates around setpoint with thermal lag and ambient influence
    delta_temp = np.random.uniform(-0.5, 4.0, size=num_samples) + (outside_temperature - ac_setpoint) * 0.1
    room_temperature = np.round(ac_setpoint + delta_temp, 1)
    room_temperature = np.clip(room_temperature, 18.0, 36.0)
    
    # Room humidity (indoor AC reduces humidity slightly)
    room_humidity = np.round(55.0 - (24.0 - ac_setpoint) * 1.2 + np.random.normal(0, 4.0, size=num_samples), 1)
    room_humidity = np.clip(room_humidity, 35.0, 80.0)
    
    # Occupancy (number of people in room)
    # Higher during daytime/evening
    occupancy_prob = np.where((time_of_day >= 8) & (time_of_day <= 22), 0.7, 0.2)
    occupancy = np.random.poisson(lam=2.5 * occupancy_prob + 0.5, size=num_samples)
    occupancy = np.clip(occupancy, 0, 10)
    
    # AC mode: 0: Cool, 1: Fan, 2: Dry, 3: Auto
    ac_mode = np.random.choice([0, 0, 0, 1, 2, 3], size=num_samples) # Cool is most common
    
    # Fan speed: 1: Low, 2: Med, 3: High, 4: Auto
    fan_speed = np.random.choice([1, 2, 3, 4], size=num_samples)
    
    # Runtime in minutes (10 mins to 480 mins)
    ac_runtime = np.random.randint(10, 481, size=num_samples)
    
    # Calculate physics-inspired AC power draw (kW)
    # 1. Thermal delta load: (room_temp - setpoint)
    temp_diff = np.maximum(0, room_temperature - ac_setpoint)
    ambient_load = np.maximum(0, outside_temperature - ac_setpoint) * 0.08
    occupancy_load = occupancy * 0.12 # ~120W heat per person
    humidity_load = np.maximum(0, room_humidity - 50.0) * 0.015
    fan_load = (fan_speed - 1) * 0.06
    
    # Compressor power draw calculation
    compressor_power = 0.6 + 0.35 * temp_diff + ambient_load + occupancy_load + humidity_load + fan_load
    
    # Mode factor
    mode_factor = np.where(ac_mode == 1, 0.15, np.where(ac_mode == 2, 0.8, 1.0)) # Fan mode uses low power
    
    power_consumption = np.round(compressor_power * mode_factor + np.random.normal(0, 0.05, size=num_samples), 2)
    power_consumption = np.clip(power_consumption, 0.15, 4.50)
    
    # Previous power (correlated with current power + noise)
    previous_power = np.round(power_consumption * np.random.uniform(0.85, 1.15, size=num_samples), 2)
    previous_power = np.clip(previous_power, 0.10, 4.50)
    
    # Target: energy_consumption_kwh = power_consumption (kW) * (ac_runtime / 60 hours) * efficiency_factor
    # Efficiency varies slightly with setpoint (lower setpoint = higher workload)
    efficiency_penalty = 1.0 + (25.0 - ac_setpoint) * 0.02
    energy_kwh = power_consumption * (ac_runtime / 60.0) * efficiency_penalty
    # Add minor measurement noise (e.g. sensor tolerance)
    energy_kwh = energy_kwh + np.random.normal(0, 0.03 * energy_kwh, size=num_samples)
    energy_kwh = np.round(np.maximum(0.01, energy_kwh), 3)
    
    df = pd.DataFrame({
        'room_temperature': room_temperature,
        'room_humidity': room_humidity,
        'outside_temperature': outside_temperature,
        'outside_humidity': outside_humidity,
        'occupancy': occupancy,
        'ac_setpoint': ac_setpoint,
        'ac_mode': ac_mode,
        'fan_speed': fan_speed,
        'time_of_day': time_of_day,
        'day_of_week': day_of_week,
        'previous_power': previous_power,
        'ac_runtime': ac_runtime,
        'power_consumption': power_consumption,
        'energy_consumption_kwh': energy_kwh
    })
    
    return df

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_ac_dataset(num_samples=2500)
    output_path = "data/ac_energy_dataset.csv"
    df.to_csv(output_path, index=False)
    print(f"Dataset created successfully at {output_path} with shape {df.shape}")
